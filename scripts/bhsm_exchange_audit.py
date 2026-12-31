"""Cross-check the reciprocal angular exchange and the independent finite replay."""
from pathlib import Path
import sys
import numpy as np
from scipy.interpolate import make_interp_spline
from scipy.optimize import brentq
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_torque_budget as tb
b=tb.b
TARGET=tb.TARGET.with_name("momentum_exchange.json")


def transfers(series,rates,orientation):
    """Resolve reversals in the signed sum. A reversal of a moment need not reverse any ray."""
    t,N=series[:,:2].T
    v=orientation*(rates[:,0,:2,0].sum(axis=1)-rates[:,1,:2,1].sum(axis=1))
    r=make_interp_spline(t,v,k=7)
    clock=make_interp_spline(t,N,k=7).antiderivative()
    end=brentq(lambda u:clock(u)-clock(0)-4*np.pi,0.,t[-1])
    # Bracket simple crossings on a dense numerical grid. No root-count theorem assumed.
    def sections(n):
        grid=np.linspace(0,end,n+1)
        change=np.flatnonzero(np.diff(np.signbit(r(grid))))
        return np.array([brentq(r,grid[q],grid[q+1]) for q in change])
    zeros=sections(4096)
    b.require(np.allclose(zeros,sections(1024),rtol=0,atol=1.e-9),"crossing refinement")
    points=np.r_[0.,zeros,end]
    delta=np.diff(r.antiderivative()(points))
    return dict(changes=len(zeros),ages=clock(zeros)-clock(0),inward=delta[delta>0].sum(),
                outward=-delta[delta<0].sum(),net=delta.sum(),
                inward_fraction=np.diff(clock(points))[delta>0].sum()/(4*np.pi))


def summarize():
    hashes={}
    def read(name):
        path=TARGET.with_name(name+".json")
        raw=path.read_bytes().replace(b"\r\n",b"\n")
        doc=b.json.loads(raw)
        hashes[name]=b.sha256(raw).hexdigest()
        if "sha256" in doc:
            b.require(b.sha256(path.with_suffix(".npz").read_bytes()).hexdigest()==doc["sha256"],name)
        b.require(not doc.get("FULL_BHSM_COMPLETE") and not doc.get("physical_prediction"),name)
        return doc
    ret=read("return_exchange")
    field=read("field_exchange")
    charged=read("charged_exchange")
    budget=read("torque_budget")
    prior=read("two_circulations")
    for name,h in ret["hashes"].items():
        b.require(hashes[name]==h,"input "+name)
    for name,h in budget["hashes"].items():
        read("sixth_"+name+("_16" if name.endswith("50") else "_24"))
        b.require(h==hashes["sixth_"+name+("_16" if name.endswith("50") else "_24")],name)
    for doc in (ret,field,charged,budget):
        b.require(doc["checkpoint"]==tb.BASE,"same continuation")
    results={}
    def get(y):
        return np.asarray(y["change"])
    def bands(core,wide):
        both=wide-core
        return dict(core=core,wide=wide,added=both,
            sources=np.array([-sum(core[1:3]),sum(wide[1:3]),both[3],both[4]]),
            fractions=np.array([-sum(core[1:3]),sum(wide[1:3]),both[3],both[4]])/both[0])
    def orient(r):
        return np.stack((r[0,:,0],-r[1,:,1]))
    for n in ("16","24"):
        s=budget["results"][n]["resolutions"]["72"]["regions"]
        c=charged["results"][n]["regions"]
        f=field["results"][n]
        regs=f["sharp"]["regions"]
        for tag in ("high","low","band_high","band_low","outside","outer_high","outer_low","whole"):
            name=tag.replace("outer_","wide_").replace("outside","exterior")
            key=("core_"+tag if tag in ("high","low") else name)
            x,y,h=get(s[tag]),get(c[name]),get(regs[key])
            b.require(np.max(abs(x[0,:2]-h[9]))<1.e-16,"sky "+tag)
            b.require(np.max(abs(y[1]+h[12]-h[2]))<1.e-16,"charged "+tag)
            b.require(np.max(abs(get(f["maxwell"][key])[4]+y[8]))<1.e-16,"reaction "+tag)
        raw=np.stack((get(c["high"]),get(c["low"])))
        group=orient(raw)[:,[1,3,5,6,8,10]]
        passing=bands(get(s["narrow"]),get(s["wide"]))
        b.require(abs(passing["core"][0]-prior["results"][n]["optical_narrow"][3])<1.e-16,"old cap")
        b.require(np.max(abs(get(regs["whole"])[10]))<1.e-15,"angular constraint")
        results[n]=dict(matter=group,paired_matter=group.sum(axis=0),passing=passing,
            upper_offset=(group[0,1]+group[0,2]+group[0,4])/(-group[0,3]),
            whole=get(regs["whole"])[[9,2,1,0,10]],canonical_sky_energy=get(s["whole"])[:,2])
    def live(name):
        tag=f"sixth_{name}_24"
        doc=read(tag)
        with np.load(TARGET.with_name(tag+".npz"),allow_pickle=False) as x:
            return dict(x),doc
    prior_run,history=live("finite_time")
    optical,o=live("live_exchange")
    matter,m=live("live_matter")
    for doc in (o,m):
        b.require(doc["inputs_sha256_lf"]==hashes["sixth_finite_time_24"] and
                  doc["diagnostics"]["raw_history"]==history["diagnostics"]["raw_history_sha256"],
                  "identical release")
    select=lambda d,k:next(v for v in d["results"] if v["count"]==k and v["degree"]==7)
    sky=select(o,32)
    S=get(sky)
    light=bands(-orient(S[:2]).sum(axis=0),-orient(S[2:4]).sum(axis=0))
    rows=select(m,96)
    C=get(rows["matter"])
    EM=get(rows["maxwell"])
    b.require(np.max(abs(EM[:,4]+C[:,4]))<1.e-18,"local Maxwell sign")
    j=orient(C)
    direct=dict(passing=light,matter=j,paired_matter=j.sum(axis=0),
            matter_endpoint=orient(np.array(rows["matter"]["impulses"]).sum(axis=0))[:,0],
            matter_transport=transfers(prior_run["series"],matter["matter_rates"],1),
            sky_transport=transfers(prior_run["series"],optical["rates"],-1),
            whole=np.stack((S[4,0],C[4,0],EM[4,0])),mechanical_residual=C[4,-1],
            sky_residual=S[4,-1],maxwell_residual=EM[4,-1],
            release_constraints=prior["finite"]["time24"]["balance"])
    b.require(direct["sky_transport"]["net"]<0<direct["matter_transport"]["net"],"endpoints")
    compare=results["24"]
    direct["matter_difference"]=direct["paired_matter"][0]/compare["paired_matter"][0]-1
    direct["passing_difference"]=light["core"][0]/compare["passing"]["core"][0]-1
    return b.f.fc.ref.plain(dict(checkpoint=tb.BASE,hashes=hashes,results=results,finite=direct,
        meaning="two successive mean-normal-time means, later minus earlier. Endpoints and gross impulses are separate",
        matter_rows=["high +phi","low -psi"],matter_columns=["rotation","crossing","sweep","frame","Lorentz","residual"],
        passing_columns=["rotation","crossing","sweep","torque","residual"],
        passing_senses=["high -phi","low +psi"],band_sources=["inner face","outer face","torque","residual"],
        whole_axes=["phi","psi"],whole_rows=["passing","spinor","Maxwell","geometry","shift residual"],
        finite_whole_rows=["passing","potential-subtracted matter","Maxwell"],
        scope="occupied one-axis branch. Fourth-degree analytic response and independent finite time release",
        feedback_restoration_demonstrated=False,stability_proved=False,formation_selected=False,
        physical_prediction=False,full_nonlinear_solution=False,FULL_BHSM_COMPLETE=False))


if __name__=="__main__":
    args=b.arguments(__doc__)
    raw=summarize()
    if args.write:
        TARGET.write_bytes(raw)
    b.require(TARGET.read_bytes().replace(b"\r\n",b"\n")==raw,"exchange audit")
    print("Verified",TARGET.name)
