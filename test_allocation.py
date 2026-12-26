from allocate import *
data,req,stock,cap,methods,m=run(1500,(470,330,200),1)
assert len(data)==33 and data.area_code.nunique()==33
assert data.children_low_income_ahc.sum()==522201
assert req.sum()==1500 and stock.sum()==1000
assert req.sum(1).sum()==1500
for name,(x,d) in methods.items():
    assert np.all(x>=0) and np.all(x<=req) and np.all(x.sum(0)<=stock) and np.all(x.sum(1)<=cap)
    assert np.all(x<=d)
assert [m[k]['matched'] for k in methods]==[856,906,1000]
assert np.isclose(m['Balanced allocation']['min_area_coverage_pct'],100*47/97)
assert m['Balanced allocation']['min_area_coverage_pct']>=m['Equal split']['min_area_coverage_pct']
topup=np.maximum(0,np.ceil(.6*req.sum(1)-1e-9).astype(int)-cap)
x,_=optimise(req,stock,cap+topup)
assert topup.sum()==33 and (topup>0).sum()==4
assert x.sum()==1000 and np.all(x.sum(1)>=np.ceil(.6*req.sum(1)-1e-9))
# zero stock / small case feasibility
small=req[:3].copy()
x,_=optimise(small,np.zeros(3,dtype=int),cap[:3])
assert x.sum()==0
print('All source, feasibility, expected-results and capacity intervention checks passed.')
