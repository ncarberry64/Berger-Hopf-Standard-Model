"""Positivity diagnostic for the two-axis optical distribution on the solved grids."""
from pathlib import Path
import sys
import argparse
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.bhsm_two_axes import ar,tr,fm,inputs,BASE,ROOT,require
from bhsm.systems.triad_optical import Flow
from bhsm.systems import mixed_bends as mb


def calculate(n,archive):
    _,r,_,data,launch,digest = fm.fc.drv.inputs(n)
    require(archive["inputs_sha256_lf"]==digest,"matching primary modes")
    grid = r.grid
    sol = fm.fc.pairs(r,data)
    rate = (r.bg.w@r.bg.S**4)/(r.bg.w@r.bg.S**3)
    flow = Flow(grid,r.ws,r.zs)
    # The exchanged absolute value has no phase convention ambiguity.
    def exchange(x):
        return np.roll(x[:,::-1],grid.steps//2,axis=0)
    end = launch/16*np.exp(4*np.pi*r.zs.imag/rate)
    one = sum(2*abs(flow.first[i].b)*end[i-1] for i in tr.LABELS)
    two = np.zeros_like(one)
    for keys in (tr.BEATS,tr.PAIRS):
        mb.induced(r,[sol[p] for p in keys])
        for p in keys:
            wave = sol[p].induced + flow._quadratic(p).b
            two += (1 if tr.reverse(p)==p else 2)*abs(wave)*ar.tc._factor(p,end)
    one += exchange(one)
    two += exchange(two)
    del flow,sol
    mb.extend(r)
    v = np.stack([grid.orbit(t)[2] for t in grid.times])
    first = {j:mb.incident(r,j,v) for j in (1,2,3,4,5,6,-4,-5,-6)}
    cross = np.zeros_like(one)
    for sign in (1,-1):
        sectors = mb.load(r,sign,mb.PAIRS,archive,motions=False)
        mb.induced(r,list(sectors.values()))
        for i,j in mb.PAIRS:
            src = mb.optical_source(r,(i,sign*(j+3)),v,first)[1]
            cross += 2*end[i-1]*end[j-1]*abs(src+sectors[i,j].induced)
    require(np.min(grid.i0)>0,"positive background")
    parts = np.array([one,two,cross])/grid.i0
    def floor(scale):
        return float(1-np.max(parts[0]*scale+(parts[1]+parts[2])*scale**2))
    result = dict(orders=r.orders, nodes=one.size, base_min=np.min(grid.i0),
                  maxima=np.max(parts,axis=(1,2,3)),floor16=floor(1.),floor32=floor(.5),
                  floor64=floor(.25))
    print(n,result,flush=True)
    return result


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    op = parser.add_mutually_exclusive_group(required=True)
    op.add_argument("--write",action="store_true")
    op.add_argument("--check",action="store_true")
    args = parser.parse_args()
    hashes = {}
    a = inputs("mixed_bends",hashes)
    rows = {str(n):calculate(n,a["results"][str(n)]) for n in (16,24)}
    raw = fm.fc.ref.plain(dict(checkpoint=BASE,hashes=hashes,results=rows,
             scope="fraction of stationary brightness on sampled rays through degree two over 4 pi normal time",
             maxima=["linear","same-axis quadratic","mixed quadratic"],
             physical_prediction=False,stability_proved=False,FULL_BHSM_COMPLETE=False))
    dest = ROOT/"axes_brightness.json"
    if args.write:
        dest.write_bytes(raw)
    require(dest.read_bytes().replace(b"\r\n",b"\n")==raw,"brightness")
    print("Verified",dest.name)
