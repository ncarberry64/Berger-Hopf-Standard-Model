"""Repeat the weak comparison through quartic order at both available cutoffs."""
from fractions import Fraction as F
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_sixth_base as b
from bhsm.systems import sixth_contrast as sc, sixth_direction as sd, sixth_proper as sp
import numpy as np


def lower_history(n):
    """At order four, only the second-order lapse and the cubic primary enter."""
    r,fields,_,launch,_,digest = b.f.fa.inputs(n)
    N = sp.lapse(r.bg, {p:v for p,v in fields.items() if len(p)<=2})
    terms = sc.coefficients(r.bg, fields, degree=4)
    matrices = {name+"_"+key:M for name,t in terms.items()
                for key,M in sp.matrices(t,r.zs,N).items()}
    info = dict(order=n, auxiliary=r.orders, latitudes=len(r.bg.w), history=digest)
    return matrices, launch, info


def envelope(source, name, ratio, launch):
    """Negative absolute term sum of a comparison sixth-order matrix.

    This is a tolerance scale, never a model for the missing coefficients.
    """
    out = {}
    for tag, factor in (("average",abs(ratio)),("change",1)):
        M = source[f"{name}_{tag}_6"].copy()
        np.fill_diagonal(M,-abs(M.diagonal()))
        for p, v in sd.lower_form([(factor,M)],3,launch).items():
            out[p] = out.get(p,0)+v
    return out


def allowance(data, source, name, launch, multiplier):
    """Sufficient for the mean and excess tests despite a bounded residual."""
    ratio = F(19,10000)
    out = {}
    for task in ("average","excess"):
        def forms(k):
            A = data[f"{name}_average_{2*k}"]
            D = data[f"{name}_change_{2*k}"]
            return sd.lower_form([(1,A)] if task=="average" else [(1,D),(-ratio,A)], k, launch)
        if task == "average":
            M = source[f"{name}_average_6"].copy()
            np.fill_diagonal(M,-abs(M.diagonal()))
            bound = sd.lower_form([(1,M)],3,launch)
        else:
            bound = envelope(source,name,ratio,launch)
        parts = [forms(1),forms(2),{p:x*multiplier for p,x in bound.items()}]
        out[task] = [sd.cover(parts, face, F(1,16)) for face in range(3)]
    return out


def run():
    source, _, hd = b.read("proper")
    saved = {}
    reports = []
    for n in (16,24):
        data,a,record = lower_history(n)
        if n == 16:
            saved["launch"] = a
            for k,M in data.items():
                np.testing.assert_allclose(M, source[k], rtol=2.e-11, atol=1.e-32)
        b.require(np.array_equal(a,saved["launch"]), "common amplitude convention")
        record["fields"] = {}
        for name in ("charge","em","shear"):
            checks = allowance(data, source, name, a, MULTIPLIER)
            def value(tag,k):
                v = sc.products(a/64,k)
                return np.vdot(v,data[f"{name}_{tag}_{2*k}"]@v).real
            def scaled(M,k):
                x = sc.products(a,k)
                return M*np.outer(x,x)
            relative = []
            for k in (1,2):
                key = f"{name}_change_{2*k}"
                relative.append(np.linalg.norm(scaled(data[key]-source[key],k))/
                                np.linalg.norm(scaled(source[key],k)))
            pct = 100*sum(value("change",k) for k in (1,2))/sum(value("average",k) for k in (1,2))
            record["fields"][name] = dict(percent=pct, weighted_matrix_changes=relative,
                                           allowance=checks)
            print(n,name,pct,relative,flush=True)
        saved.update({f"n{n}_"+k:M for k,M in data.items()})
        reports.append(record)
    digest = b.sha256((hd+"".join(row["history"] for row in reports)).encode()).hexdigest()
    meta = dict(ratio="19/10000", cap="1/16", comparison_multiplier=MULTIPLIER,
                proper_digest=hd, inputs="signed retarded histories with separate order and grid refinements",
                meaning="Fourth-order comparison with a hypothetical adverse error allowance",
                sixth_order_recomputed_at_24=False, actual_error_enclosed=False)
    return digest, saved, reports, meta


MULTIPLIER = 3

if __name__ == "__main__":
    args = b.arguments(__doc__)
    b.save("cutoffs", *run(), args.write)
