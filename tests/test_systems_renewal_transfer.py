"""Exterior response checked against direct potential and wave equations."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from bhsm.systems import renewal_transfer as rt


def potential(y):
    """Compute the Liouville potential by differentiating the weight."""
    u, v = np.sin(y), np.cos(y)
    f = 1-(2*y-np.sin(2*y))/np.pi
    lam = 1-f*f
    d = 8*f*u**2/np.pi
    dd = 16*f*u*v/np.pi-32*u**4/np.pi**2
    p, dp = u*lam, v*lam+u*d
    ddp = -p+2*v*d+u*dd
    return 4/u**2+ddp/(2*p)-(dp/p)**2/4


def test_interval_enclosure():
    for y in np.linspace(.02, rt.L, 40):
        b = int(y*rt.UNIT)
        result = rt.weighted_derivative(rt.Bounds(b-1, b+2))
        exact = 2*potential(y)+y*np.imag(potential(y+1.e-23j))/1.e-23
        assert result.low/rt.UNIT-1.e-7 < exact < result.high/rt.UNIT+1.e-7
    for n in (64, 128):
        low, high, floor = rt.certificate(n)
        assert -5 < low < high < 0 and floor > 20.55


def exterior(w):
    def rhs(y, state):
        f, slope = state
        return [slope, (potential(y)-6/y**2-w*w)*f-6*slope/y]
    start = .001
    return solve_ivp(rhs, [start, rt.L], [1., -(.5+w*w)*start/7],
                     rtol=1.e-10, atol=1.e-12, method="DOP853", dense_output=True)


def test_dirichlet_mode_and_boundary_observation():
    nu = brentq(lambda w: exterior(w).y[0, -1], 4.5, 5.)
    solution = exterior(nu)
    assert nu == pytest.approx(4.74537387, abs=1.e-7)
    # Release from rest and test the pressure norm with the physical cut clamped.
    x = np.linspace(.001, rt.L, 2001)
    wave = x**3*solution.sol(x)[0]
    assert min(wave[:-1]) > 0 and abs(wave[-1]) < 1.e-10
    energy = nu**2*np.trapezoid(wave**2, x)/2
    slope = rt.L**3*solution.y[1, -1]
    T = np.pi
    mean = slope**2/4*(1+np.sin(2*nu*T)/(2*nu*T))
    assert mean > rt.required(T, energy)[0] > 0


def test_forcing_threshold():
    for t in (np.pi, 2*np.pi):
        energy = .0004
        pressure, force = rt.required(t, energy)
        beta = t*force/np.sqrt(2*energy)
        assert np.hypot(t-rt.L, rt.L)*(2*beta+beta**2) == pytest.approx(t-2*rt.L)
        assert t*rt.L*pressure == pytest.approx((t-2*rt.L)*energy)


def test_no_hiding_below_exterior_gap():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    keys = ("angular_support", "parent_return", "mixed_flow", "slice_path", "coupled")
    record = rt.audit(*[json.loads((folder/(k+".json")).read_bytes()) for k in keys])
    assert record["cut_return_time_in_parent_trips"] == .75
    assert record["squared_frequency_above"] > record["twice_rotation_parent_clock"]**2
    assert .248 < record["trips"]["1"]["common_change_over_reference"] < .249
    assert record["trips"]["2"]["unforced_mean_residual_pressure_floor"] > .00021
    assert not record["permanent_loss_established"]
