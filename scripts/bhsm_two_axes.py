"""Compare the two angular directions, including matched nonlinear return."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.bhsm_axes_return import BASE,ROOT,CUT,ar,tr,fm,require
from bhsm.systems import axes_balance as ab, return_exchange as re

TARGET = ROOT/"two_axes.json"


def inputs(name,hashes):
    file = ROOT/(name+".json")
    raw = file.read_bytes().replace(b"\r\n",b"\n")
    item = json.loads(raw)
    hashes[name] = sha256(raw).hexdigest()
    if "sha256" in item:
        path = file.with_suffix(".npz")
        require(sha256(path.read_bytes()).hexdigest()==item["sha256"], name)
        with np.load(path,allow_pickle=False) as x:
            return dict(x)
    require(item["checkpoint"]==BASE,name)
    return item


def merged_sky(n,charged,field,hashes,a,b):
    """Both edges of the neighboring bands, in the original passing senses."""
    from scripts import bhsm_sixth_base as base
    tag = "torque"+str({16:50,24:62}[n])
    data,_,h = base.read(tag,n)
    hashes[tag] = h
    parts,z,clock,amp = re.reconstruct(data["profiles"],field,charged,n,72)
    M = ar.matrix(parts,z,amp/16,clock[()].real)
    def f(c):
        return np.einsum("i,kij,j->k",c.conj(),M,c).real
    first,second = f(a),f(b.conj())
    raw = first+second
    return dict(core_transport=raw[2],core_torque=raw[4],core_change=raw[11],
                outer_in=raw[3],upper=first[0]+second[1],lower=first[1]+second[0],
                frame=raw[9],matter=raw[10],lorentz=raw[8])


def quadratic(n,charged,field,hashes):
    _,r,_,data,launch,digest = fm.fc.drv.inputs(n)
    hashes["even_loads_"+str(n)] = digest
    fields = {(j,):f for j,f in r.fields.items()}
    fields.update({p:x.field for p,x in fm.fc.pairs(r,data).items() if x.key==tr.df.O})
    rate = ar.tc.sp.lapse(r.bg,fields)[()].real
    a = np.exp(1j*ab.PHASE_A)
    b = np.exp(1j*ab.PHASE_B)
    split = np.sqrt(1+ab.RATIO_B**2)
    cases = dict(single=(a,0*b), unequal=(a,ab.RATIO_B*b), equal=(a,b),
                 mirror=(a,a.conj()), fixed_per_mode=(a/split,ab.RATIO_B*b/split))
    out = {}
    for tag,cut in (("narrow",CUT),("wide",2*CUT-1)):
        coeff = ar.measure(r.bg,r.zs,fields,tr.BEATS,cut)
        M = ar.matrix(coeff,r.zs,launch/16,rate)
        bounds = ar.sign_bounds(M)
        trials = {k:ar.sample(M,*v) for k,v in cases.items()}
        require(np.allclose(trials["mirror"][:6],trials["mirror"][6:12],rtol=1.e-13),
                "symmetric launch")
        pulse = ar.pulses(coeff,r.zs,launch/16,rate,*cases["unequal"])
        coarse = ar.pulses(coeff,r.zs,launch/16,rate,*cases["unequal"],count=1024)
        require(max(abs(pulse[k]-coarse[k]) for k in
                    ("rotation","frame","lorentz","current","both_measures"))<1.e-8,
                "resolved positive intervals")
        out[tag] = dict(trials=trials,bounds=bounds,matrices=tr.timing_series.pair(M),
                        unequal_rates=pulse)
    for tag in ("unequal","fixed_per_mode"):
        sky = merged_sky(n,charged,field,hashes,*cases[tag])
        x = out["narrow"]["trials"][tag]
        for j,k in ((0,"matter"),(2,"frame"),(3,"lorentz")):
            require(abs(sky[k]-x[j]-x[6+j])<1.e-16,"joint torque vs saved profiles")
        out["narrow"].setdefault("passing",{})[tag] = sky
    print(n,"six amplitudes",out["narrow"]["trials"]["unequal"],flush=True)
    return out


def quartic(n,row,quad,mixed):
    i = row["label"]
    require(row["mixed_sha256"]==sha256(json.dumps(mixed,sort_keys=True).encode()).hexdigest(),
            "mixed archive")
    require(row["primary"]==n,"primary order")
    weighted = (row["amplitudes"][i-1])**4
    checks = row["checks"]
    out = dict(launch_scale=weighted,weighted_omitted=weighted*np.array(checks["mean"]["omitted"]),
               weighted_angular=weighted*np.array(checks["whole"][-1]),
               weighted_norms=weighted*np.array(checks["numbers"]))
    for width in ("narrow","wide"):
        t = np.array(row["results"][width]["terms"])
        M = np.asarray(quad[width]["matrices"])@[1.,1j]
        require(np.allclose(M[:,i-1,i-1].real,t[0],rtol=1.e-7,atol=1.e-20),
                "single response in matched pair")
        require(np.allclose(ar.swap(t[0]),t[1],rtol=1.e-7,atol=1.e-20),
                "reflected B response in matched pair")
        equal = ar.matched(t,1,1)
        single = ar.matched(t,1,0)
        split = ar.matched(t,2**-.5,2**-.5)
        bounds = ar.quarter_bound(t)
        late = ar.later(row,width)
        require(min(bounds)>0 and min(late["minimum"])>0,"single family bounds")
        out[width] = dict(equal=equal, single=single, mixed=t[3],
                          split_fixed_power=split,lower=bounds,later=late,
                          fractional_extra_loss=(split[0]+split[6])/(single[0]+single[6])-1)
    return out


def run():
    hashes = {}
    mixed = inputs("mixed_bends",hashes)
    balance = inputs("axes_balance",hashes)
    field = inputs("field_exchange",hashes)
    charged = inputs("charged_exchange",hashes)
    results = {}
    for n in (16,24):
        m = mixed["results"][str(n)]
        quad = quadratic(n,charged,field,hashes)
        require(hashes["even_loads_"+str(n)]==m["inputs_sha256_lf"]==
                balance["hashes"]["even_loads_"+str(n)],"common background")
        curves = {}
        for i in tr.LABELS:
            row = inputs(f"axes_return_{n}_{i}",hashes)
            curves[str(i)] = quartic(n,row,quad,m)
        results[str(n)] = dict(quadratic=quad,matched=curves,
            integrated=balance["results"][str(n)]["cases"]["unequal"]["readings"]["change"])
    return fm.fc.ref.plain(dict(checkpoint=BASE,hashes=hashes,results=results,
        columns=row["columns"],lower_columns=["K loss","current loss","charge","EM","shear"],
        meaning="changes between the first two mean-normal-time means, oriented along each stationary rotation",
        phases_A=ab.PHASE_A, phases_B=ab.PHASE_B, ratios_B=ab.RATIO_B,
        scope="six free amplitudes through degree two, three matched two-axis families through degree four",
        physical_prediction=False,stability_proved=False,formation_selected=False,
        full_nonlinear_solution=False,FULL_BHSM_COMPLETE=False))


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    op = parser.add_mutually_exclusive_group(required=True)
    op.add_argument("--write",action="store_true")
    op.add_argument("--check",action="store_true")
    args = parser.parse_args()
    raw = run()
    if args.write:
        TARGET.write_bytes(raw)
    require(TARGET.read_bytes().replace(b"\r\n",b"\n")==raw,"paired axes")
    print("Verified",TARGET.name)
