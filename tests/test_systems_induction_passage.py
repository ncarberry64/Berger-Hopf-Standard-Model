"""Causal transfer on the original response, with independent crossing checks."""
from hashlib import sha256
import json

import numpy as np
from scipy.special import roots_legendre

from scripts import bhsm_induction_passage as driver
from scripts import bhsm_induction_products as products, bhsm_induction_source as source
from bhsm.systems import induction_passage as ip


def reports():
    for row in json.loads(products.OUTPUT.read_bytes())["results"]:
        n = row["n"]
        record = driver.path(n).read_bytes().replace(b"\r\n",b"\n")
        entry = json.loads(record)
        assert entry["checkpoint"]==driver.BASE and entry["inputs_sha256_lf"]==driver.INPUTS
        assert row["source_sha256_lf"]==sha256(record).hexdigest()
        assert entry["turns"]==1432 and entry["additional_trips"]==0
        assert not any(entry[k] for k in ("formation_selected","physical_seed_identified",
                       "physical_prediction","formal_promotion","stability_proved",
                       "full_nonlinear_solution","encapsulation_proved","FULL_BHSM_COMPLETE"))
        yield row,entry["results"]


def test_split_hemispheres_and_lengths():
    a,b = (ip.hemisphere(22,j) for j in (1,-1))
    assert max(abs(a.L+b.L-np.pi))<1.e-12
    for s in (a,b):
        # Radial displacement vanishes at the previous crossing and has the
        # opposite sign to the current radial speed on the preceding arc.
        def height(t):
            return np.sin(t)*(s.p*s.q*np.sin(t)+s.u*np.cos(t))
        assert max(abs(height(-s.L)))<1.e-12
        assert max(s.side*height(-s.L/2))<0
        assert np.isclose(s.w@abs(s.u),.25) and np.isclose(s.w@(s.u*s.u),1/6)
        assert abs((s.w*abs(s.u))@s.L-np.pi/8)<1.e-12


def test_arcs_and_coupled_work():
    assert len(driver.inputs())==25
    gaps = []
    for _,d in reports():
        assert [r["index"] for r in d["modes"]]==[1,2,0]
        for m in d["modes"]:
            f,c,b = m["fine"],m["coarse"],m["balance"]
            assert abs(1+np.exp(1j*np.pi*complex(*m["z"]))-complex(*m["new_at_entry"]))<3.e-11
            assert f["checks"]["orbit_integral"]<1.e-12 and f["checks"]["normal_density"]<1.e-11
            assert max(b["checks"].values())<1.e-8
            assert abs(sum(b["terms"].values())-b["sector"]["required"])<1.e-10
            assert b["terms"]["last"]>b["sector"]["required"]>0
            assert b["optical"]["crossing"]<0 and b["terms"]["earlier"]<0
            assert abs(f["work"]["last"]["sum"]-c["work"]["last"]["sum"])<2.e-10
            for direction in ("in","out"):
                assert np.isclose(f[direction]["flux"]["rest"],355.030326558)
                assert np.isclose(f[direction]["pressure"]["rest"],236.776650055)
                for label in ("flux","pressure"):
                    v = f[direction][label]
                    keys = ("history_shift","history_turn","direction","graph","motion","metric")
                    assert np.allclose(sum(np.array(v[k]) for k in keys),v["total"])
                    for t in ("(0, 5)","(6, 1)"):
                        for part in ("last","history"):
                            key = "triple_"+label
                            assert abs(complex(*f[direction][key][t][part])-
                                       complex(*c[direction][key][t][part]))<3.e-8
        gaps.append(d["modes"][1]["fine"]["checks"]["local_projection"])
    assert gaps[0]>.1 and gaps[1]>.001 and gaps[2]<1.e-7


def test_energy_transfer_and_label_invariance_on_finite_checks():
    for _,d in reports():
        for m in d["modes"]:
            probes = m["finite"]["probes"]
            for test in probes:
                for sign in ("plus","minus"):
                    v = test[sign]
                    assert v["psi_error"]<1.e-10 and v["exit"]["duration"]<v["entry"]["duration"]
                    for key in ("entry","exit"):
                        r = v[key]
                        assert r["zero_error"]<1.e-11 and r["brightness_multiplier"]>0
                        assert abs(r["brightness_multiplier"]*r["angular_ratio"]-r["relative_multiplier"])<3.e-11
            assert max(max(v.values()) for v in probes[-1]["derivative_errors"].values())<1.e-9


def test_signed_response_windows_and_interference():
    u,w = roots_legendre(90)
    for r,d in reports():
        z = np.array([complex(*m["z"]) for m in d["modes"]])
        assert min(r["windows"][0]["gains"])<0
        for key in ("triple_flux","triple_pressure"):
            s = r["signed"][key]
            assert min(s["single_leg_difference"])<0<max(s["single_leg_difference"])
            assert min(s["entry_to_entry_difference"])>.001
        for item in r["bounds"]:
            assert item["spectral_radius"]<1
            goal = item["goal"]
            for scale in (1.,1.42,3.5):
                duration = item["minimum_width"]*scale
                def metric(dt):
                    y = np.exp(-1j*((1+u[:,None])*duration/2+dt)*z)
                    return (y.conj().T*w)@y
                assert np.linalg.eigvalsh(metric(np.pi)-(1+goal)*metric(0.))[0]>0
        for m in d["mixtures"].values():
            assert min(m["return_change"]["instantaneous"])>0
            assert min(m["spectrum"])>0


def test_charged_column_reconstructs_induction():
    for r,d in reports():
        result = json.loads(source.path(d["n"]).read_bytes())
        assert result["source_sha256_lf"]==r["source_sha256_lf"]
        for a,b in zip(d["modes"],result["results"]["modes"],strict=True):
            assert a["index"]==b["index"] and max(b["checks"].values())<1.e-5
            for key in ("history","last"):
                m = b["signals"][key]
                for tag in ("(0, 5)","(6, 1)"):
                    v = m["pressure"][tag]
                    y = a["fine"]["in"]["triple_pressure"][tag][key]
                    assert np.allclose(np.add(v["direct"],v["transverse"]),y,rtol=1.e-5,atol=1.e-12)
