"""A closed-surface budget of passing angular momentum and canonical work."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_passing_regions as calc
from bhsm.systems import torque_budget as tb
b=calc.b
BASE="0717e8fd6afc8189edefe34974d550bacb046268"
TARGET=b.path("proper").with_name("torque_budget.json")


def run():
    hashes={}
    results={}
    for n,k in ((24,62),(16,50)):
        s=calc.inputs(n)
        arrays=[]
        for tag in (f"torque{k}",f"passing{k}"):
            data,doc,h=b.read(tag,n)
            b.require(doc["inputs_sha256_lf"]==s.digest,"matching initial data")
            b.require(tuple(tuple(x["key"]) for x in doc["results"])==tb.se.KEYS,"same products")
            arrays.append(data["profiles"])
            hashes[tag]=h
        results[str(n)]=tb.analyze(s,*arrays)
        print(n,results[str(n)]["resolutions"]["72"]["regions"]["narrow"]["change"],flush=True)
    return b.f.fc.ref.plain(dict(checkpoint=BASE,hashes=hashes,results=results,
        components=tb.COMPONENTS,rows=tb.NAMES,torque_split=["lapse","shift","strain"],
        directed=["narrow","wide","bands"],convention="-phi high and +psi low only for directed totals",
        launch="reference / 16, phases 0.4, -0.7, 1.0",
        intervals="two 2 pi periods of mean normal proper time",degree=4,
        certificates="every nonzero mixture in reference/16 box, independent 1 percent variation on change matrices except nominal residual comparisons",
        physical_prediction=False,full_nonlinear_solution=False,FULL_BHSM_COMPLETE=False))


if __name__=="__main__":
    args=b.arguments(__doc__)
    raw=run()
    if args.write:
        TARGET.write_bytes(raw)
    b.require(raw==TARGET.read_bytes().replace(b"\r\n",b"\n"),"torque budget")
    print("Verified",TARGET.name)
