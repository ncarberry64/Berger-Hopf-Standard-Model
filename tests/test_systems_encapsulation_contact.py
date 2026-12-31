"""Independent pressure and source checks for a first-angular perturbation."""
from pathlib import Path
import json

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import encapsulation_contact as ec
from bhsm.systems.forward_tube import flight
from bhsm.systems.selection_rays import intensity


def saved(name):
    p = Path(__file__).resolve().parents[1]/"artifacts"/"systems"/(name+".json")
    return json.loads(p.read_bytes())


@pytest.fixture(scope="module")
def system():
    return ec.build(saved("electron"), saved("circulation"))


def test_uniform_passing_and_return():
    s = .37+.2j
    r = ec.Contact(None, 1., 1, 32)
    free = sum(v[0, 0]/(1j*s-k) for k, v in r.passing.items())
    assert abs(free+3/(1+s*s)+27/(9+s*s)) < 1.e-12
    for row in saved("forward_pressure")["results"]["tube"]["isotropic_growth"]:
        z = row["exponent"]
        # The fitted contact includes gamma*I=3/2.
        value = z*z-2+row["intensity_per_tension"]*r.evaluate(z)[0, 0]/1.5
        assert abs(value) < 1.e-6


def test_direct_forward_flights_and_backward_illumination(system):
    # Integrate along the whole prior great circle and each actual outgoing leg.
    # This checks all four terms including the sky correction to the geometric source.
    a, state = system
    gamma, g, order = a.lam/3, state[3], 11
    r = ec.Contact(g, gamma, 2, order)
    mu, u, v, w = ec.directions(order)
    c, z = np.sqrt(.5), .36-.11j
    x, y = c*u, c*v
    f, dx, dy = intensity(g, 1.5/gamma, x, y)
    drive = gamma*(4*f+x*dx+y*dy)
    source = z*drive+1j*gamma*dx
    t, wt = roots_legendre(60)

    def integrate(side, length, reverse):
        result = 0.
        for step, weight in zip(t, wt, strict=True):
            age = (step+1)*length/2
            travel = -age if reverse else age
            p = ec.profiles(c*np.cos(travel)+(-side*c*mu+1j*u)*np.sin(travel), 2)
            result += (.5*weight*length*np.exp(-z*age))[..., None]*(p if reverse else p.conj())
        return result

    incoming = {e: integrate(e, 2*np.pi, True)/(1-np.exp(-2*np.pi*z)) for e in (-1, 1)}
    direct = np.zeros((3, 3), dtype=complex)
    for e, (duration, phase, _) in zip((-1, 1), flight(.5, mu, u, v)[1:], strict=True):
        ratio = np.exp(-z*duration)/phase
        jump = np.concatenate([(2*e*mu)[..., None], incoming[-e]-incoming[e]], axis=2)
        out = (source/(1-ratio))[..., None]*jump
        direct[0] += np.einsum("ij,ijk->k", w*e*mu**2*(1+ratio), out)
        moment = integrate(e, duration, False)
        direct[1:] += np.einsum("ij,ijk,ijl->kl", w*mu, moment, out)
    direct[1:, 1:] += sum(b/(1j*z-k) for k, b in r.passing.items())
    np.testing.assert_allclose(direct, r.evaluate(z), atol=2.e-12, rtol=0.)


def test_metric_and_charge_reciprocity(system):
    a, state = system
    p = ec.Parent(a, state, number=3)
    z = .2-.14j
    m, n = p.mode, len(p.mode.D)
    k = len(m.omega)
    metric = np.diag(np.r_[m.sign, np.zeros(2*k)])
    metric[n:n+k, n+k:] = metric[n+k:, n:n+k] = np.eye(k)/a.lam
    np.testing.assert_allclose(metric@p.source, p.V, atol=1.e-12)
    np.testing.assert_allclose(metric@p.A, p.A.T@metric, atol=1.e-10)
    x = p.charged(z)
    np.testing.assert_allclose((1j*z*metric-metric@p.A)@x, p.V, atol=1.e-11)
    np.testing.assert_allclose(p.grad[:2], [-5/np.sqrt(2), 5*np.sqrt(3)/2], atol=1.e-12)


def test_reversed_angular_flow_conjugates_the_response(system):
    from copy import copy
    a, state = system
    sign = copy(state[3])
    sign.odd = -sign.odd
    p, m = [ec.Contact(f, a.lam/3, 2, 23) for f in (state[3], sign)]
    z = .15+.03j
    np.testing.assert_allclose(m.evaluate(z.conjugate()), p.evaluate(z).conj(), atol=1.e-11)


def test_saved_relative_motion():
    report = saved("encapsulation")
    assert report["additional_trips"] == 0 and report["turns"] == 1432
    assert not report["physical_prediction"] and not report["encapsulation_proved"]
    contact = report["results"]["contact"]
    assert len(contact["cases"]) == 6
    for row in contact["cases"]:
        assert row["residual"] < 1.e-10
        assert row["exponent"][0] > .02 and row["exponent"][1] < 0.
        assert row["charge_norm"] > 0 and row["transverse_potential_norm"] > 0
        assert row["refinement"]["exponent"] < 1.e-8
        assert abs(sum(complex(*row[k]) for k in ["bare", "pressure", "geometric_reaction"])) < 1.e-10
        assert .996 < row["relative_amplitude"] < 1.001
        zero = complex(*row["charge_at_center"])/contact["signed_charge_y_derivative"]
        assert row["relative_amplitude"] == pytest.approx(abs(1-zero))
