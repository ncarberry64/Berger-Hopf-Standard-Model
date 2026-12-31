"""Moving-surface optical measurements with no additional injection."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_passing_regions as calc
from bhsm.systems import passing_regions as pr
b=calc.b
BASE="97edf50f7aabfa1dac24ab6f60a6d8849a253c5c"
TARGET=b.path("proper").with_name("passing_regions.json")


def run():
    launch=TARGET.with_name("joint_allowance.json").read_bytes().replace(b"\r\n",b"\n")
    trials=b.json.loads(launch)["results"]["runs"]
    bound=min(v["endpoint_inventory"][0] for v in trials.values())-1.e-8
    results={}
    sha={"allowance":b.sha256(launch).hexdigest()}
    for n,k in ((24,62),(16,50)):
        s=calc.inputs(n)
        data,doc,digest=b.read(f"passing{k}",n)
        b.require(doc["inputs_sha256_lf"]==s.digest,"same fields for sky and caps")
        b.require(tuple(tuple(x["key"]) for x in doc["results"])==pr.KEYS,"signed products")
        sha[str(n)]=digest
        results[str(n)]=pr.analyze(s,data,bound)
    return b.f.fc.ref.plain(dict(checkpoint=BASE,inputs_sha256_lf=sha,minimum_overlap_inventory=bound,
        whole_order=["scaled passing energy","rotation phi","rotation psi","inventory"],
        region_order=["scaled passing energy","directed flow","axial pressure","directed rotation"],
        assumptions=["same occupied, retarded history through degree four",
                     "independently moving cuts at fixed instantaneous fractions of proper volume",
                     "each starting magnitude up to reference/16, two 2 pi intervals in mean normal time",
                     "initial overlap is separate and its inventory is a necessary test only"],
        results=results,formation_selected=False,stability_proved=False,physical_prediction=False,
        full_nonlinear_solution=False,FULL_BHSM_COMPLETE=False))


if __name__=="__main__":
    a=b.arguments(__doc__)
    data=run()
    if a.write:
        TARGET.write_bytes(data)
    b.require(data==TARGET.read_bytes().replace(b"\r\n",b"\n"),"moving sky")
    print("Verified",TARGET.name)
