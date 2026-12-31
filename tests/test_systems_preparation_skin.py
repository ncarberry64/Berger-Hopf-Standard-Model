"""Direct checks on the optical excess-layer projection."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import eval_jacobi

from bhsm.systems import preparation_skin as skin
from bhsm.systems import recirc_loop, transfer_rays


@pytest.fixture(scope="module")
def model():
    root = Path(__file__).resolve().parents[1]
    electron = json.loads((root/"artifacts/systems/electron.json").read_bytes())
    flux, gamma = transfer_rays.stationary(electron)
    m = recirc_loop.model(flux, gamma, 6)
    return m, skin.Skin(m, flux), flux, electron


def test_surface_energy_projection(model):
    m, sheet, _, _ = model
    x, w = np.polynomial.legendre.leggauss(29)
    y = ((x+1)/2)**2
    e, k = skin.basis(y, len(m.a))
    j = np.arange(1, len(m.a)+1)
    de = np.zeros_like(e)
    de[:, 1:] = (np.sqrt((4*j+3)/3)*(j+1.5)
                 *eval_jacobi(j-1, 1, 1.5, 2*y[:, None]-1))
    weight = 1.5*w*y
    assert np.max(abs((e.T*weight)@e-np.eye(len(j)+1))) < 1.e-12
    stiff = (de.T*(weight*4*y*(1-y)))@de
    assert np.max(abs(stiff-np.diag(sheet.k2))) < 1.e-10
    assert np.max(abs(e@sheet.c-k)) < 1.e-11
    assert np.max(abs(sheet.u@sheet.c-m.k)) < 1.e-11


def test_floor_by_direct_conditional_integration(model):
    m, sheet, flux, _ = model
    age = .483
    b = np.array([.13, -.04, -.29, .12, .38, -.01])
    ray = m.rotation(age)@m.k@b
    ray[1] = .7
    x, weight = np.polynomial.legendre.leggauss(40)
    n = 32
    y = ((x[:, None, None]+1)/2)**2
    s = np.sqrt((1+x[None, :, None])/2)
    az = np.arange(n)*2*np.pi/n
    u = np.sqrt(y)*s
    z = (2*((np.sqrt(y)*np.cos(age)+np.sqrt((1-y)*(1-s*s))*np.sin(az)*np.sin(age))**2
            +(s*np.sin(age))**2)-1)
    observed = -.7*u*flux.odd(u*u)/m.scale+u*(skin.basis((1+z)/2, len(b))[1]@b)
    sw = weight[None, :, None]/(2*n)
    chosen = np.sum(sw*observed*u, axis=(1, 2), keepdims=True)*2/y
    expected = np.sum(weight[:, None, None]/2*sw*(observed-u*chosen)**2)
    assert sheet.floor(ray) == pytest.approx(expected, abs=1.e-12)
    assert sheet.floor(ray+sheet.u@np.arange(len(b)+1)) == pytest.approx(expected, abs=1.e-11)


def test_material_response_is_reciprocal(model):
    m, sheet, _, _ = model
    rng = np.random.default_rng(15)
    x, v = rng.normal(size=(2, len(sheet.k2)))
    incoming = rng.normal(size=len(m.q))
    w = rng.normal(size=len(m.a))
    mass, eps, T = .08, .25, recirc_loop.T
    gap = incoming-sheet.u@v
    departure = incoming-2*eps*gap
    rate = v+sheet.c@w
    accel = -sheet.k2*x+(2*eps/(T*mass))*(sheet.u.T@m.q@gap)
    # Chain rule on kinetic, elastic and constrained field energies at the layer.
    absorbed = mass*(rate@accel+(sheet.k2*x)@rate)
    incident, out = incoming+m.k@w, departure+m.k@w
    change = (out@m.q@out-incident@m.q@incident)/(2*T)
    assert absorbed+change == pytest.approx(-2*eps*(1-eps)/T*(gap@m.q@gap), abs=1.e-12)
    assert gap@m.q@gap >= sheet.floor(incoming)-1.e-11


@pytest.mark.parametrize("mass", [1.e-5, 1/24, 1/6, .75])
def test_equilibrium_is_constrained_minimum(model, mass):
    m, sheet, _, _ = model
    B = -m.k.T@m.bulk[:, 1]
    inventory = -5/m.scale
    w, v, speed = sheet.steady(B, mass, inventory)
    ray = speed*sheet.u[:, 0]-m.k@w
    assert max(abs(ray-sheet.u@v)) < 1.e-11
    assert abs(m.bulk[0]@ray+mass*v[0]-inventory) < 1.e-12
    assert max(abs(m.a*(m.k.T@m.bulk@ray+B+mass*sheet.c.T@v)-w)) < 1.e-12

    def cost(y, velocity):
        load = m.k.T@m.bulk@y+B+mass*sheet.c.T@velocity
        return .5*(y@m.bulk@y+mass*velocity@velocity+load@(m.a*load))
    rng = np.random.default_rng(8)
    a, b = rng.normal(size=len(ray)), rng.normal(size=len(v))
    b[0] = -(m.bulk[0]@a)/mass
    lower = cost(ray, v)
    up, down = [cost(ray+s*a, v+s*b) for s in [-.02, .02]]
    assert up == pytest.approx(down, abs=1.e-10)
    assert up > lower


def test_fail_closed_and_inventory(model):
    m, sheet, _, electron = model
    with pytest.raises(ValueError):
        sheet.steady(np.zeros(len(m.a)), 0., 0.)
    with pytest.raises(ValueError):
        skin.Skin(m).floor(np.eye(len(m.q))[1])
    control = skin.audit(electron)
    assert control["layer_to_isotropic_rest_energy"] == 2.
    assert control["rigid_launch"]["residual_fraction"] == 0
    assert .46 < control["inherited_launch"]["residual_fraction"] < .47
    assert not control["physical_layer_selected"]
