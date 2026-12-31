"""Draw the two different tests of regulation from the saved carrier calculation."""
from pathlib import Path
import argparse
import io
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_finite_induction as driver

OUTPUT = driver.path("late").with_name("finite_induction.png")


def cases(key):
    record = json.loads(driver.path(key).read_bytes())
    driver.require(record["checkpoint"]==driver.BASE,"original launch")
    return record["results"]["cases"]


def panel(keys):
    rows = [c for name in keys for c in cases(name)]
    return np.array(sorted((c["scale"],1.e8*sum(v["signed_work"] for v in c["windows"][11:14]))
                           for c in rows)).T


def encode():
    ink,gray,teal,rust,blue = "#152D42","#486377","#006F67","#AB461C","#3859AD"
    plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11,
                         "text.color":ink,"axes.labelcolor":ink,"xtick.color":gray,
                         "ytick.color":gray,"axes.spines.top":False,"axes.spines.right":False,
                         "axes.edgecolor":"#B6C4CC","axes.titleweight":"bold"})
    fig,(a,b) = plt.subplots(1,2,figsize=(13.6,5.9),gridspec_kw={"width_ratios":[1,1.23]})
    fig.subplots_adjust(left=.084,bottom=.21,right=.975,top=.755,wspace=.26)
    fig.text(.04,.913,"The bend can lose energy while the charged disturbance grows",fontsize=19,weight="bold")
    fig.text(.04,.843,"BHSM   /   Finite resonant transport on one spatial axis   /   Conditional numerical results",color=gray)
    for ax in (a,b):
        ax.set_axisbelow(True)
        ax.grid(axis="y",color="#E0E9ED")
        ax.axhline(0,color=gray,linewidth=1)
    a.set_title("Work on the bend from time 880 to 1120",loc="left",pad=13,fontsize=12)
    x,y = panel(["sizes","between","conservative"])
    a.plot(x,y,"o-",color=teal,linewidth=1.8,label="Angular band 3",ms=6)
    x,y = panel(["bracket","resolved"])
    a.scatter(x,y,s=92,marker="s",facecolors="none",edgecolors=rust,lw=1.7,
              label="Angular band 4",zorder=4)
    a.set(xlim=(.465,1.035),ylim=(-6,6.5),xticks=[.5,.625,.75,.875,1.])
    a.xaxis.set_major_formatter(FuncFormatter(lambda v,_: f"{v:g}"))
    a.set_xlabel("Initial amplitude relative to the earlier candidate",labelpad=8)
    a.set_ylabel("Work  (10⁻⁸ model units)",labelpad=5)
    a.legend(loc="upper right",frameon=False,fontsize=10)
    a.text(.49,-5.25,"Negative work removes\nenergy from the bend.",color=gray,fontsize=10)
    b.set_title("Field amplitudes at the reference launch",loc="left",pad=13,fontsize=12)
    rows = cases("late")[0]["windows"]
    b.axvspan(880,1120,color="#E6F3EF",zorder=-2)
    for key,label,color,marker in (("transverse","Transverse Maxwell",blue,"s"),
                                    ("charged","Charged pair",rust,"o"),("shear","Bend",teal,"^")):
        values = np.array([np.linalg.norm(r["end"][key]) for r in rows])
        b.plot([r["time"] for r in rows],100*(values/values[0]-1),marker=marker,
               color=color,label=label,ms=4,linewidth=2)
    b.set(xlim=(65,1135),ylim=(-9,27),xticks=[80,240,400,560,720,880,1120])
    b.yaxis.set_major_formatter(FuncFormatter(lambda v,_: f"{v:g}%"))
    b.set_xlabel("Optical time on the surface",labelpad=8)
    b.legend(frameon=False,fontsize=10,loc="upper left")
    fig.text(.04,.04,"Left   Field order 16. Lines connect tested launches.      Right   Field order 24. Changes are relative to time 80. Shading marks the work interval.",fontsize=9.6,color=gray)
    stream = io.BytesIO()
    fig.savefig(stream,format="png",dpi=150,metadata={"Software":"BHSM"})
    plt.close(fig)
    return stream.getvalue()


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument("--write",action="store_true")
    action.add_argument("--check",action="store_true")
    args = parser.parse_args()
    data = encode()
    if args.write:
        OUTPUT.write_bytes(data)
    driver.require(OUTPUT.read_bytes()==data,"saved plot")
    print("Wrote" if args.write else "Verified", OUTPUT.name)
