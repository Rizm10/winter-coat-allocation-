from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
ROOT=Path(__file__).parent
m=json.loads((ROOT/'metrics.json').read_text())
base=m['base']; iv=m['capacity_intervention']; styles=['#9ca8aa','#4b7e88','#17715c']
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':16})
bg='#f7f5ef'; ink='#192e2e'; muted='#57706d'; accent='#17715c'
fig=plt.figure(figsize=(10.8,13.5),dpi=100,facecolor=bg)
def txt(x,y,s,sz,color=ink,weight='normal',**kw):
    fig.text(x,y,s,fontsize=sz,color=color,fontweight=weight,**kw)
txt(.075,.955,'WINTER COAT ALLOCATION  /  LONDON',13,accent,'bold')
txt(.075,.904,'Same coats.',40,ink,'bold')
txt(.075,.855,'Better distribution.',40,ink,'bold')
txt(.075,.801,'Scenario: 1,000 children’s coats  •  1,500 requests',16,muted)
txt(.075,.758,'Match the right size, then balance access.',16,ink)
# aligned, side-by-side small multiples
labels=list(base); y=[2,1,0]
ax=fig.add_axes([.075,.405,.53,.307],facecolor=bg)
ax2=fig.add_axes([.64,.405,.285,.307],facecolor=bg)
for a in (ax,ax2):
    a.set_ylim(-.65,2.85)
    a.set_yticks([])
    a.spines[:].set_visible(False)
    a.tick_params(axis='x',length=0,colors=muted,labelsize=12)
    a.set_axisbelow(True)
    a.grid(axis='x',color='#dce3de',lw=.7)
for i,(lab,yy,col) in enumerate(zip(labels,y,styles)):
    v=base[lab]['matched']; pct=base[lab]['min_area_coverage_pct']
    ax.barh(yy,v,color=col,height=.34)
    ax.text(0,yy+.25,lab,fontsize=15,color=ink,fontweight='bold',va='bottom')
    ax.text(v+14,yy,f'{v:,}',ha='left',va='center',fontsize=16,color=ink,fontweight='bold')
    ax2.barh(yy,pct,color=col,height=.34)
    ax2.text(pct+2,yy,f'{pct:.0f}%',fontsize=16,color=ink,fontweight='bold',va='center')
ax.set_xlim(0,1120);ax.set_xticks([0,500,1000]);ax.set_xticklabels(['0','500','1,000'])
ax2.set_xlim(0,100);ax2.set_xticks([0,50,100]);ax2.set_xticklabels(['0%','50%','100%'])
txt(.075,.722,'COATS MATCHED',14,ink,'bold')
txt(.64,.722,'MIN. REQUEST COVERAGE',12,ink,'bold')
# line followed by recommendation
fig.add_artist(plt.Line2D([.075,.925],[.366,.366],transform=fig.transFigure,color='#ccd7ce',lw=1))
txt(.075,.327,'THE BOTTLENECK ISN’T JUST STOCK',14,accent,'bold')
txt(.075,.259,'48% → 60%',37,ink,'bold')
txt(.075,.218,'Minimum request coverage',15,muted)
txt(.075,.165,'+33 handling slots in 4 areas',22,accent,'bold')
txt(.075,.130,'No additional coats. Same 1,000 matched.',16,ink)
txt(.075,.075,'Independent illustrative scenario. DWP FYE 2025 local child low-income counts',10.5,muted)
txt(.075,.056,'inform geographic request weights. Stock, sizes, referrals and capacity are simulated.',10.5,muted)
fig.savefig(ROOT/'winter_coat_allocation.png',dpi=100,facecolor=bg)
# Vector equivalent for GitHub preview.
plt.rcParams['svg.fonttype']='none'
fig.savefig(ROOT/'winter_coat_allocation.svg',facecolor=bg)
