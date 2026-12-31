"""Direct weak variations and localized stability of the relaxed polar branch."""
import json
from pathlib import Path

import numpy as np
import pytest
from scipy.special import roots_legendre

from bhsm.systems import axial_response as ar, relaxation_tip as rt, renewal_profile as pr


def solution():
    a, b = rt.system()
    return np.linalg.solve(a[:4], b[:4])


def test_joint_rows():
    s, n, w, z = solution()
    assert np.allclose([s, n, w, z], [-1214/35451, 2146/19695, 406/6565, 187/303],
                       rtol=0., atol=1.e-13)
    assert np.linalg.norm(rt.residual(solution())) < 1.e-13
    a, b = rt.system(True)
    assert np.linalg.norm(a@np.linalg.lstsq(a, b, rcond=None)[0]-b) > .04


@pytest.mark.parametrize("metric", ("lapse", "radial", "angular"))
def test_compact_metric_variation(metric):
    # Extract the linear geometry coefficient by an imaginary step.
    # Vary the unreduced static scalar curvature, including the lapse Laplacian.
    t, weight = roots_legendre(64)
    y, eps = np.exp(t), 1.e-16j
    s, n, w, z = solution()
    v = eps*y**1.25
    S, N, W = y*(1+s*v), 1+n*v, 1+w*v
    # Log derivatives with respect to t = log y.
    ds, dn = 1+1.25*s*v/(1+s*v), 1.25*n*v/N
    dds, ddn = 1.25**2*s*v/(1+s*v)**2, 1.25**2*n*v/N**2
    density = 6*(2*ds**2+dds-ds)+2*(dn**2+ddn-dn+3*ds*dn)
    rc = 6/S**2-density/y**2
    probe = np.array([(1-t*t)**4, -8*t*(1-t*t)**3, 8*(1-t*t)**2*(7*t*t-1)])
    qn, qn1, qn2 = probe*(metric == "lapse")
    qb, qb1, _ = probe*(metric == "radial")
    qs, qs1, qs2 = probe*(metric == "angular")
    diff = 6*(4*ds*qs1+qs2-qs1-ds*qb1)+2*(2*dn*qn1+qn2-qn1-dn*qb1+3*ds*qn1+3*dn*qs1)
    drc = -12*qs/S**2+(2*qb*density-diff)/y**2
    potential = v/y**2
    dx = -2*((5/8)**2*qb+3*qs)/((5/8)**2+3)
    part = (qn+qb+3*qs)*(potential-rc)-drc+dx*(4*potential-3*rc)
    if metric == "radial":
        part -= 2.25*(1-z)*potential*qb
    assert abs(weight@(N*S**3*W*y*part).imag/eps.imag) < 1.e-11


@pytest.mark.parametrize("b", [.6, 1.5])
def test_weight_from_actual_material(b):
    s, _, w, _ = solution()
    d, g = rt.corrections(b, s, w)
    x, wt = roots_legendre(64)
    # Set rho=t^8 and read off Taylor coefficients by circular quadrature.
    angle = 2*np.pi*np.arange(128)/128
    t = .35*np.exp(1j*angle)
    rho = t**8
    z = (1+x)/2

    def f(y):
        return b*y**5*(1+d*y**6+g*y**10)

    fp = b*t**(-3)*(5+11*d*t**6+15*g*t**10)/8
    depth = np.sin(2*f(z*t[:, None]))**2@(wt*4*z**7)*rho
    lam = 2*depth-depth**2
    orbit = rho*(1+s*t**10)
    X = fp**2+3*(np.sin(f(t))/orbit)**2+.75*np.cos(2*f(t))
    W = lam*(1+X**3)
    W0 = 8*b**2/rt.A*(b*b*rt.L)**3
    assert abs(np.mean(W/W0)-1) < 1.e-12
    assert abs(np.mean(W/W0/t**6)) < 1.e-10
    assert abs(np.mean(W/W0/t**10)-w) < 1.e-9


def test_plancherel_matches_annulus():
    first, second = rt.annulus(187/303)
    assert abs(first) < 1.e-10
    t, weight = roots_legendre(240)
    k = np.arange(0., 120., .08)
    freq = np.ones_like(k)
    freq[0] = .5
    transform = (np.exp(-1j*np.outer(k, t))@(weight*np.exp(13*t/8)*(1-t**2)**4))
    y = k*k
    multiplier = (29728305+5695296*y)/4755989+63720/(101*(64*y+25))
    avg = (freq@(abs(transform)**2*multiplier))/(freq@abs(transform)**2)
    assert 12.65 < rt.symbol(187/303)[-1] < avg
    assert abs(second-avg) < 2.e-8


def test_saved_inputs():
    folder = Path(__file__).resolve().parents[1]/"artifacts"/"systems"

    def saved(k):
        return json.loads((folder/(k+".json")).read_bytes())
    old, r, *_ = ar.inputs(*(saved(k) for k in ("parent_return", "mixed_flow", "slice_path",
                                                "coupled")))
    result = rt.audit(saved("localization"), pr.form(old, r, 40, 288, 28))
    assert result["old_branch_weight_power_if_restored"] < 0
    assert result["combined_weight_power"] == 0
    assert not result["dynamic_relaxation_demonstrated"]
    assert not result["global_moment_solved"]
    assert not result["physical_prediction"]
