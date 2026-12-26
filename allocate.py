"""Reproducible independent scenario: children's winter coats in London.
Data: DWP FYE 2025 AHC child relative low income, Table 2, 33 LAs.
All request volumes, size mix, donations and partner capacities are synthetic.
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import milp, Bounds, LinearConstraint
from scipy.sparse import csr_matrix
import json
ROOT=Path(__file__).parent
SIZES=['0–4','5–9','10–15']
SEED=20261226

def apportion(n, weights):
    weights=np.array(weights,dtype=float)
    quota=n*weights/weights.sum()
    result=np.floor(quota).astype(int)
    order=np.argsort(-(quota-result),kind='stable')
    result[order[:n-result.sum()]]+=1
    assert result.sum()==n
    return result

def scenario(request_total=1500, stock=(470,330,200), cap_multiplier=1):
    data=pd.read_csv(ROOT/'data/london_child_poverty_2025.csv')
    rng=np.random.default_rng(SEED)
    n=len(data)
    # Illustrative referral intensity proportional to area's poverty count.
    total=apportion(request_total,data.children_low_income_ahc)
    # Hypothetical age/size mix varies across areas, NOT a real size distribution.
    mix=rng.dirichlet([10,10,10],size=n)
    req=np.vstack([apportion(k,m) if k else np.zeros(3,dtype=int)
                   for k,m in zip(total,mix)])
    # Illustrative unequal handling caps, independent of actual partners.
    cap=np.floor(rng.integers(30,81,size=n)*cap_multiplier).astype(int)
    return data,req,np.array(stock),cap

def baseline(req,stock,cap,mode):
    active=req.sum(axis=1)>0
    weights=active.astype(float) if mode=='Equal split' else req.sum(axis=1)
    dispatch=np.column_stack([apportion(int(k),weights) for k in stock])
    # Match from fixed one-pass shipments, with unused coats not redistributed.
    matched=np.minimum(dispatch,req)
    for i in range(len(req)):
        if matched[i].sum()>cap[i]:
            matched[i]=apportion(cap[i],matched[i])
    assert np.all(matched<=dispatch) and np.all(matched<=req)
    return matched,dispatch

def optimise(req,stock,cap):
    n,s=req.shape; v=n*s
    totals=req.sum(axis=1)
    active=np.flatnonzero(totals>0)
    A=[]; lb=[]; ub=[]
    def cons(row,lo=-np.inf,hi=np.inf):
        A.append(row);lb.append(lo);ub.append(hi)
    # Individual decision x_{i,s} is bounded by requests and integral.
    for j in range(s):
        row=np.zeros(v);row[j::s]=1;cons(row,hi=stock[j])
    for i in range(n):
        row=np.zeros(v);row[i*s:(i+1)*s]=1;cons(row,hi=cap[i])
    def cst(A,lb,ub):
        return LinearConstraint(csr_matrix(np.asarray(A)),np.array(lb),np.array(ub))
    r=milp(-np.ones(v),integrality=np.ones(v),bounds=Bounds(0,req.ravel()),constraints=cst(A,lb,ub),options={'time_limit':20})
    assert r.success,r.message
    max_matched=int(round(-r.fun))
    # Fix throughput at optimum, then maximise the minimum request fulfilment ratio.
    B=[np.r_[row,0] for row in A]; l=lb.copy();u=ub.copy()
    B.append(np.r_[np.ones(v),0]);l.append(max_matched);u.append(max_matched)
    for i in active:
        row=np.zeros(v+1);row[i*s:(i+1)*s]=-1;row[-1]=totals[i]
        B.append(row);l.append(-np.inf);u.append(0)
    r2=milp(np.r_[np.zeros(v),-1],integrality=np.r_[np.ones(v),0],
        bounds=Bounds(np.zeros(v+1),np.r_[req.ravel(),1]),
        constraints=cst(B,l,u),options={'time_limit':20})
    assert r2.success,r2.message
    floor=r2.x[-1]
    # Tie-break: closest to each area's uniform overall coverage target; integer x.
    # d_i measures absolute deviation from target in number of coats.
    W=v+n
    C=[np.r_[row,np.zeros(n)] for row in A]; ll=lb.copy(); uu=ub.copy()
    C.append(np.r_[np.ones(v),np.zeros(n)]);ll.append(max_matched);uu.append(max_matched)
    target=totals*max_matched/totals.sum()
    for i in active:
        row=np.zeros(W);row[i*s:(i+1)*s]=1
        C.append(row.copy());ll.append(np.ceil((floor-1e-8)*totals[i]));uu.append(np.inf)
        row[v+i]=-1;C.append(row.copy());ll.append(-np.inf);uu.append(target[i])
        row[i*s:(i+1)*s]=-1;C.append(row.copy());ll.append(-np.inf);uu.append(-target[i])
    res=milp(np.r_[np.zeros(v),np.ones(n)],integrality=np.r_[np.ones(v),np.zeros(n)],
        bounds=Bounds(np.zeros(W),np.r_[req.ravel(),np.full(n,np.inf)]),
        constraints=cst(C,ll,uu),options={'time_limit':20})
    assert res.success,res.message
    x=np.rint(res.x[:v]).astype(int).reshape(n,s)
    assert x.sum()==max_matched
    assert np.all(x>=0) and np.all(x<=req) and np.all(x.sum(1)<=cap) and np.all(x.sum(0)<=stock)
    assert np.all(x.sum(1)[active]/totals[active]>=floor-1e-7)
    return x,x.copy()

def metrics(req,stock,matched,dispatch):
    count=req.sum(1); m=matched.sum(1); active=count>0
    ratios=m[active]/count[active]
    total=int(m.sum()); total_requests=int(count.sum())
    return {
        'matched':total, 'requests':total_requests,'stock':int(stock.sum()),
        'unmatched_stock':int(stock.sum()-total),
        'unmet_requests':int(total_requests-total),
        'coverage_pct':100*total/total_requests,
        'min_area_coverage_pct':float(100*ratios.min()),
        'max_area_coverage_pct':float(100*ratios.max()),
        'median_area_coverage_pct':float(100*np.median(ratios)),
        'mean_abs_coverage_gap_pp':float(100*np.mean(np.abs(ratios-total/total_requests))),
        'areas_with_requests':int(active.sum()),
        'unused_at_dispatch':int(dispatch.sum()-total),
    }

def run(request_total,stock,cap_multiplier):
    data,req,stock,cap=scenario(request_total,stock,cap_multiplier)
    methods={}
    for mode in ['Equal split','Need-proportional']:
        m,d=baseline(req,stock,cap,mode); methods[mode]=(m,d)
    methods['Balanced allocation']=optimise(req,stock,cap)
    results={k:metrics(req,stock,*v) for k,v in methods.items()}
    for k,(m,d) in methods.items():
        assert np.all(m.sum(1)<=cap) and np.all(m.sum(0)<=stock) and np.all(m<=req)
    assert results['Balanced allocation']['matched']>=max(results[k]['matched'] for k in ['Equal split','Need-proportional'])
    return data,req,stock,cap,methods,results

if __name__=='__main__':
    data,req,stock,cap,methods,results=run(1500,(470,330,200),1)
    data['simulated_requests']=req.sum(1)
    data['simulated_capacity']=cap
    for j,s in enumerate(SIZES):
        data[f'requests_{s}']=req[:,j]
    for k,(m,d) in methods.items():
        for j,s in enumerate(SIZES):
            data[f'{k}_matched_{s}']=m[:,j]
            data[f'{k}_dispatch_{s}']=d[:,j]
        data[f'{k}_matched']=m.sum(1)
        data[f'{k}_coverage_pct']=np.divide(100*m.sum(1),req.sum(1),out=np.full(len(req),np.nan),where=req.sum(1)>0)
    data.to_csv(ROOT/'allocation_results.csv',index=False)
    sensitivity={}
    for name,params in {
        'reduced capacity':(1500,(470,330,200),0.7),
        'balanced stock':(1500,(334,333,333),1),
        'higher requests':(2000,(470,330,200),1),
    }.items():
        sensitivity[name]=run(*params)[-1]
    # A 60% minimum is a policy scenario, not a real service standard.
    # Each area's extra handling requirement is necessary (capacity constraint).
    # Optimisation verifies the combined lower bound is also sufficient here.
    required=np.ceil(0.60*req.sum(1)-1e-9).astype(int)
    topup=np.maximum(0,required-cap)
    mt,dt=optimise(req,stock,cap+topup)
    assert mt.sum()==1000 and metrics(req,stock,mt,dt)['min_area_coverage_pct']>=60-1e-8
    intervention={
        'target_minimum_coverage_pct':60,
        'additional_handling_slots':int(topup.sum()),
        'areas':[{'local_authority':name,'added_slots':int(k)} for name,k in zip(data.local_authority,topup) if k>0],
        'metrics':metrics(req,stock,mt,dt)
    }
    output={'base':results,'sensitivity':sensitivity,'capacity_intervention':intervention,'stock_by_size':dict(zip(SIZES,map(int,stock))),'simulated_requests_by_size':dict(zip(SIZES,map(int,req.sum(0))))}
    (ROOT/'metrics.json').write_text(json.dumps(output,indent=2))
    print(json.dumps(output,indent=2))
