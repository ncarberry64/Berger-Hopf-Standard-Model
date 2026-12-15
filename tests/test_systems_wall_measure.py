"""Independent collar measure, pole and retarded energy checks."""
import json

import mpmath as mp
import pytest
import sympy as sp

from bhsm.systems import wall_measure as wall


def test_zero_mode_in_original_angle_and_unit_charge_on_both_sides():
    with mp.workdps(50):
        norm = mp.quad(lambda chi: mp.sin(chi)**2, [0, mp.pi/4])

        def mode(chi):
            return mp.sin(chi)/mp.sqrt(norm*mp.sin(2*chi)**3)

        for chi in (mp.pi/10, mp.pi/6, mp.pi/4):
            connection = 3*mp.cot(2*chi)-mp.cot(chi)
            assert abs(mp.diff(mode, chi)+connection*mode(chi)) < mp.mpf("1e-37")
            charge = mp.sin(2*chi)**3*mode(chi)**2
            assert mp.almosteq(2*wall.p(mp.pi/2-2*chi), charge)
        assert wall.p(mp.pi/2) == wall.spatial(mp.pi/2) == 0
        assert mp.almosteq(mp.quad(wall.p, [0, mp.pi/2]), 1)
        for fun in (wall.p, wall.spatial):
            # Each half carries one half of the folded density.
            jump = mp.diff(lambda x: fun(abs(x))/2, 0, direction=1)*2
            assert mp.almosteq(jump, -2/(mp.pi-2))


def test_norm_of_omitted_normal_component_and_regular_probe():
    with mp.workdps(38):
        def average(fun):
            return mp.quad(lambda r: 4*mp.sin(r/2)**2*fun(r)/(mp.pi-2), [0, mp.pi/2])

        first = average(mp.csc)
        residual = average(lambda r: (mp.csc(r)-first)**2)
        assert mp.almosteq(first, 2*mp.log(2)/(mp.pi-2))
        assert mp.almosteq(first**2+residual, 2/(mp.pi-2))
        assert residual > 0
        # A smooth angular potential proportional to sin² rho has wall value one.
        probe = mp.quad(lambda t: wall.spatial(t*mp.pi/2)*mp.cos(t*mp.pi/2)**2*mp.pi/2, [0, 1])
        assert mp.almosteq(probe, average(mp.sin))
        assert mp.almosteq(probe, 1/(mp.pi-2)) and probe < 1


def test_endpoint_energy_and_acceleration_are_distinct():
    assert not wall.endpoint("3/2")["in_form_dual"]
    assert wall.endpoint(2)["in_form_dual"]
    assert wall.endpoint(2)["potential_dual_integrand_power"] == "0"
    assert wall.endpoint(2)["acceleration_norm_integrand_power"] == "-2"
    assert not wall.endpoint("5/2")["acceleration_in_kinetic_space"]
    assert wall.endpoint(3)["acceleration_in_kinetic_space"]
    with mp.workdps(55):
        rho = mp.mpf("1e-10")

        def kinetic(r):
            sigma = -mp.mpf("0.5")+(r-mp.sin(2*r)/2)/mp.pi
            return (1-4*sigma**2)*mp.sin(r)

        c, d = 8/(3*mp.pi), 1/(mp.pi-2)
        b = wall.spatial(mp.pi/2-rho)
        assert abs(b/rho-d) < mp.mpf("1e-18")
        assert abs(kinetic(rho)/rho**4-c) < mp.mpf("1e-18")
        # Insert the singular particular solution into the full radial expression.
        flux = lambda r: -kinetic(r)*d/(6*c*r*r)
        potential = 4*kinetic(rho)/mp.sin(rho)**2
        applied = -mp.diff(flux, rho)+potential*d/(6*c*rho)
        assert abs(applied/b-1) < mp.mpf("1e-18")


def test_direct_pole_wave_ode_and_front():
    y = sp.Symbol("y", positive=True)
    for log in (sp.atanh(y), sp.atanh(1/y)):
        f = (y-(1-y**2)*log)/(4*y**2)
        assert sp.simplify((y**2-1)*f.diff(y, 2)+6*f/y**2-1/y) == 0
        assert sp.simplify(f.diff(y)-(log-y)/(2*y**3)) == 0
    with mp.workdps(40):
        f = wall.cone_profile
        for r in map(mp.mpf, ("0.2", "0.8", "1.1", "4")):
            assert abs((r*r-1)*mp.diff(f, r, 2)+6*f(r)/r**2-1/r) < mp.mpf("1e-35")
        assert f(0) == 0 and f(1) == mp.mpf("0.25")
        t = mp.mpf("1e-24")
        assert abs(f(t)/t-1/mp.mpf(6)) < mp.mpf("1e-37")
        assert abs(f(1/t)/t-mp.mpf("0.5")) < mp.mpf("1e-37")
        assert max(abs(f(1+s*t)-f(1)) for s in (-1, 1)) < mp.mpf("1e-20")


def test_direct_kinetic_and_potential_integrals_match_spectral_slope():
    # Integrate the similarity solution at t=1, folding (1,infinity) by inversion.
    # Evaluate (atanh y-y)/(2y³) with its regular series near zero.
    with mp.workdps(32):
        def integrand(y, kind):
            df = mp.hyp2f1(1, mp.mpf("1.5"), mp.mpf("2.5"), y*y)/6
            df_outer = (y*mp.atanh(y)-1)*y*y/2

            def density(r, slope):
                f = wall.cone_profile(r)
                if kind == "kinetic":
                    return (f-r*slope)**2/2
                return (slope**2+6*(f/r)**2)/2

            return density(y, df)+density(1/y, df_outer)/y**2

        for kind in ("kinetic", "potential"):
            integral = mp.quad(lambda y: integrand(y, kind), [0, 1])
            assert abs(integral-mp.pi**2/32) < mp.mpf("1e-26")
        c, d = 8/(3*mp.pi), 1/(mp.pi-2)
        expected = (d**2/c)*(mp.pi**2/16)
        assert mp.almosteq(wall.energy_slope(-3, 5), expected*9/5)


def test_domain_and_deterministic_record():
    with pytest.raises(ValueError):
        wall.p(-1)
    with pytest.raises(ValueError):
        wall.spatial(2)
    with pytest.raises(ValueError):
        wall.energy_slope(1, 0)
    with pytest.raises(ValueError):
        wall.endpoint(-1)
    with pytest.raises(ValueError):
        wall.cone_profile(-1)
    row = wall.audit()
    assert not row["physical_prediction"] and not row["selected_intrinsic_to_parent_map"]
    with mp.workdps(20):
        assert json.dumps(row, sort_keys=True) == json.dumps(wall.audit(), sort_keys=True)
