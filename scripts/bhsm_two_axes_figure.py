"""Show the common increases and the successive means in the unequal launch."""
import argparse
import json
from io import BytesIO
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from scripts.bhsm_two_axes import TARGET,ar,ab,tr,require,inputs


def series(n,doc):
    data = inputs("charged_exchange",{})
    scale = data[f"launch_{n}"]/16
    a = scale*np.exp(1j*ab.PHASE_A)
    b = scale*ab.RATIO_B*np.exp(1j*ab.PHASE_B)
    z = data[f"zs_{n}"]
    N = data[f"lapse_{n}"][0].real
    x = np.c_[data[f"high_{n}"][:6,1,0],-data[f"low_{n}"][:6,1,1]]
    coef = np.array([(ar.tc._factor(p,a)*v+ar.tc._factor(p,b.conj())*v[::-1])*
                     (1 if p==tr.reverse(p) else 2) for p,v in zip(tr.BEATS,x,strict=True)])
    w = np.array([-2j*np.pi*tr.frequency(z,p)/N for p in tr.BEATS])
    t = np.linspace(0,2,2001)
    vals = (np.expm1(t[:,None]*w)@coef).real
    rates = doc["unequal_rates"]
    turns = np.unique([0.,*np.ravel(rates["rotation_turns"])/(2*np.pi),2.])
    slope = (np.exp((turns[:-1]+turns[1:])[:,None]*.5*w)@(coef*w[:,None])).real
    pos = np.all(slope>0,axis=1)
    require(abs(sum(np.diff(turns)[pos])/2-rates["rotation"])<1.e-9,"joint growth")
    require(max(abs(vals[-1]-np.array(rates["endpoint"])[[0,6]]))<1.e-16,"endpoints")
    change = ((np.expm1(w)**2/w)@coef).real
    require(max(abs(change-np.array(doc["trials"]["unequal"])[[0,6]]))<1.e-16,"means")
    return t,vals,change,np.c_[turns[:-1],turns[1:]][pos]


def draw():
    doc = json.loads(TARGET.read_bytes())["results"]["24"]["quadratic"]["narrow"]
    t,y,change,intervals = series(24,doc)
    ink,soft,line = "#112D42","#435E71","#D5DFE1"
    colors = ["#156196","#B85021"]
    fig = plt.figure(figsize=(10,7.4),facecolor="#FCFCFA")
    def label(x,y,text,size=10,color=ink,bold=False,ha="left"):
        fig.text(x,y,text,fontsize=size,color=color,weight="bold" if bold else "normal",ha=ha)
    label(.065,.921,"Both rotations recover briefly",22,bold=True)
    label(.065,.871,"The second interval has less average angular support in each region.",12,soft)
    label(.065,.798,"Change from launch",12,bold=True)
    label(.32,.798,"10⁻⁶ model units",10,soft)
    label(.565,.798,"━  Upper",10,colors[0],True)
    label(.698,.798,"━  Lower",10,colors[1],True)
    label(.823,.798,"▧  Both rising",10,"#227466",True)
    ax = fig.add_axes([.115,.458,.815,.303],facecolor="none")
    for lo,hi in intervals:
        ax.axvspan(lo,hi,facecolor="#DBF0E9",zorder=0)
    for i,c in enumerate(colors):
        ax.plot(t,1.e6*y[:,i],lw=2.2,color=c)
    ax.set(xlim=(0,2),ylim=(-30,4),yticks=[-30,-20,-10,0],
           xticks=[0,.5,1,1.5,2],xticklabels=["0","½","1","1½","2"])
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0,pad=8,labelcolor=soft)
    ax.grid(axis="y",lw=.6,color=line)
    ax.axvline(1,color=soft,lw=1,ls="--")
    label(.522,.378,"Elapsed intervals of 2π in mean normal proper time",10,soft,ha="center")
    label(.065,.302,"Two readings of the same release",12,bold=True)
    label(.94,.302,"10⁻⁹ model units",10,soft,ha="right")
    for x,h in zip((.065,.61,.94),("Region","Endpoint minus launch","Second mean minus first")):
        label(x,.249,h,10,soft,False,"left" if x==.065 else "right")
    for j,region in enumerate(("Upper","Lower")):
        yy = .192-.051*j
        label(.065,yy,region,12,colors[j],True)
        label(.61,yy,f"{1.e9*y[-1,j]:+.2f}",12,ink,True,"right")
        label(.94,yy,f"{1.e9*change[j]:+.2f}".replace("-","−"),12,ink,True,"right")
    label(.065,.061,"BHSM   /   Two angular directions   ·   Six independent amplitudes   ·   Quadratic response, order 24",9,soft)
    buf = BytesIO()
    fig.savefig(buf,format="png",dpi=150,metadata={"Software":"BHSM"})
    plt.close(fig)
    return buf.getvalue()


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    op = parser.add_mutually_exclusive_group(required=True)
    op.add_argument("--write",action="store_true")
    op.add_argument("--check",action="store_true")
    args = parser.parse_args()
    target = TARGET.with_suffix(".png")
    raw = draw()
    if args.write:
        target.write_bytes(raw)
    require(target.read_bytes()==raw,"two-axis figure")
    print("Verified",target.name)
