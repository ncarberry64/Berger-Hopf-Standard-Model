"""Check all signed quartets, number conservation, independent shape tests and controls."""
from hashlib import sha256
import json
from types import SimpleNamespace as NS

import numpy as np
import pytest
from scipy import linalg as la

from scripts import bhsm_fourth_columns as fc, bhsm_fourth_bound as bound
from bhsm.systems import fourth_mean as fm, fourth_contrast as cx, triad as tr


def read(tag,n):
    b=fc.path(f"{tag}_{n}.json").read_bytes().replace(b"\r\n",b"\n")
    doc=json.loads(b)
    assert doc["n"]==n and doc["checkpoint"]==fc.BASE
    assert not any(doc[key] for key in ("stability_proved","physical_seed_identified",
          "encapsulation_proved","full_nonlinear_solution","physical_prediction","formal_promotion"))
    if "sha256" in doc:
        assert sha256(fc.path(f"{tag}_{n}.npz").read_bytes()).hexdigest()==doc["sha256"]
    return doc,sha256(b).hexdigest()


def complex_rows(a):
    return np.asarray(a)@[1.,1j]


def test_signed_convolutions_and_independent_source():
    all_keys=set(fm.QUARTETS)
    expanded=all_keys|set(map(tr.reverse,all_keys))
    assert len(all_keys)==21 and len(expanded)==36
    assert len(fm.groupings((-2,-1,1,2)))==15
    assert len(fm.groupings((-1,-1,1,1)))==9
    for q in expanded:
        assert all(tuple(sorted(p+b))==q for p,b in fm.splits(q))
        assert all(abs(sum(np.sign(a)))<=2 for a,_ in fm.splits(q))
    # With zero Hamiltonian drive, nonzero lower-order columns must give a
    # failed number test. The routine cannot enforce cancellation by construction.
    bg=NS(w=np.array([1.]),ket=[NS(rows=np.ones((1,2,2)))]*2)
    key=(-1,-1,1,1)
    values={}
    for p,_ in fm.splits(key):
        state=NS(rows=np.ones((1,2,2)),radial=np.zeros((1,2,2)),key=(0,0),y=np.array([.5]))
        values[p]=NS(ket=[state]*2,bra=[state]*2)
    bg.ket=[state]*2
    ops={p:{k:np.zeros((1,)+(3,)*i) for k,i in tr.spin.RANK.items()} for p in values}
    u=fm.numbers(bg,key,values,ops,np.array([1+.02j]))
    assert np.all(u.mean==0) and np.all(u.defect.real>0)


@pytest.mark.parametrize("n",[16,24])
def test_unforced_numbers(n):
    columns,c0=read("columns",n)
    assert len(columns["results"])==18
    assert max(v["relative"] for v in columns["results"])<1.e-10
    action,c1=read("action",n)
    sky,c2=read("optical",n)
    result,c3=read("mean",n)
    assert action["inputs_sha256_lf"]==sky["inputs_sha256_lf"]==result["inputs_sha256_lf"]==c0
    desc=result["results"]
    assert desc["action_sha256_lf"]==c1 and desc["optical_sha256_lf"]==c2
    assert max(x["relative_trace"] for x in sky["results"])<1.e-12
    assert max(action["results"]["peak_relative"])<1.e-8
    for p,row,column in zip(fm.QUARTETS,action["results"]["terms"],desc["terms"],strict=True):
        assert tuple(row["key"])==tuple(column["key"])==p
        assert max(column["relative"])<5.e-8
        assert max(column["source_error"])<1.e-8 and column["scaled"]<1.e-12
        mean=complex_rows(column["mean"])
        outside=complex_rows(row["interference"]).sum(axis=0)
        assert np.allclose(mean+outside,complex_rows(column["number_error"]),
                           rtol=1.e-4,atol=1.e-10*(1+max(abs(mean))))
    assert max(max(s["omitted"]) for s in desc["terms"])>1.
    assert max(abs(x) for x in desc["snapshots"][0]["defect"])<1.e-10
    assert abs(desc["snapshots"][0]["inventory"])<1.e-10
    assert read("bound",n)[0]["inputs_sha256_lf"]==c3


@pytest.mark.parametrize("n",[16,24])
def test_frame_and_switch_on(n):
    doc,_=read("launch",n)
    assert doc["inputs_sha256_lf"]==read("columns",n)[1]
    s=doc["results"]
    a,b=s["cases"][0],s["cases"][-1]
    assert s["reconstruction"]<1.e-9
    assert b["peak"]>10*a["peak"] and b["frame_error"]<.001
    assert max(abs(np.array(b["product_defect"])))<5.e-9
    assert abs(b["defect"][2][0])>5.e-6 and abs(b["defect"][0][0])>1.e-5
    assert abs(b["late_defects"][0][0])<1.e-10
    assert max(abs(np.array(b["product_defect"])))<max(abs(np.array(a["product_defect"])))/10
    if n==16:
        assert np.allclose(s["prior"][-1]["scaled"],a["defect"][0],rtol=.005,atol=0.)


@pytest.mark.parametrize("n",[16,24])
def test_circuit_bounds_and_independent_quadratic_forms(n):
    saved=read("mean",n)[0]["results"]
    prior=fc.ref.old.inputs()["replacement_work"]["results"]["resolutions"]
    shapes=next(row["shapes"] for row in prior if row["n"]==n)
    a=np.array(saved["launch"])
    z=a*np.exp(1j*np.array([-.5,.02,.13]))
    u=np.array([z[i-1]*z[j-1] for i,j in fm.SUMS])
    for k,parts in saved["contrasts"].items():
        g=complex_rows(parts["average"]["quadratic"])
        change=complex_rows(parts["difference"]["quadratic"])
        assert np.allclose(np.vdot(u,cx.lifted(change)@u),np.vdot(z,z)*np.vdot(z,change@z),
                           rtol=1.e-9,atol=1.e-27)
        if k in shapes:
            expected=shapes[k]["intervals"][0]["averaged"]
            assert np.allclose(la.eigvalsh(change,g),expected,rtol=1.e-8,atol=1.e-11)
    test=read("bound",n)[0]["results"]
    assert test["lower_radius"]>.005
    assert all(min(x["remaining"].values())>0 for x in test["tests"])
    p=test["point"]
    assert p["shear_difference"][1]<p["charge_difference"][0]<p["em_difference"][0]
    assert p["shear_average"][1]<p["em_difference"][0]
    assert bound.compute(n)[f"bound_{n}.json"]==fc.path(f"bound_{n}.json").read_bytes().replace(b"\r\n",b"\n")
