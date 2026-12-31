"""A two-panel data figure from the recorded finite release."""
from pathlib import Path
from io import BytesIO
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.interpolate import make_interp_spline
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_exchange_audit as audit
b=audit.b
TARGET=audit.TARGET.with_suffix(".png")


def draw():
    r=b.json.loads(audit.TARGET.read_bytes())["finite"]
    light=b.read("live_exchange",24)[0]["rates"]
    t,N=b.read("finite_time",24)[0]["series"][:,:2].T
    proper=make_interp_spline(t,N,k=7).antiderivative()
    tau=(proper(t)-proper(0))/(2*np.pi)
    flow=1.e5*(-light[:,0,:2,0]+light[:,1,:2,1]).sum(axis=1)/N
    age=np.linspace(0,2,1537)
    curve=make_interp_spline(tau,flow,k=7)(age)
    ink,grey,green,rust,pale="#142e45","#425b6c","#00786a","#b64b2b","#dce2e4"
    plt.rcParams.update({"font.family":"DejaVu Sans","text.color":ink,"axes.labelcolor":grey,
                         "xtick.color":grey,"ytick.color":ink,"font.size":11})
    fig=plt.figure(figsize=(10,7.7),facecolor="#fcfcf9")
    def label(x,y,s,size=11,color=ink,bold=False):
        fig.text(x,y,s,ha="left",va="top",fontsize=size,color=color,weight="bold" if bold else "normal")
    label(.067,.955,"Momentum returns in pulses",22,ink,True)
    label(.067,.895,"Both charged regions lose rotational support on average in the two-interval release.",12,grey)
    label(.067,.827,"Passing angular momentum across both moving boundaries",13,ink,True)
    label(.067,.787,"Rate per unit of mean normal time  ·  10⁻⁵ model units",10,grey)
    ax=fig.add_axes([.097,.556,.84,.182],facecolor="none")
    ax.set(xlim=(0,2),ylim=(-10,8),yticks=[-8,-4,0,4,8],xticks=np.linspace(0,2,5),
           xticklabels=["0","½","1","1½","2"])
    ax.axvline(1,ls="--",color=grey,lw=.9,zorder=0)
    ax.axhline(0,color=ink,lw=.8)
    for color,sg in ((green,1),(rust,-1)):
        ax.fill_between(age,0,curve,where=curve*sg>=0,color=color,alpha=.19,interpolate=True)
        ax.plot(age,np.where(curve*sg>=0,curve,np.nan),color=color,lw=2)
    ax.set_xlabel("Elapsed intervals of 2π",labelpad=3,size=10)
    ax.grid(axis="y",lw=.6,color=pale)
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0)
    label(.691,.782,"+ Inward",10,green,True)
    label(.819,.782,"− Outward",10,rust,True)
    label(.067,.455,"What changes the charged rotation in each region?",13,ink,True)
    label(.067,.415,"Second mean minus first  ·  10⁻⁹ model units  ·  positive supports the original rotation",10,grey)
    vals=np.array(r["matter"])*1.e9
    bars=np.column_stack((vals[:,1]+vals[:,2],vals[:,4],vals[:,3],vals[:,0]))
    for i,side in enumerate(("Upper","Lower")):
        a=fig.add_axes([.30+.345*i,.142,.286,.185],facecolor="none")
        a.set(xlim=(-11.8,4.3),ylim=(-.55,3.5))
        a.axvline(0,color=grey,lw=.9)
        a.axhline(.52,color=pale,lw=1)
        a.set_yticks([3,2,1,0],["Across boundary","Electromagnetic","Moving frame","Net change"] if not i else [])
        if not i:
            a.get_yticklabels()[-1].set_weight("bold")
        for j,v in enumerate(bars[i]):
            color=ink if j==3 else green if v>=0 else rust
            a.barh(3-j,v,color=color,height=.42)
            a.text(v+(.26 if v>=0 else -.26),3-j,f"{v:+.2f}" if v else "0",
                   color=color,ha="left" if v>=0 else "right",va="center",fontsize=10,
                   weight="bold" if j==3 else "normal")
        a.set_title(side+" region",color=ink,fontsize=11,weight="bold",pad=5)
        a.spines[:].set_visible(False)
        a.set_xticks([])
        a.tick_params(length=0,pad=12)
    label(.067,.090,"BHSM   /   Finite model at order 24   ·   64 steps per optical interval   ·   One active angular axis",10,grey)
    label(.067,.059,"The two panels use different quantities. Boundary transport includes motion of the measuring surface.",9,grey)
    buf=BytesIO()
    fig.savefig(buf,format="png",dpi=150,metadata={"Software":"BHSM"})
    plt.close(fig)
    return buf.getvalue()


if __name__=="__main__":
    args=b.arguments(__doc__)
    raw=draw()
    if args.write:
        TARGET.write_bytes(raw)
    b.require(TARGET.read_bytes()==raw,"momentum figure")
    print("Verified",TARGET.name)
