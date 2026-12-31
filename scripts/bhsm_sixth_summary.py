"""Verify the sixth-order records and compare angular loads on the same state."""
import json
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_sixth_base as b, bhsm_sixth_optical as op, bhsm_overlap_budget as ob
import numpy as np


def digest(*values):
    return b.sha256("".join(values).encode()).hexdigest()


def audit():
    """Check byte identities, product order and source dependencies, without a full solve."""
    tags = ["action","dipole","contrast","bounds","proper","direction","cutoffs","radial"]
    tags += [kind+str(n) for n in op.GRIDS for kind in ("optical","mean")]
    store = {tag:b.read(tag) for tag in tags}
    def source(tag):
        return store[tag][1]["inputs_sha256_lf"]
    def raw(tag):
        return store[tag][2]
    def payload(tag):
        return store[tag][1]["sha256"]
    def check(tag,expected):
        b.require(source(tag)==expected,tag+" dependency")
    fifth = b.f.load(16,"return")[1]
    for tag in ("action","dipole","contrast"):
        check(tag,fifth)
    check("bounds",digest(raw("contrast"),raw("mean21")))
    check("proper",raw("contrast"))
    check("direction",digest(raw("contrast"),raw("proper"),payload("mean50")))
    def history(n):
        data = b.f.fc.path(f"columns_{n}.json").read_bytes().replace(b"\r\n",b"\n")
        doc = json.loads(data)
        buf = b.f.fc.path(f"columns_{n}.npz").read_bytes()
        b.require(doc["sha256"]==b.sha256(buf).hexdigest(),"cubic history")
        return b.sha256(data).hexdigest()
    check("cutoffs",digest(raw("proper"),history(16),history(24)))
    hp = b.old.load(16,"optical",history(16))[2]
    check("radial",digest(fifth,raw("action"),hp,*(payload("mean"+str(n)) for n in (50,21,25,29,37))))
    weights = store["radial"][0]["weight"]
    ref = store["optical50"][0]["load"]
    denom = weights@np.linalg.norm(ref,axis=1)
    results = []
    for n,flight in op.GRIDS.items():
        sky, mean = "optical"+str(n), "mean"+str(n)
        check(sky,fifth)
        check(mean,digest(fifth,raw("action"),raw(sky),hp))
        for tag in ("action",sky,mean):
            b.require(tuple(tuple(q["key"]) for q in store[tag][1]["results"])==b.KEYS, "keys")
        m,d,_ = store[mean]
        b.require(d["diagnostics"]["flight"]==flight, "angular order")
        scale = m["row_scale"]
        relative = (weights@abs(m["omitted"]))/(weights@scale)
        np.testing.assert_allclose(relative,d["diagnostics"]["times"][0]["relative"],rtol=1.e-10)
        _,p,q = m["optical"].T
        diff = store[sky][0]["load"]-ref
        results.append(dict(order=n,flight=flight,relative=relative,
                            worst=np.max(abs(m["omitted"])/scale,axis=0),
                            active=weights@abs((p+q)/2),passive=weights@abs((p-q)/2),
                            load_change=(weights@np.linalg.norm(diff,axis=1))/denom))
    launch = json.loads(ob.OUTPUT.read_bytes())
    b.require(launch["inputs_sha256_lf"]==ob.INPUTS,"overlap inputs")
    return results


if __name__=="__main__":
    for row in audit():
        print(row["order"],row["flight"],"relative",row["relative"],"worst",row["worst"],
              "optical active, passive",row["active"],row["passive"],"load vs 50",row["load_change"])
