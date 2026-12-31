"""The separate tangential equation on the six saved scale disturbances."""
import json
from pathlib import Path

import numpy as np
from numpy.polynomial import Chebyshev, Legendre
import pytest

from bhsm.systems import equilibrium_scale, formation_jump as fj


@pytest.fixture(scope="module")
def saved():
    return json.loads((Path(__file__).resolve().parents[1]/"artifacts/systems/joint_equilibrium.json").read_bytes())


def test_modes_miss_the_required_jump(saved):
    out = fj.audit(saved)
    json.dumps(out, allow_nan=False)
    assert out["all_saved_modes_excluded"] and not out["stability_proved"]
    assert len(out["cases"]) == 6
    for case in out["cases"]:
        assert case["quadrature_change"] < 1.e-10
        assert case["profile_change"] < 1.3e-4
        for row in (case["base"], case["refined"]):
            assert row["target"] < 0 < row["supplied"]
            assert -.0031 < row["signed_fraction"] < -.0026
            assert row["maximum_response"] < .048*abs(row["target"])
            assert row["minimum_lapse_variation"] > row["lapse_bound"]


def test_contact_slope_and_anisotropy_derivative(saved):
    """Differentiate the geometric stress directly with fixed tension."""
    r = saved["results"]
    for case in r["scale"]["cases"]:
        b, = [x for x in r["stationary"]["cases"] if x["load"] == case["load"]]
        s = Chebyshev(b["coefficients"]["half_scale"], domain=[.5, 1.])
        mode = case["refined"]
        u, h = (fj.profile(mode[t]) for t in ("scale_coefficients", "lapse_coefficients"))
        assert abs(h.deriv()(.5)) < 1.e-14

        def jump(eps):
            # At x=pi/4 the derivative in x equals minus the derivative in y.
            a = s(.5)+eps*s(.5)**2*u(.5)
            dx = -s.deriv()(.5)*(1+2*eps*s(.5)*u(.5))
            f = 1+eps*h(.5)
            return 2*(-4*a*dx-2*a*a*eps*h.deriv()(.5)/f)

        assert abs(jump(0)+2*b["w"]) < 1.e-11
        step = 1.e-5
        assert abs((jump(step)-jump(-step))/(2*step)+6*b["w"]*mode["contact_per_parent"]) < 1.e-9


def full_sky_response(b, case, order):
    """Independently sum both populations with odd and shear terms and Fourier flight integrals."""
    mu, u, v, w = fj.sky(order)
    row = case["refined"]
    z = row["growth"]
    lapse = np.asarray(row["lapse_coefficients"])[1:]
    _, inner, outer = fj.flight(.5, mu, u, v)
    pop = b["populations"][case["power"]-1]
    coeff = b["coefficients"]
    a, c, d, f, g = [Chebyshev(x, domain=[0., .5]) for x in
                     (pop["low_even"], coeff["second_even"], pop["low_odd"], coeff["second_odd"], coeff["shear"])]
    result = 0.
    for sign, (duration, _, _) in ((-1, inner), (1, outer)):
        # Lapse histories on directions leaving into the two halves.
        wave = equilibrium_scale.fourier(.5, u, -sign*mu, len(lapse))@lapse
        k = 2*np.fft.fftfreq(len(wave), 1/len(wave))
        total = np.zeros_like(duration, dtype=complex)
        for amp, frequency in zip(wave, k, strict=True):
            rate = z-1j*frequency
            total += amp*(-np.expm1(-rate*duration))/rate
        assert np.max(abs(total.imag)) < 1.e-13
        avg = z*total.real/(-np.expm1(-z*duration))-np.sum(wave, axis=0).real
        x, y = (u, v) if sign == -1 else (-v, -u)
        x, y = x/np.sqrt(2), y/np.sqrt(2)

        def intensity(t):
            i, j = t*x, t*y
            return a(i*i)+c(j*j)+i*d(i*i)+j*f(j*j)+i*j*g(j*j)

        drive = 4*intensity(1)+intensity(1+1.e-25j).imag/1.e-25
        result += sign*2*np.sum(w*(u*u-v*v)*drive*avg)
    return result


def test_both_sides_and_direct_reflections(saved):
    r = saved["results"]
    case = r["scale"]["cases"][0]
    b, = [x for x in r["stationary"]["cases"] if x["load"] == case["load"]]
    row = fj.measure(b, case, "refined", 56, 32)
    assert abs(row["supplied"]-full_sky_response(b, case, 56)) < 1.e-11


def test_clock_offset_has_no_effect():
    mu, u, v, _ = fj.sky(12)
    duration = fj.flight(.5, mu, u, v)[1][0]
    assert np.max(abs(fj.memory(Legendre([1.]), 1.37, mu, u, duration, 16))) == 0.
