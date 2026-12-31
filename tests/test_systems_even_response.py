"""Check the pole, restored loads, phase inequality and the adverse finite tests."""
from hashlib import sha256
import json

import numpy as np
import pytest

from bhsm.systems.record_replay import assert_replay
from scripts import bhsm_even_loads as ref, bhsm_even_ratios as ratios
from bhsm.systems import even_feedback as ef, triad


def saved(name):
    return json.loads(ref.path(name+".json").read_bytes())


def result(n):
    doc = saved(f"response_{n}")
    source = ref.path(f"loads_{n}.json").read_bytes().replace(b"\r\n",b"\n")
    assert doc["inputs_sha256_lf"]==sha256(source).hexdigest()
    for report in (doc,json.loads(source)):
        assert report["checkpoint"]==ref.BASE
        assert not any(report[k] for k in ("encapsulation_proved","formation_selected",
            "full_nonlinear_solution","stability_proved","physical_prediction","formal_promotion"))
    return doc["results"]


def test_mirrors_and_repeated_factors():
    a = np.array([2+3j,-4+1j,.2-1j])
    b = np.array([ef.product(a,p) for p in ef.PAIRS])
    assert len(ef.PAIRS)==len(ef.TRIPLES)==12
    assert ef.PAIRS==ref.PAIRS and ef.TRIPLES==ref.TRIPLES
    for key in ef.TRIPLES:
        factors = ef.factors(a,b,key)
        assert len(factors)==1+len(set(key))
        assert np.allclose(factors,ef.product(a,key))


@pytest.mark.parametrize("n",[16,24])
def test_resolved_sources_and_dipoles(n):
    doc = saved(f"loads_{n}")
    src = ref.path(f"loads_{n}.npz")
    assert doc["npz_sha256"]==sha256(src.read_bytes()).hexdigest()
    table = result(n)["matched"]
    with np.load(src,allow_pickle=False) as data:
        for i,row in enumerate(doc["results"]["returns"]):
            assert tuple(row["key"])==ef.TRIPLES[i]
            assert len(data[f"return_{i}"])==len(row["labels"])
            assert max(row["checks"][k] for k in ("charged","shear","norm"))<1.e-10
            assert len(row["labels"])==len(set(row["key"]))+1
    assert table["reconstruction_error"]<1.e-12
    assert max(abs(p["new_dipole"]-p["reference_dipole"]) for p in table["checks"])<1.e-8
    assert max(p["new_dipole"] for p in table["checks"])>1.e-5
    parts = np.array([table[k] for k in ("linear","resonant","remaining_direct","mean","double")])
    assert np.allclose(parts.sum(axis=0),table["full"],atol=1.e-13,rtol=0.)
    assert (parts[:2].sum(axis=0)<0).all()
    assert np.array_equal(np.sign(table["full"]),[1,1,-1])
    assert parts[:-1].sum(axis=0)[1]<0


@pytest.mark.parametrize("n",[16,24])
def test_stationary_scale_and_dynamic_checks(n):
    doc = result(n)
    p = doc["scale"]
    assert abs(p["rate"]-np.sqrt(2))<1.e-9 and abs(p["volume_slope"]-3)<1.e-9
    assert p["bracket"][0]>0>p["bracket"][1]
    assert max(p["paired_norm"]+[p[k] for k in ("retained","omitted","longitudinal",
           "relative_energy","nonuniform","shear","maxwell","sky")])<1.e-8
    assert all(v["scale_gain"]>1. and v["error"]<1.e-10 for v in p["step"])
    for test in doc["finite"]:
        assert max(test["even_stage_checks"])<2.e-5
        assert test["lower_ratio"]>0
        initial = test["points"][0]
        assert max(abs(np.array(initial["counts"])))<1.e-9
        for p in test["points"]:
            assert min(p["even_squares"])>=0 and p["reality"]<1.e-7
            assert np.allclose(np.add(p["counts"],p["even_squares"]),p["retained_numbers"],
                               rtol=1.e-9,atol=1.e-14)
        if test["projection"]=="matter":
            assert test["failed"] is None
            if test["scale"]==1.:
                p = next(v for v in test["points"] if v["t"]==4)
                change = np.subtract(p["retained_numbers"],initial["retained_numbers"])
                assert change[0]<-1.e-5 and change[1]>5.e-6
                assert p["amplitudes"][1]>1.03*initial["amplitudes"][1]


def test_alternative_projection_failures_are_preserved():
    trials = result(16)["finite"]
    failures = [q for q in trials if q["failed"]]
    assert len(failures)==2
    assert all(q["projection"]=="field" and q["scale"]==1. for q in failures)
    runs = [q for q in trials if q["scale"]==.25]
    assert len(runs)==2 and all(q["failed"] is None for q in runs)
    assert np.allclose(*(q["points"][-1]["amplitudes"] for q in runs),rtol=1.e-5)


def test_phase_bound_against_original_vector_field():
    raw = ref.old.inputs()
    doc = saved("ratios")
    a = np.array(doc["launch"])
    for row in doc["results"]:
        n = row["n"]
        obs = result(n)["matched"]
        c,r = triad.extract(raw[f"triad_{n}"]["results"]["cubic"],"charged")
        rate = np.asarray(obs["linear"])
        ranges = obs["phase"]["necessary_mean_square"]
        assert ranges[2][1]<ranges[0][0]
        assert row["low"]<.935 and row["high"]>4.95
        u,h = complex(*row["first"]),complex(*row["third"])
        for v,w,phi in ((.25,3.,-.8),(.935,.2,2.1),(1.,1.,0.),(4.95,2.,1.5)):
            z = a*np.array([1.,v,w*np.exp(.5j*phi)])
            g = (ref.triad_stability.rhs(z,rate,c,r)/z).real/rate
            check = row["offset"]+row["v2"]*v*v+row["w2"]*w*w
            check += v*((u*w*w-h.conjugate())*np.exp(1j*phi)).real
            assert abs(g[0]-g[2]-check)<1.e-8
            if v>=.935:
                assert check>0.
    assert doc["old_orbit"]["minimum"]<.71
    # _cycle integrates log amplitudes with DOP853 at rtol=2e-9, atol=2e-11.
    # Compare the small return gap absolutely and the other orbit outputs
    # relatively, at 1/10 and 1/100 of those respective solver tolerances.
    def orbit_error(keys, value):
        if keys == ("old_orbit", "gap"):
            return 2e-12
        if keys[0] == "old_orbit" and keys[1] in (
                "min_amplitudes", "max_amplitudes", "minimum", "maximum", "period"):
            return 2e-11*abs(value)

    assert_replay(ref.path("ratios.json"),
                  "85f527e0b1785c3e7e05aa9d2e6e7b411601b91e9d1b2fa1edfb7abae6cfa00d",
                  ratios.run(), ratios.run(), orbit_error)
