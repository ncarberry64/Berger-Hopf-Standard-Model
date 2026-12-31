"""Harmonic identity, orientation and return tests."""
import json
from math import factorial
from fractions import Fraction

import numpy as np

from scripts import bhsm_harmonic as driver
from bhsm.systems import harmonic_contact as contact, harmonic_relations as hr
from bhsm.systems import triad, triad_trial as tt


def read(part):
    item = json.loads(driver.path(part).read_bytes())
    assert item["checkpoint"]==driver.BASE and item["inputs_sha256_lf"]==driver.INPUTS
    assert item["turns"]==1432 and item["additional_trips"]==0
    assert not any(item[k] for k in ("physical_prediction","formal_promotion","stability_proved",
                   "full_nonlinear_solution","physical_seed_identified","encapsulation_proved",
                   "formation_selected","FULL_BHSM_COMPLETE"))
    return item["results"]


def test_structural_relation_and_counterexample():
    assert len(driver.inputs())==23
    record = read("relations")
    k = hr.carrier_relation()
    assert np.array_equal(k,[-1,-1,2]) and k@triad.CENTERS==sum(k)==0
    assert [v["gap_ratio"] for v in record["supplied_generators"]]==[1,2]
    assert all(v["allowed"] for v in record["supplied_generators"])
    assert [v["mismatch"] for v in record["supplied_generators"]]==[0,-1]
    for row in record["resolutions"]:
        assert row["phase_rate"]>0 and row["log_modulus_rate"]>0
        assert row["min_quadratic_divisor"]>0 and row["max_dipole"]>5.e-8
        u = row["cutoff_test"]
        assert u["growth_floor"]>0 and u["light_limit"]<u["minimal_turn_amplitude"]<row["section"][0]


def test_rephasing_and_weight_equations():
    raw = driver.inputs()
    k = hr.carrier_relation()
    alpha = np.array([.34,-.63,1.89])
    x = np.array([1.3+.2j,.14-.27j,.5+.36j])
    def product(y):
        return y[2]**2*(y[0]*y[1]).conjugate()
    for row in read("relations")["resolutions"]:
        data = raw["triad_"+str(row["n"])]["results"]
        for name,m in row["readings"].items():
            c,r = triad.extract(data["cubic"],name)
            rho = np.r_[r[:2],r[2].conjugate()]
            assert np.allclose(rho*np.exp(-1j*(k@alpha))*product(x*np.exp(1j*alpha)),rho*product(x))
            null = np.array(m["exchange_null"])
            assert abs(null@rho)<1.e-9 and min(null)<0<max(null)
            assert not m["positive_norm"] and min(m["singular"])>1.e-8
            w = np.array(m["growth_normal"])
            p = np.array(m["required_fractions"])
            assert abs(w@row["growth"])<1.e-12 and abs(sum(w))<1.e-10
            assert abs((w/p)@rho)<1.e-7 and abs(w@c.real@p)>1.e-3
            assert m["positive_candidate"]==(name=="charged")


def test_unaveraged_extreme_harmonic():
    raw = driver.inputs()
    beta = np.arange(40)*2*np.pi/40
    for row in read("relations")["resolutions"]:
        rows = raw["triad_"+str(row["n"])]["results"]["cubic"]
        for name,m in row["readings"].items():
            v = tt.tensor(rows,name)
            w = np.array(m["growth_normal"])
            x = np.array([1.+.2j,.31-.13j,.57j])
            b = x[:,None]*np.exp(1j*triad.CENTERS[:,None]*beta)
            rates = (v@(b[tt.I]*b[tt.J]*b[tt.K].conj()))/b
            measured = 2*np.mean((w@rates.real)*np.exp(-8j*beta))
            lo = v[0,triad.TRIPLES.index((-1,2,2))]
            predicted = w[0]*lo.conjugate()*(abs(x[1])**2-complex(*m["fast_ratio"])*abs(x[0])**2)
            predicted *= np.exp(2j*np.angle(x[0]/x[1]))
            assert np.isclose(measured,predicted,atol=3.e-9,rtol=1.e-7)
            assert abs(m["fast_sine"])>.5


def test_surface_stress_inventory_and_sign():
    doc = read("contact")
    v = doc["selected"]
    assert len(doc["exploration"])==9
    assert sum(np.prod(r["crossing"])<0 for r in doc["exploration"])==3
    assert np.allclose(v["plus"]["coefficients"],-np.array(v["minus"]["coefficients"]))
    base = v["base_flow"]
    for sign in ("plus","minus"):
        p,s = v[sign],v[sign+"_flow"]
        assert p["floor"]>220 and max(abs(p[k]) for k in ("inventory_delta","energy_delta"))<1.e-10
        assert p["normalized_inventory"]==v["base_inventory"] and s["moment_error"]<1.e-10
        assert base["radial_pressure"]==s["radial_pressure"]
        assert base["one_way_power"]==s["one_way_power"]
        assert base["moment"]["total"]==s["moment"]["total"]
        assert np.sign(s["moment"]["crossing"])==(1 if sign=="plus" else -1)
        for scan in doc[sign]:
            assert len(scan["modes"])==3
            for pole in scan["modes"]:
                assert pole["growth"]>0 and max(pole["checks"].values())<1.e-8
                assert pole["phase_circumference"]>0 and pole["phase_charge_at_flow_level"]>0
    assert doc["plus"][-1]["modes"][1]["growth"]>doc["minus"][-1]["modes"][1]["growth"]


def test_disk_integrals_and_triples():
    fact = factorial
    def disk(i,j):
        return Fraction(fact(2*i)*fact(2*j),4**(i+j)*fact(i)*fact(j)*fact(i+j+1))
    c05 = -sum(k*(disk(0,i+1)+disk(1,i+1)) for i,k in enumerate((15,-70,63)))/128
    c61 = -sum(k*(disk(i,1)+disk(i+1,1)) for i,k in enumerate((-5,105,-315,231)))/256
    assert [c05,c61]==[Fraction(7,16384),Fraction(-49,393216)]
    x = read("relations")["doubled_preparation"]
    assert x["largest_magnitude_difference"]<1.e-9
    for key,sign in (("plus",1),("minus",-1)):
        r = x[key]
        assert len(r["restored"])==28 and r["disk_error"]<1.e-10
        assert np.isclose(r["disk_direct"],read("contact")["selected"][key+"_flow"]["moment"]["crossing"])
        assert np.allclose(r["closures"],sign*np.array([5/np.sqrt(33),-5*np.sqrt(15*9*39)/429]))


def test_orientation_and_passively_carried_labels():
    raw = driver.inputs()
    a,state = hr.coupled_response.fp.ec.build(raw["electron"],raw["circulation"])
    p,q,w,f = contact.grid(state,4.5/a.lam,64)
    original = hr.reconstruct(f,p,q,w,6,6)
    mirror = hr.reconstruct(f[:,::-1],p,q,w,6,6)
    parity = np.array([(-1)**j for i,j in original["indices"]])
    assert np.allclose(original["closures"],mirror["closures"])
    assert np.allclose(original["restored"]*parity,mirror["restored"])
    labels = hr.harmonics(f,p,q,w,original["indices"])
    # Algebraic pullback check for a positive momentum rescaling, no claim
    # that the synthetic factors themselves solve the field equations.
    alpha = np.exp(.3*p-.25*q*q)
    ref = np.ones_like(p)
    new_ref = ref*alpha**4
    ratios = {k:(v*alpha**4)/new_ref for k,v in labels.items()}
    measure = w*alpha**(-3)*new_ref**.75
    for indices in hr.TRIPLES:
        assert np.isclose(hr.triple_value(labels,w,indices),hr.triple_value(ratios,measure,indices))
