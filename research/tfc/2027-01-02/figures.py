from pathlib import Path
import numpy as np
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
base=Path(__file__).resolve().parent
def data(filt,**which):
    with open(base/'data'/(filt+'.csv'),encoding='utf-8-sig') as f:
        return [r for r in csv.DictReader(f) if all(r[k]==str(v) for k,v in which.items())]
def col(rows,key):return np.array([float(r[key]) for r in rows])
teal='#00736D';navy='#142F47';rust='#A3432A';grey='#506676'
plt.rcParams.update({'font.size':10,'text.color':navy,'xtick.color':grey,'ytick.color':grey,
     'axes.labelcolor':grey,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#C1D4D9',
     'axes.titleweight':'bold','axes.titlelocation':'left','axes.titlesize':11.2,'axes.titlepad':10})
def save(fig,name):
    fig.tight_layout(w_pad=2)
    fig.savefig(base/'figures'/(name+'.png'),dpi=196,facecolor='white');plt.close(fig)
def axinit(ax,title,xlabel):
    ax.set_title(title)
    ax.set_xlabel(xlabel)
    ax.grid(axis='y',color='#E2E9EC',linewidth=.72)
    ax.axhline(0,lw=.85,color=grey)
    ax.set_axisbelow(True)
a=data('pulse_difference',case='original',n=64,E=.01)
z=data('zeros',case='original',n=64)
fig,axes=plt.subplots(1,2,figsize=(9.2,3.56))
for ax,key,title in zip(axes,['aw','ad'],['Wall acceleration difference','Depth acceleration difference']):
    axinit(ax,title,'Packet center as fraction of radial interval')
    ax.plot(col(a,'at'),col(a,key),'-o',lw=1.55,mfc='white',mew=1.6,ms=5,color=teal)
    for p in col(z,'position'):ax.axvline(p,lw=.9,ls='--',color=rust)
    ax.scatter(col(z,'position'),col(z,key),s=41,c=rust,zorder=4)
    ax.set_xticks([.1,.3,.5,.7,.9])
save(fig,'scan')
fig,axes=plt.subplots(1,2,figsize=(9.2,3.5))
ref=data('evolution',case='original',mode='reference')
for ax,key,title in zip(axes,['aw','ad'],['Wall acceleration difference','Depth acceleration difference']):
    axinit(ax,title,'Elapsed proper time in model units × 10⁶')
    for mode,color,style,lab in [('plain',teal,'-','Minimum change at first order'),('matched',rust,'--','Acceleration matched at release')]:
        r=data('evolution',case='original',mode=mode)
        d=col(r,key)-col(ref,key)
        ax.plot(1e6*col(r,'tau'),d,color=color,lw=2,ls=style,label=lab)
    ax.legend(loc='center left',frameon=False,fontsize=8.2)
    ax.set_xticks([0,30,60,90,120,150])
save(fig,'histories')
fig,axes=plt.subplots(1,2,figsize=(9.2,3.15))
t=np.linspace(0,1,401);P=np.cos(np.outer(t,np.pi*np.arange(1,4)))@np.array([-1.,1.,-1.])/3
for ax,vals,title in zip(axes,[(7*(1-P),7*P),(-5*(1-P),-5*P)],['Electric packet • work per unit energy','Magnetic packet • work per unit energy']):
    axinit(ax,title,'Radial position from axis to wall')
    for v,colr,lab,ls in zip(vals,[teal,rust],['Parent A','Wall B'],['-','--']):
        ax.plot(t,v,lw=2,label=lab,color=colr,ls=ls)
    ax.legend(loc='best',ncol=2,fontsize=8.7,frameon=False)
    ax.set_xticks([0,.25,.5,.75,1])
    ax.set_ylim(-8,11)
save(fig,'weights')
