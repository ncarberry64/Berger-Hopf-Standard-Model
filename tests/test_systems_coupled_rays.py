"""Position, direction, response and canonical-variation checks for the optical block."""
from copy import copy
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import coupled_rays as cr, equilibrium_marker as em, selection_rays as rays


@pytest.fixture(scope="module")
def background():
    path = Path(__file__).resolve().parents[1]/"artifacts"/"systems"
    a, state = em.ec.build(*[json.loads((path/(s+".json")).read_bytes()) for s in ("electron", "circulation")])
    return state, a.lam/3


def test_uniform_retarded_shear_matches_two_quadratures():
    g, n, c = .0023, 3, 4
    q = n+1
    poles = cr.residues(None, g, n, c, 30)
    fixed = cr.static(None, g, n, c, 30)
    np.testing.assert_allclose(g*fixed[q, q], .125, atol=1.e-13, rtol=0.)
    for b in poles.values():
        assert np.max(abs(g*(b-np.diag(np.diag(b))))) < 1.e-11
    s = .21+.54j
    response = fixed+sum(b/(1j*s-k) for k, b in poles.items())
    assert abs(4*g/.625*response[q, q]-.8*s*s/(s*s+1.)) < 1.e-12


def test_saved_lapse_and_reversed_occupation(background):
    state, g = background
    n, c = 4, 2
    blocks = cr.residues(state, g, n, c, 40)
    old = em.residues(state[3], g, n, 40)
    reverse = list(state)
    reverse[3] = copy(state[3])
    reverse[3].odd = -reverse[3].odd
    back = cr.residues(reverse, g, n, c, 40)
    sign = np.r_[np.ones(n+2), -np.ones(2*c)]
    for k, b in blocks.items():
        np.testing.assert_allclose(b[:n+1, :n+1], old[k], rtol=0., atol=2.e-10)
        np.testing.assert_allclose(b, -back[-k]*np.outer(sign, sign), rtol=0., atol=2.e-10)
    assert abs(blocks[1][0, n+1]) > .1
    assert np.max(abs(blocks[1][:n+2, n+2:])) > .1


def direct(z, dz, second):
    """Local contraction in the orthonormal frame, including the poloidal curl."""
    y = abs(z)**2
    x, b = np.sqrt(y), np.sqrt(1-y)
    phase = z/x
    radial = (dz*phase.conj()).real/b
    first = (dz*phase.conj()).imag
    last = second/b
    tr, tf = -.5j*b*b, .5*b*(1-5*y)
    tvv = 2*last*(tr*radial+tf*first)
    tv2 = abs(tr*radial+tf*first)**2+last**2*(abs(tr)**2+tf**2)
    f, df = em.ec.sm.toroidal(y, 1, 2)
    pr = 1j*b[:, None]*f/x[:, None]
    ph = -2*x[:, None]*((1-y[:, None])*df-f)
    poloidal = (pr*radial[:, None]+ph*first[:, None])/[3, 5]
    toroidal = f*second[:, None]
    columns = np.column_stack((em.ec.sm.radial(y, 1, 0, 3)[0], -.5*tvv, -toroidal, -poloidal))
    return phase[:, None]*columns, tv2


def test_free_impulse_and_canonical_terms_by_local_integration(background):
    # Integrate at fixed positions, tracing directions backward by an arbitrary delay.
    state, g = background
    time = .527
    lat, weights = roots_legendre(24)
    (vr, v1, v2), w = rays.sky(24)
    impulse = np.zeros((8, 8), complex)
    static = np.zeros_like(impulse)
    for y, wt in zip((1+lat)/2, weights/2, strict=True):
        z = np.sqrt(y)*np.ones_like(v1)
        dz = np.sqrt(1-y)*vr+1j*v1
        u, v = np.sqrt(y)*v1, np.sqrt(1-y)*v2
        intensity, du, dv = rays.intensity(state[3], 1.5/g, u, v)
        drive = 4*intensity+u*du+v*dv
        now, tv2 = direct(z, dz, v)

        def past(dt):
            c, s = np.cos(dt-time), np.sin(dt-time)
            return direct(c*z+s*dz, c*dz-s*z, v)[0]

        step = 1.e-4
        grad = (8*(past(step)-past(-step))-(past(2*step)-past(-2*step)))/(12*step)
        source = -drive[:, None]*grad+1j*du[:, None]*past(0.)
        impulse += wt*now.conj().T@(w[:, None]*source)
        static[:3, 3] += wt*now[:, :3].conj().T@(w*intensity*now[:, 3])
        static[3, 3] += wt*(w*intensity)@(.5*tv2-abs(now[:, 3])**2)
    static[3, :3] = static[:3, 3].conj()
    blocks = cr.residues(state, g, 2, 2, 34)
    pred = -1j*sum(b*np.exp(-1j*k*time) for k, b in blocks.items())
    np.testing.assert_allclose(g*pred, g*impulse, atol=1.e-9, rtol=0.)
    np.testing.assert_allclose(g*cr.static(state, g, 2, 2, 34), g*static, atol=1.e-12, rtol=0.)


def test_direct_lapse_shear_cancels_with_stationary_charged_stress(background):
    state, g = background
    n = 6
    # As required by the static spatial equation, the total background has zero shear.
    y, w = roots_legendre(len(state[0]["p12"]))
    y, w = (1+y)/2, w/2
    b = np.sqrt(1-y)*(1-5*y)/2
    charged = -(w*b*state[0]["p12"])@em.ec.sm.radial(y, 1, 0, n+1)[0]
    fixed = cr.static(state, g, n, 0, 40)
    assert np.max(abs(fixed[:n+1, n+1]+charged)) < 1.e-11
