"""Test whether the autonomous projected modes can remain bounded in the weak range."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_sixth_base as b
from bhsm.systems import region_norm as rn

TARGET=b.path("proper").with_name("region_norm.json")


def run():
    results={}
    for n in (16,24):
        data,digest=b.f.load(n,"return")
        results[str(n)]=dict(history_sha256_lf=digest,**rn.evaluate(data))
    return b.f.fc.ref.plain(dict(checkpoint="97edf50f7aabfa1dac24ab6f60a6d8849a253c5c",
        results=results,lower_log_norm_rate="1/10000",independent_relative_variation="1/100",
        scope="Original three projected complex coordinates in the autonomous fifth degree system",
        assumptions=["Every direction in the box, including zero components, except the origin",
                     "Independent perturbations of each growth rate and each cubic and quintic rate component",
                     "Optical time, common stationary reference amplitude units for the box"],
        physical_prediction=False,stability_proved=False,full_nonlinear_solution=False,
        higher_order_remainder_bounded=False,FULL_BHSM_COMPLETE=False))


if __name__=="__main__":
    args=b.arguments(__doc__)
    raw=run()
    if args.write:
        TARGET.write_bytes(raw)
    b.require(TARGET.read_bytes().replace(b"\r\n",b"\n")==raw,TARGET.name)
    print("Wrote" if args.write else "Verified",TARGET.name)
