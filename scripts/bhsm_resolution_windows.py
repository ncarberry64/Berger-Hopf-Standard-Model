"""Refine the proper-time comparison on the full fifth-order history at primary order 24."""
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import argparse
import json
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_sixth_base as b
from bhsm.systems import resolution_windows as rw, sixth_contrast as sc
from bhsm.systems import sixth_proper as sp, sixth_direction as sd
import numpy as np


BASE = "97edf50f7aabfa1dac24ab6f60a6d8849a253c5c"
RATIO, UNCERTAINTY = F(19,10000), F(1,100)
CAP, START = F(1,16), F(1,64)
NAMES = ("charge","em","shear")
LIMITS = dict(charge=F(1,20),em=F(1,20),shear=F(1,5))


def path(ext):
    return b.path("proper").with_name("resolution_windows_24."+ext)


def read():
    report = json.loads(path("json").read_bytes())
    body = path("npz").read_bytes()
    b.require(report["checkpoint"] == BASE and sha256(body).hexdigest() == report["sha256"],
              "resolution archive")
    with np.load(BytesIO(body),allow_pickle=False) as pack:
        return dict(pack),report


def comparison(name, data, old, launch):
    """Compare full primary resolutions at fixed amplitude convention."""
    out = {}
    for tag in ("average","change"):
        errors = []
        for k in sc.BASES:
            key = f"{name}_{tag}_{2*k}"
            v = sc.products(launch,k)
            scale = np.outer(v,v)
            errors.append(np.linalg.norm((data[key]-old[key])*scale)/np.linalg.norm(old[key]*scale))
        out[tag] = errors
    return out


def section(matrices, launch, scale, phase):
    terms = rw.evaluate(matrices,launch*float(scale)*np.exp(1j*np.asarray(phase)))
    x = terms.sum(axis=1)
    pct = 100*np.diff(x)/x[:-1]
    return dict(scale=str(scale),phase=phase,intervals=len(x),first=terms[0],last=terms[-1],
                first_change_percent=pct[0],least_change_percent=min(pct),
                greatest_change_percent=max(pct),last_vs_first_percent=100*(x[-1]/x[0]-1))


def feedback_test(name, test):
    """Retain failed allowances and distinguish an unresolved bound from a sign."""
    attempts = {}
    for limit in (LIMITS[name],F(1,4),F(1,3),F(1,2),F(1)):
        try:
            return limit,test(limit),attempts
        except ArithmeticError as exc:
            attempts[str(limit)] = str(exc)
    raise ArithmeticError(f"no resolved feedback bound for {name}: {attempts}")


def half_control(data, launch):
    """Test the earlier uncapped claim and flag negative squared means."""
    out = sd.pure_second(data,launch,F(1,2))
    for row in out.values():
        row["positive_means"] = min(row["average"],row["average"]+row["change"]) > 0
        if not row["positive_means"]:
            row["percent"] = None
    return out


def run(n=24):
    s = b.inputs(n)
    old,_,proper_hash = b.read("proper")
    lower,_,lower_hash = b.read("cutoffs")
    a,zs = s.a,s.r.zs
    b.require(np.array_equal(a,lower["launch"]), "common reference amplitudes")
    rate = sp.lapse(s.r.bg,s.fields)
    timing = rw.timing(zs,a,rate,START,CAP)
    count = int(timing["estimated_intervals"])
    parts = sc.coefficients(s.r.bg,s.fields)
    data = dict(launch=a,zs=zs,lapse=np.asarray(list(rate.values())))
    rows = {}
    for name in NAMES:
        field = parts[name]
        data.update({f"{name}_{key}":value for key,value in sp.matrices(field,zs,rate).items()})
        matrices = rw.means(field,zs,rate,count)
        for k,M in matrices.items():
            key = f"{name}_average_{2*k}"
            np.testing.assert_array_equal(M[0],data[key])
            np.testing.assert_allclose(M[1]-M[0],data[f"{name}_change_{2*k}"],
                                       rtol=1.e-10,atol=1.e-32)
            data[f"{name}_windows_{2*k}"] = M
            for tag in ("average","change"):
                key = f"{name}_{tag}_{2*k}"
                if k < 3:
                    np.testing.assert_allclose(data[key],lower[f"n{n}_"+key],rtol=2.e-11,atol=1.e-32)
                if n == 16:
                    np.testing.assert_array_equal(data[key],old[key])
        tests = sd.certify(data,name,a,RATIO,CAP,UNCERTAINTY)
        chain = rw.sequence(matrices,a,RATIO,START)
        higher = {k:(data[f"{name}_change_{2*k}"],np.zeros_like(M[0]))
                  for k,M in matrices.items()}
        def repeat(limit):
            def pair(j):
                change = {k:(M[j+1],M[j]) for k,M in matrices.items()}
                return rw.feedback(change,a,limit,START)
            return rw.summarize(count,pair)
        limit,two_feedback,failed = feedback_test(name,
            lambda bound:rw.feedback(higher,a,bound,CAP,UNCERTAINTY))
        long_limit,series_feedback,missed = feedback_test(name,repeat)
        phases = [0.,0.,0.]
        nominal = section(matrices,a,START,phases)
        mixed = section({k:M[:2] for k,M in matrices.items()},a,CAP,[.4,-.7,1.])
        rows[name] = dict(two_intervals=tests,sequence=chain,nominal=nominal,mixed=mixed,
                          feedback_limit=str(limit),two_feedback=two_feedback,
                          feedback_unresolved=failed,sequence_feedback_limit=str(long_limit),
                          sequence_feedback=series_feedback,sequence_feedback_unresolved=missed,
                          weighted_changes_vs_16=comparison(name,data,old,a))
        print(n,name,nominal["first_change_percent"],mixed["first_change_percent"],
              count,nominal["last_vs_first_percent"],flush=True)
    rows["second_only"] = {str(x):sd.pure_second(data,a,x) for x in (CAP,F(1,4), F(27,100))}
    rows["second_only_half"] = dict(prior=half_control(old,a),current=half_control(data,a))
    for name in ("charge","em"):
        try:
            rows[name]["uncapped"] = sd.certify(data,name,a,F(1,1000),None,F(1,1000))
        except ArithmeticError as exc:
            rows[name]["uncapped"] = dict(unresolved=str(exc))
    diag = dict(auxiliary=s.r.orders,latitude_nodes=len(s.r.bg.w),launch=a,
                frequencies=b.tr.timing_series.pair(zs),timing=timing,lapse_keys=list(rate),
                proper_interval="2*pi",intervals=count,ratio=str(RATIO),
                two_interval_cap=str(CAP),relative_entry_variation=str(UNCERTAINTY),
                uncapped_ratio="1/1000",uncapped_entry_variation="1/1000",
                sequence_cap=str(START),sequence_entry_variation="0",
                final_lower_percent=float(100*((1+RATIO)**(count-1)-1)),
                fifth_history=s.digest,proper_16=proper_hash,cutoffs_16=lower_hash,
                assumptions=["One axis and three independent complex amplitudes",
                             "Past-decaying history with the original moving scale and mean lapse",
                             "Consecutive sixth-degree proper-time means from one initial slice"],
                scope="Rational inequalities on stored binary matrices",
                remainder_bound=False,finite_evolution=False,phase_lock_required=False)
    digest = sha256((s.digest+proper_hash+lower_hash).encode()).hexdigest()
    return digest,data,rows,diag


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    group = cli.add_mutually_exclusive_group(required=True)
    group.add_argument("--write",action="store_true")
    group.add_argument("--check",action="store_true")
    args = cli.parse_args()
    digest,data,rows,diag = run()
    buf = BytesIO()
    np.savez_compressed(buf,**data)
    payload = buf.getvalue()
    record = b.f.fc.record(24,digest,rows,"Conditional sixth-degree proper-time comparison")
    record.update(checkpoint=BASE,sha256=sha256(payload).hexdigest(),diagnostics=diag)
    for ext,expected in (("npz",payload),("json",b.f.fc.ref.plain(record))):
        target = path(ext)
        if args.write:
            target.write_bytes(expected)
        seen = target.read_bytes()
        b.require((seen.replace(b"\r\n",b"\n") if ext=="json" else seen)==expected,target.name)
        print("Wrote" if args.write else "Verified",target.name)


if __name__ == "__main__":
    main()
