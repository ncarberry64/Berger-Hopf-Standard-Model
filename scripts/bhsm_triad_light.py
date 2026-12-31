"""Test nonnegative optical brightness on the formal charged running branch."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import sys

if __name__ == "__main__":
    for name in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
        os.environ[name] = "1"

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_triad as driver
from bhsm.systems import triad, triad_stability as st
from bhsm.systems.triad_optical import Flow
from bhsm.systems.gap_metric import require
import numpy as np


def limits(g, flow, sol, lo, hi):
    """Upper bound at a chosen spatial azimuth, uniform in all other phases."""
    require(np.all(g.i0 > 0) and np.all(hi >= lo) and np.all(lo >= 0), "amplitude box")
    first = [flow.first[j].b/g.i0 for j in triad.LABELS]
    b = {p:(flow.direct[p].b+sol[p].induced)/g.i0 for p in triad.BEATS+triad.PAIRS}
    diagonal = [b[-i,i].real for i in triad.LABELS]
    def upper(x, j, power=2):
        return np.maximum(x*lo[j]**power,x*hi[j]**power)

    # No azimuth chosen yet. Keep the signs of all self means.
    means = 1.+sum(upper(x,j) for j,x in enumerate(diagonal))
    beats = sum(2*abs(b[-i,j])*hi[i-1]*hi[j-1] for i,j in triad.PAIRS if i!=j)
    unaligned = beats+sum(2*abs(b[i,j])*hi[i-1]*hi[j-1] for i,j in triad.PAIRS if (i,j)!=(1,1))
    unaligned += sum(2*abs(first[i])*hi[i] for i in (1,2))
    bound = np.full_like(means,np.inf)
    angle = np.zeros_like(bound)
    for phase in np.arange(32)*np.pi/16:
        u = np.exp(1j*phase)
        value = (means+unaligned+upper(2*(u*first[0]).real,0,1)
                 +upper(2*(u**2*b[1,1]).real,0))
        angle[value<bound] = phase
        bound = np.minimum(value,bound)
    index = np.unravel_index(np.argmin(bound),bound.shape)
    t,i,j = index
    avg = np.mean(means+beats,axis=0)
    lower = 1.-np.mean(beats,axis=0)-sum(np.mean(upper(-x,j),axis=0) for j,x in enumerate(diagonal))
    # A cone covering the candidate and either relative phase. Normalize
    # by |A1|, bounding the other two from above without a lower bound.
    ratio = np.array([1.,.018,.27])
    offset = sum(2*abs(first[i])*ratio[i] for i in (1,2))
    cross = sum(2*(abs(b[-i,j])+abs(b[i,j]))*ratio[i-1]*ratio[j-1]
                for i,j in triad.PAIRS if i!=j)
    offset2 = diagonal[0]+cross+sum((np.maximum(diagonal[i],0)+2*abs(b[i+1,i+1]))*ratio[i]**2
                                   for i in (1,2))
    limit = np.inf
    for phase in np.arange(32)*np.pi/16:
        u = np.exp(1j*phase)
        linear = offset+2*(u*first[0]).real
        quadratic = offset2+2*(u**2*b[1,1]).real
        # Positive root of an upper bound with negative quadratic coefficient.
        inv = np.where(quadratic < 0, (np.sqrt(np.maximum(linear**2-4*quadratic,0))-linear)/2, 0.)
        at = np.unravel_index(np.argmax(inv),inv.shape)
        if inv[at] > 1./limit:
            limit = 1./inv[at]
            cone = dict(ratio=ratio, limit=limit, angle=phase, grid_index=list(map(int,at)),
                        p=g.p[at[1:]],q=g.q[at[1:]],tau=g.times[at[0]],
                        beta=linear[at],gamma=quadratic[at],
                        first=driver.triad.timing_series.pair(first[0][at]),
                        mean=diagonal[0][at], second=driver.triad.timing_series.pair(b[1,1][at]),
                        other_linear=offset[at], other_quadratic=offset2[at]-diagonal[0][at])
    require(np.isfinite(limit),"optical witness")
    return dict(cone=cone,box_min=lo, box_max=hi, upper_min=bound[index], angle=angle[index],
                grid_index=list(map(int,index)), p=g.p[i,j], q=g.q[i,j], tau=g.times[t],
                max_guaranteed_orbit_mean=np.max(lower), min_orbit_upper=avg.min(),
                weight_with_negative_upper=g.average((bound<0).astype(float)).real,
                means_upper=means[index], unaligned=unaligned[index],
                leading_at_index=driver.triad.timing_series.pair(first[0][index]),
                second_at_index=driver.triad.timing_series.pair(b[1,1][index]))


def path(n):
    return driver.path(n).with_name(f"triad_light_{n}.json")


def encode(n, replay):
    source = driver.path(n).read_bytes().replace(b"\r\n", b"\n")
    item = json.loads(source)
    d = item["results"]
    require(item["inputs_sha256_lf"]==driver.INPUTS and d["n"]==n, "coefficients")
    z = np.array(d["z"])@[1.,1j]
    c,r = triad.extract(d["cubic"],"charged")
    linear = -1j*(z-st.CARRIERS)
    cycle = st._running(linear,c,r,st._balances(linear,c,r)[-1])
    require(cycle["status"]=="formal cycle","charged phase cycle")
    run = triad.start(driver.inputs(), n, driver.SETTINGS[n])
    flow = Flow(run.grid,run.ws,run.zs)
    sol, audit = triad.second(run,flow)
    require(driver.clean(audit)==d["quadratic"],"replayed quadratic fields")
    lo = np.array(cycle["sampled_minimum"])
    hi = np.array(cycle["sampled_maximum"])
    checks = limits(run.grid,flow,sol,.99*lo,1.01*hi)
    print("Intensity",n,checks,flush=True)
    if replay:
        require(driver.clean(triad.cubic(run,flow,sol))==d["cubic"],"replayed cubic")
        print("Verified all cubic coefficients",n)
    report = dict(checkpoint=driver.BASE, source_sha256_lf=sha256(source).hexdigest(), n=n,
                  physical_prediction=False, exact_radiance=False, checks=checks)
    return (json.dumps(driver.clean(report),indent=2,sort_keys=True,allow_nan=False)+"\n").encode()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("order",type=int,choices=driver.SETTINGS)
    parser.add_argument("--replay",action="store_true")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check",action="store_true")
    group.add_argument("--write",action="store_true")
    args = parser.parse_args()
    data = encode(args.order,args.replay)
    out = path(args.order)
    if args.write:
        out.write_bytes(data)
    require(out.read_bytes().replace(b"\r\n",b"\n")==data,"saved optical checks")
    print("Wrote" if args.write else "Verified",out.name)
