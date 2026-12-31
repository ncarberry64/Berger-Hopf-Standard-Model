import numpy as np

from scripts import bhsm_triad as driver, bhsm_triad_analysis as a
from bhsm.systems import triad, triad_trial as tt, triad_stability as st


def cases():
    report = a.read(a.OUTPUT)[0]
    for row in report["results"]:
        item, sha = a.read(driver.path(row["n"]))
        opt, digest = a.read(a.light.path(row["n"]))
        assert row["coefficients_sha256_lf"] == opt["source_sha256_lf"] == sha
        assert row["optical_sha256_lf"] == digest
        for r in (item,report):
            assert r["checkpoint"]==driver.BASE and r["turns"]==1432 and r["additional_trips"]==0
            assert not any(r[k] for k in ("full_nonlinear_solution","formal_promotion",
                           "physical_prediction","encapsulation_proved","formation_selected",
                           "physical_seed_identified","stability_proved","FULL_BHSM_COMPLETE"))
        assert item["inputs_sha256_lf"]==driver.INPUTS
        d = item["results"]
        yield d, np.array(d["z"])@[1.,1j], row["modes"], opt["checks"]


def test_beats_and_pure_mode_recovery():
    old = driver.inputs()
    assert len(old)==19
    defects = []
    for d,z,_,_ in cases():
        assert min(z.imag)>0 and d["linear"]<1.e-8
        assert np.array_equal(np.rint(z.real),st.CARRIERS)
        assert len(d["quadratic"])==12 and len(d["cubic"])==18
        for key in ("quadratic","cubic"):
            for r in d[key]:
                p = tuple(r.get("pair",r.get("triple")))
                w = triad.frequency(z,p)
                assert abs(complex(*r["frequency"])-w)<3.e-10
                assert abs(triad.frequency(z,triad.reverse(p))+w.conjugate())<1.e-12
                if key=="quadratic":
                    assert (abs(w.real)<1.e-10)==(p==triad.reverse(p))
        bad = max(d["cubic"],key=lambda v:v["checks"]["dipole"])
        assert bad["triple"]==[-2,2,2]
        defects.append(bad["checks"]["dipole"])
        pure = [complex(*r["legacy_charged"]) for r in d["cubic"] if r["legacy_charged"]]
        assert len(pure)==3
        if d["n"] in (16,20):
            rows = old["moving_association"]["results"]["resolutions"]
            for x,v in zip(pure,next(x for x in rows if x["n"]==d["n"])["modes"]):
                assert abs(x+1j*complex(*v["cubic"]["rates"][0]))<1.e-7
        if d["n"]==16:
            other = old["moving_support"]["results"]["axes"]["scan"][-1]["rates"][0]
            assert abs(pure[2]+1j*complex(*other))<1.e-8
    assert defects[0]>defects[1]>defects[2]>5.e-8


def test_exact_complex_power_and_carrier_average():
    rng = np.random.default_rng(319)
    for d,z,modes,_ in cases():
        for name in modes:
            v = tt.tensor(d["cubic"],name)
            h,g = tt.form(z,v)
            c,r = triad.extract(d["cubic"],name)
            x = rng.normal(size=3)+1j*rng.normal(size=3)
            y = np.array([x[i]*x[j] for i,j in tt.PAIRS])
            def force(b):
                return v@(b[tt.I]*b[tt.J]*b[tt.K].conj())
            assert np.isclose(np.vdot(y,h@y),np.vdot(x,force(x)).real,rtol=2.e-11)
            assert np.isclose(np.vdot(y,g@y),sum(abs(x)**2)*sum(z.imag*abs(x)**2))
            u = np.exp(-2j*np.pi*np.outer(np.arange(32)/32,st.CARRIERS))
            avg = np.mean([force(x*t)/t for t in u],axis=0)
            assert np.allclose(avg,st.rhs(x,np.zeros(3),c,r),rtol=1.e-9,atol=1.e-8)
            assert modes[name]["local"]["outward_radius"]>0


def test_even_intensity_and_growth_floor():
    rng = np.random.default_rng(722)
    for d,z,modes,o in cases():
        light = o["cone"]
        u = np.exp(1j*light["angle"])
        gamma = light["mean"]+light["other_quadratic"]+2*(complex(*light["second"])*u**2).real
        beta = light["other_linear"]+2*(complex(*light["first"])*u).real
        assert np.isclose(gamma,light["gamma"]) and np.isclose(beta,light["beta"])
        assert o["upper_min"]<0 and o["weight_with_negative_upper"]>0
        b = modes["charged"]["cone"]
        assert b["growth_floor"]>0 and b["even"]["growth_floor"]>0
        lim = b["even"]["light_limit"]
        assert abs(1.+gamma*lim**2)<1.e-9
        assert b["light_limit"]<lim<b["even"]["minimal_turn_amplitude"]
        v = tt.tensor(d["cubic"],"charged")
        i,j,k = tt.I,tt.J,tt.K
        m,w = st.CARRIERS,-1j*z
        h = (m[i]+m[j]-m[k]!=m[0])*v[0]/(w[i]+w[j]+w[k].conj()-w[0])
        for _ in range(32):
            x = lim*np.array(light["ratio"])*np.exp(2j*np.pi*rng.random(3))
            y = x[i]*x[j]*x[k].conj()
            dx = w*x+v@y
            dy = dx[i]*x[j]*x[k].conj()+x[i]*dx[j]*x[k].conj()+x[i]*x[j]*dx[k].conj()
            assert ((dx[0]-h@dy)/(x[0]-h@y)).real>=b["even"]["growth_floor"]


def test_running_turn_and_alternative_coordinates():
    for d,z,modes,o in cases():
        charged = modes["charged"]
        s = charged["refined"]
        assert s["gap"]<2.e-11 and s["difference"]<2.e-6
        assert max(s["abs_multipliers"])<.1 and s["coordinate_min"][2]>1.
        for turn in [s]+charged.get("unaveraged",[]):
            first = turn["sampled_min"][0]
            assert first>charged["cone"]["even"]["light_limit"]
            assert np.all(np.array(turn["sampled_max"][1:])<first*np.array(o["cone"]["ratio"][1:]))
        assert all(r["maximum_exponent"]>0 for r in charged["locked"])
        for name in ("shear","pole"):
            assert not modes[name]["averaged"][-1]["positive"]
            assert any(x["maximum_exponent"]<0 for x in modes[name]["locked"])
        if d["n"]==24:
            lo,hi = charged["unaveraged"]
            assert lo["status"]==hi["status"]==0
            assert min(lo["winding"])>3. and np.max(abs(np.subtract(lo["winding"],hi["winding"])))<1.e-6


def test_change_of_observable_at_formal_balances():
    d,z,modes,_ = list(cases())[-1]
    w = -1j*z
    den = w[tt.I]+w[tt.J]+w[tt.K].conj()-w[:,None]
    for name in ("pole","shear","charged"):
        if name=="charged":
            x = np.array(modes[name]["refined"]["initial"],complex)
        else:
            fixed = next(r for r in modes[name]["locked"] if r["maximum_exponent"]<0)
            x = np.array(fixed["amplitudes"])*np.exp(-1j*np.array([fixed["phase"],0.,0.]))
        target = "shear" if name=="charged" else "charged"
        delta = tt.tensor(d["cubic"],target)-tt.tensor(d["cubic"],name)
        change = (delta/den)@(x[tt.I]*x[tt.J]*x[tt.K].conj())
        expected = {"charged":[5.925,4.373,1.016], "pole":[.679,14.161,.404],
                    "shear":[.689,126.381,.326]}
        assert np.allclose(abs(change/x),expected[name],rtol=0.,atol=.001)
