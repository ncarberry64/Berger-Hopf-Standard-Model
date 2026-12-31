"""Check the parent-frame archives and tabulate force, balance and recurrence."""
from hashlib import sha256
import json
from pathlib import Path

import numpy as np


ROOT=Path(__file__).resolve().parents[1]/"artifacts"/"systems"
TAGS=("long","time","fine","minus","plus","mixed","quartic","angular")


def verify_inputs():
    """The measurement consumes the even loads, the launch consumes the cubic history."""
    def source(name,expected=None):
        path=ROOT/f"{name}_16.json"
        raw=path.read_bytes().replace(b"\r\n",b"\n")
        record=json.loads(raw)
        if expected is not None and record["inputs_sha256_lf"]!=expected:
            raise ValueError(f"unexpected input chain for {name}")
        digest=record.get("sha256",record.get("npz_sha256"))
        if digest is not None and sha256(path.with_suffix(".npz").read_bytes()).hexdigest()!=digest:
            raise ValueError(f"bad data checksum for {name}")
        return sha256(raw).hexdigest()
    even=source("even_loads")
    columns=source("fourth_columns",even)
    third=source("fifth_third",columns)
    cubic=sha256((columns+third).encode()).hexdigest()
    source("fourth_mean",columns)
    source("fifth_double",cubic)
    source("parent_launch",cubic)
    for tag in TAGS:
        source("parent_"+tag,even)


def load(tag):
    path=ROOT/f"parent_{tag}_16.npz"
    record=json.loads(path.with_suffix(".json").read_bytes())
    if sha256(path.read_bytes()).hexdigest()!=record["sha256"]:
        raise ValueError(f"{tag} archive checksum mismatch")
    with np.load(path,allow_pickle=False) as archive:
        data=archive["series"]
    diag=record["diagnostics"]
    if diag["tag"]!=tag or not np.isfinite(data).all():
        raise ValueError(f"{tag} invalid trajectory")
    return diag,record["results"],dict(zip(diag["columns"],data.T))


def force_check(diag,marks,col,width=9):
    """Local polynomial derivative at the last circuit, including guard points."""
    steps,periods=diag["parameters"][2:4]
    j=steps*periods
    t=(col["k"][-width:]-j)*2*np.pi/steps
    p=col["P"][-width:]
    # The archive contains one or two time steps beyond the last mark.
    dP=np.polynomial.polynomial.polyfit(t,p-p[-1],width-1)[1]
    force=marks[-1]["audit"]["force"]
    return dP/force-1


def report(tag):
    d,marks,col=load(tag)
    steps,periods=d["parameters"][2:4]
    k=steps*periods
    score=np.maximum.reduce([col[s][steps:k+1] for s in ("charge","em","shear")])
    np.testing.assert_allclose(score.min(),d["min_score"],rtol=1.e-10)
    assert score.argmin()+steps==d["min_step"]
    print(tag,"   start N-1",*(f'{col[s][0]-1:.5g}' for s in ("N1","N2")),
          "    min max bound",f'{100*score.min():.6g}%')
    print("  trip   a-1         local lower % (charge, EM, shear)   light gain %    C, J1, J2")
    for j,x in enumerate(marks):
        c=x["audit"]["relative_constraints"]
        delta=col["size"][j*steps]
        l=x["moving"]["lower"]
        print(f'    {j}  {delta: .6e}',*(f'{100*l[p]:10.6f}' for p in ("charge","em","shear")),
              f'{100*x.get("light_norm_gain",0.):10.6f}',*(f'{v: .4g}' for v in c))
    print("  corrected C diagnostic at launch",f'{marks[0]["remaining"][0]:.6g}',
          "   last force fractional error (7 and 9 nodes)",
          *(f'{force_check(d,marks,col,w):.7g}' for w in (7,9)))
    return marks[-1]["scale"]


def launch_differences():
    """Cancel quadratic and quartic errors on two overlapping amplitude triples."""
    rec=json.loads((ROOT/"parent_launch_16.json").read_bytes())
    for n in (21,25,29):
        rows=[r for r in rec["results"] if r["order"]==n]
        np.testing.assert_array_equal([r["factor"] for r in rows],[.5,1,2,3])
        half,one,two,three=[np.array(r["constraints"]) for r in rows]
        yield n,(two-20*one+64*half)/45,(three-6*two+15*one)/360


def read_phases():
    """Read the charged sidebands on the original three columns, after evolution."""
    import sys
    sys.path.insert(0,str(ROOT.parents[1]))
    from scripts import bhsm_fourth_action as fa
    from scipy import linalg as la
    r=fa.inputs(16)[0]
    d=r.response.d
    left=la.pinv((r.columns[:,:d.n]*d.scale[:d.n]).T)
    np.testing.assert_allclose(np.dot([-1,-1,2],r.k),0.,atol=1.e-12)
    for tag in TAGS:
        diag,marks,col=load(tag)
        with np.load(ROOT/f"parent_{tag}_16.npz",allow_pickle=False) as pack:
            z=np.array([left@pack[f"trip{j}_y1"] for j in range(len(marks))])
        u=z/z[0]
        slip=np.angle(u[:,2]**2/(u[:,0]*u[:,1]))
        print(tag,"phase slip",slip,"final gains",abs(u[-1])-1,
              "linear gains",np.expm1(marks[-1]["t"]*np.imag(r.zs)))


if __name__=="__main__":
    verify_inputs()
    last={tag:report(tag) for tag in TAGS}
    d,marks,_=load("long")
    gain=d["analytic"]
    print("32-step free growth per trip",gain,
          "   w0 third to second ratio",last["long"]/marks[-2]["scale"])
    print("Effective linear launch from final w0",last["long"]/gain**3)
    print("Symmetric response / free linear prediction",
          (last["plus"]-last["minus"])/(2*2.**-51*gain**3))
    read_phases()
    for n,x,y in launch_differences():
        print(n,"effective sixth order (C, J1, J2)",x,y)
