"""Checks on the signed pair's relative Hopf map and Maxwell displacement."""
import json

import numpy as np
import pytest

from bhsm.systems import deformation, deformation_spin as ds, electron_knot as k


def test_mass_bilinear_and_invariances():
    rng = np.random.default_rng(48)
    u, v, change = rng.normal(size=(3, 11, 2, 2))+1j*rng.normal(size=(3, 11, 2, 2))
    z = k.texture(u, v)
    s = np.linalg.qr(change)[0]
    phase = np.exp(1j*rng.normal(size=(11, 1, 1)))
    assert np.allclose(k.texture(phase*(s@u), phase*(s@v)), z)
    assert np.allclose(k.texture(u, 1j*v), z[:, [1, 0, 2]]*[-1., 1., 1.])
    # At equal densities an identity pairing can vanish while the mass pairing survives.
    a, b = np.zeros((2, 2, 2))
    a[0, 0], b[0, 1] = 1., 1.
    assert np.allclose(k.texture(a, b), [2., 0., 0.])
    b = b[::-1]
    assert np.allclose(k.texture(a, b), 0.)


@pytest.fixture(scope="module")
def snapshot():
    from scripts.bhsm_deformation import ROOT, OUTPUT, inputs
    row = json.loads((ROOT/OUTPUT).read_bytes())["results"]["scan"][-1]
    run, sol, third = deformation.resume(inputs(), row)
    return k._layers(run, sol), k.measure(run, sol, third)


def test_signed_pair_back_to_action(snapshot):
    layers, out = snapshot
    u, v = layers[0][k.df.O].ket
    m = ds.bilinear(u, v)["mass"]
    z = k.texture(u.rows, v.rows)
    assert np.allclose(2*m, z[:, 0]+1j*z[:, 1])
    assert out["spinor_distance_upper"] < .13
    assert out["texture_norm_lower"] > .19
    assert out["exterior_charge_abs_lower"] > .04
    assert out["radial_charge_slope_lower"] > 1.4
    assert out["twice_mass_element_lower"] > .17
    assert out["minus_D_dot_charge_gradient_lower"] > .0014
    assert not out["includes_cubic"] and not out["physical_seed_identified"]


def _samples(layers, a, angles):
    u = np.zeros((len(angles), 2, *layers[0][k.df.O].ket[0].rows.shape), complex)
    dr = np.zeros_like(u)
    angular = np.zeros((2, *u.shape), complex)
    disp = np.zeros((len(angles), u.shape[2], 3), complex)
    for j, layer in enumerate(layers):
        for key, w in layer.items():
            phase = a**j*np.exp(1j*(angles@key))
            disp += phase[:, None, None]*w.D
            for owner, col in enumerate(w.ket):
                factor = a**j*np.exp(1j*(angles@col.key))
                # The common spin-row phase drops out of each bilinear.
                contribution = factor[:, None, None, None]*col.rows
                u[:, owner] += contribution
                dr[:, owner] += factor[:, None, None, None]*col.radial
                for i in (0, 1):
                    angular[i, :, owner] += 1j*col.key[i]*contribution
    def charge_derivative(dc):
        f = 2*((u.conj()*dc).sum(axis=(-1, -2))).real
        return f[:, 0]-f[:, 1]
    y = layers[0][k.df.O].y
    deriv = np.stack((charge_derivative(dr), charge_derivative(angular[0])/np.sqrt(y),
                      charge_derivative(angular[1])/np.sqrt(1-y)), axis=-1)
    return k.texture(u[:, 0], u[:, 1]), deriv, disp.real


def test_direct_windings_and_flux(snapshot):
    layers, out = snapshot
    y = layers[0][k.df.O].y
    belt = abs(y-.5) < .06
    angles = np.arange(33)*np.pi/16
    for direction in (0, 1):
        points = np.full((33, 2), .78)
        points[:, direction] = angles
        z, grad, disp = _samples(layers, out["amplitude_max"], points)
        assert np.min(np.linalg.norm(z, axis=-1)) > out["texture_norm_lower"]
        assert np.min(z[:, ~belt, 2]*np.sign(y[~belt]-.5)) > out["exterior_charge_abs_lower"]
        assert np.min(grad[:, belt, 0]) > out["radial_charge_slope_lower"]
        assert np.max((grad*disp).sum(-1)[:, belt]) < -out["minus_D_dot_charge_gradient_lower"]
        f = z[:, belt, 0]+1j*z[:, belt, 1]
        winding = np.sum(np.angle(f[1:]/f[:-1]), axis=0)/(2*np.pi)
        assert np.allclose(winding, out["mass_phase_winding"][direction])
    assert out["hopf_abs"] == abs(np.prod(out["mass_phase_winding"])) == 25


def test_bound_refuses_extrapolation(snapshot):
    _, out = snapshot
    s = np.asarray(out["spinor_bounds_by_order"])
    d = np.asarray(out["electric_bounds_by_order"])
    assert k._margin(s, d, .1, .06)["texture_norm_lower"] < 0
