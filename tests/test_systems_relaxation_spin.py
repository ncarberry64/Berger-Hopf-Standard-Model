"""Angular ADM cost, pointwise spin vertex and compensating-state split."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import axial_response as ar, differential_charge as dc, mixed_induction as mi
from bhsm.systems import relaxation_spin as rs, renewal_profile as pr, return_contact as rc


@pytest.fixture(scope="module")
def data():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"

    def saved(name):
        return json.loads((folder/(name+".json")).read_bytes())

    old, r, *_ = ar.inputs(*(saved(n) for n in ("parent_return", "mixed_flow", "slice_path", "coupled")))
    sol = pr.form(old, r, 40, 288, 28)
    return sol, rs.audit(saved("localization"), sol)


def directions(t):
    z, weight = roots_legendre(6)
    angle = 2*np.pi*np.arange(12)/12
    x = np.sqrt(1-z*z)[:, None]*np.exp(1j*angle)
    n = np.stack([x.real, x.imag, np.broadcast_to(z[:, None], x.shape)], axis=-1)
    n = n.reshape(-1, 3)*np.sqrt(1-t*t)
    axis = [0., 0., 1.]
    k = (1-t*t)*np.array(axis)-n[:, 2, None]*n-t*np.cross(n, axis)
    return n, k, np.repeat(weight/24, 12)


@pytest.mark.parametrize("t", [-.73, 0., .843])
def test_direction_average(t, data):
    sol, _ = data
    pat = sol.contact
    n, k, w = directions(t)
    assert np.max(abs(np.sum(n*k, axis=1))) < 1.e-14
    h = pat.samples()[0][:, None, :]
    prod = np.sum((h*k)**2, axis=-1)*np.sum((n/h)**2, axis=-1)
    direct = (pat.caps.weight*np.cos(pat.caps.x)**2)@(prod@w)
    assert abs(direct-rs.kinetic(sol, t)) < 1.e-13
    pos = rc.unpack(pat.pose)
    square = 0.
    for U in (pos[1], pos[3]):
        u = pat.caps.basis.T@U
        form = np.cross([0., 0., 1.], u)[:, None, :]+(u@k.T)[..., None]*n
        square += pat.caps.weight@(np.sum((form/h)**2, axis=-1)@w)
    _, _, c, val = rs.electric(sol, t)
    assert abs(c*(1-2*t*(1-t*t)/3)+val-square) < 1.e-13


def test_vertex_and_cumulative_integral(data):
    sol, _ = data
    theta, w = rs.quadrature(80)
    t = np.cos(theta)
    spin, _, _ = dc.coefficients(sol)
    signed = spin[:, 2]*[1., -1.]
    raw = rs.packets(t)**4
    weights = (signed/(raw@w), signed.sum())
    density = weights[0]@raw-weights[1]
    moment = rs.source(t, weights)
    tail = rs.flux(theta, weights, 64)
    for n in range(1, 10):
        direct = (w*density)@(t**n*(1-n*(1-t*t)/3))
        integral = w@(moment*t**n)
        primitive = (w*np.pi/(2*np.sin(theta)))@(n*t**(n-1)*tail)
        assert max(abs(direct-integral), abs(direct-primitive)) < 1.e-12


def test_angular_acceleration(data):
    sol, result = data
    pat = sol.contact
    theta, w = rs.quadrature(32)
    t = np.cos(theta)
    spin, _, _ = dc.coefficients(sol)
    signed = spin[:, 2]*[1., -1.]
    raw = rs.packets(t)**4
    weights = (signed/(raw@w), signed.sum())
    h = pat.samples()[0]
    wt = sol.dx*sol.material.P
    v = (wt/np.cos(pat.caps.x)/pat.ratio)@(1/h)
    _, vec = np.linalg.eigh(rc.unpack(pat.pose)[0])
    pair = vec[:, [-1, 0]]
    inertia = 2*np.pi**2*pat.r*pat.ratio**2
    slope = np.pi*rs.flux(theta, weights, 32)/(inertia*rs.kinetic(sol, t)*np.sin(theta))
    response = np.zeros(2)
    for j, x in enumerate(t):
        n, k, d = directions(x)
        C = np.einsum("w,wdi->di", wt, np.cross(-n/h[:, None, :], k*h[:, None, :]))
        A = np.einsum("di,ikl->dkl", C, mi.S)/4
        T = -np.einsum("di,ikl->dkl", n*v, mi.Q)
        force = 1j*np.einsum("d,dkl->kl", d, A@T-T@A)
        response += w[j]*slope[j]*raw[:, j]/(raw@w)*np.diag(pair.conj().T@force@pair).real
    saved = result["profiles"]["apart"]["centroid_acceleration_shift"]
    assert np.max(abs(response-saved)) < 1.e-8
    assert response[0] < 0 < response[1]


def test_shift_energy_quadratic_in_charge_split(data):
    sol, result = data
    samples = [p["shift_energy"] for p in result["profiles"].values()]
    q = np.polyfit([0., .5, 1.], samples, 2)
    for t in (.25, .7):
        got = rs.profile(sol, t, 32)
        assert abs(np.polyval(q, t)-got["shift_energy"]) < 1.e-9
        assert got["velocity_relaxed_floors"][-1] < got["shift_energy"]


def test_whole_family_descent_and_signs(data):
    sol, result = data
    start, mid, end = result["profiles"].values()
    assert start["velocity_relaxed_floors"][-1]-end["gauss_constrained_upper"] > .245
    assert result["endpoint_derivative_upper"] < -.036
    assert abs(start["enclosed_generator"][1]+.49927511) < 1.e-8
    assert abs(end["enclosed_generator"][1]) < 1.e-8
    assert end["velocity_relaxed_floors"][-1] > .0946
    assert rs.gauss_bound(sol, 8)[0] >= result["electric_upper"]
    assert not result["transport_derived"] and not result["physical_prediction"]
