"""The mass term as both a Berger parameter derivative and a source for the spatial scale."""
from itertools import combinations_with_replacement
from math import pi
from types import SimpleNamespace as NS

import numpy as np

from . import deformation_fields as df, deformation_gravity as gravity, selection_modes as sm
from .gap_metric import require


def _pair(z):
    return [float(z.real), float(z.imag)]


def _mass(left, right):
    """Signed M bilinear. The bra carrier already has the opposite angular shift."""
    return sum((-1)**i*(b.rows.conj()*k.rows[..., ::-1]).sum(axis=(-1, -2))
               for i, (b, k) in enumerate(zip(left.bra, right.ket, strict=True)))


def _waves(run, sol, third):
    waves = {(0, df.O): run.bg}
    waves.update({(1, k): v for k, v in run.fields.items()})
    for k, v in sol.items():
        waves[2, k] = v.field
        if k != df.O:
            waves[2, df.neg(k)] = v.mirror
    if third is not None:
        waves[3, df.A] = third
        other = df.select(third, None, reverse=True)
        other.ket, other.bra = third.bra, third.ket
        waves[3, df.neg(df.A)] = other
    return waves


def _product(left, right, operation=np.multiply):
    """Only the first angular harmonic and its conjugate are available at degree three."""
    result = {}
    for (i, k), a in left.items():
        for (j, p), b in right.items():
            if i+j > 3:
                continue
            key = i+j, df.add(k, p)
            if i+j == 3 and key[1] not in (df.A, df.neg(df.A)):
                continue
            result[key] = result.get(key, 0.)+operation(a, b)
    return result


def _terms(run, sol, third):
    waves = _waves(run, sol, third)
    f = {key: v.h if key[0] else 1. for key, v in waves.items()}
    s = {key: v.u if key[0] else v.S for key, v in waves.items()}
    mass = _product(waves, waves, _mass)
    scale_source = {key: run.bg.mu*x for key, x in _product(f, mass).items()}
    return NS(waves=waves, mass=mass, scale_source=scale_source,
              trace=_product(s, scale_source), fs=_product(f, s))


def density(run, sol, third=None):
    """Radial arrays of mu F s [M] by (order, (m,n)), both angular signs included."""
    t = _terms(run, sol, third).trace
    return t if third is not None else {k: v for k, v in t.items() if k[0] <= 2}


def _gravity_rows(bg, terms, order, key):
    """Pair the independent metric variation with two normalized scale profiles."""
    f, dy = sm.radial(bg.y, *key, 2)
    dr = (2*np.sqrt(bg.y*(1-bg.y)))[:, None]*dy
    h = np.zeros_like(f)
    b = np.zeros(f.shape+(3,))
    q = np.zeros(f.shape+(3, 3))
    tests = NS(u=f, ur=dr, h=h, hr=h, b=b, br=b, q=q, qr=q)
    waves = [(i, w) for (i, k), w in terms.waves.items() if 0 < i <= order]
    grav = np.zeros(2, complex)
    for n in range(1, order+1):
        for inputs in combinations_with_replacement(waves, n):
            if sum(i for i, w in inputs) != order:
                continue
            modes = [w for i, w in inputs]
            if tuple(map(sum, zip(*(w.key for w in modes)))) == key:
                grav += gravity.residual(bg, modes, tests)
    spin = f.T@(bg.w*terms.scale_source[order, key])
    return spin, grav


def _stationary(bg, trace):
    f = bg.state[0]
    u, _, lap, delta = bg.state[1]
    s = bg.S
    stress = f["energy"]-f["pressure"]-f["p11"]-f["p22"]
    curvature = -6*s*(lap+s*u*(1+s))-4*delta*s**4
    integrated = bg.w@(-6*s*s*u*(1+s)-4*delta*s**4+6*bg.Sr**2/bg.gamma)
    return dict(stress=float(max(abs(trace-stress))), scale=float(max(abs(trace-curvature))),
                integrated=float(abs(bg.w@trace-integrated)))


def log_slopes(shape):
    """Derivatives with respect to log(a_B) for the three stored charged-lepton slots."""
    require(shape > 0., "positive shape")
    width = shape**2/(2*pi)
    vacuum = -shape/(4*pi**2)
    return {name: dict(q=q, fixed_v=-q*q*width, fixed_tau_R=-q*q*width,
                       tree_at_fixed_energy_unit=vacuum-q*q*width)
            for name, q in (("tau", 0), ("mu", 1), ("e", 3))}


def audit(run, sol, third, shape):
    """Probe the mass dependence at the given fields without introducing a dynamical shape."""
    require(third is not None, "cubic first harmonic required for trace audit")
    bg = run.bg
    terms = _terms(run, sol, third)
    t = terms.trace
    slopes = log_slopes(float(shape))
    g = slopes["e"]["fixed_tau_R"]
    checks = _stationary(bg, t[0, df.O])
    checks["conjugacy"] = float(max(max(abs(x-t[j, df.neg(k)].conj())) for (j, k), x in t.items()))
    checks["exchange"] = float(max(max(abs(x-t[j, k[::-1]][::-1].conj()))
                                   for (j, k), x in t.items() if j <= 2))
    t0 = float((bg.w@t[0, df.O]).real)
    t2 = float((bg.w@t[2, df.O]).real)
    sides = [float((bg.w@(bg.mu*bg.S*(v.rows.conj()*v.rows[..., ::-1]).sum((-1, -2)))).real)
             for v in bg.ket]
    pieces = [sum(float((bg.w@(bg.mu*x*terms.mass[2-i, df.neg(k)])).real)
                  for (j, k), x in terms.fs.items() if j == i and (2-i, df.neg(k)) in terms.mass)
              for i in (0, 1, 2)]
    checks["signed_pair"] = abs(sides[0]-sides[1]-t0)
    checks["mean_split"] = abs(sum(pieces)-t2)
    records = []
    errors = []
    for order, key in [(1, df.A), (1, df.B), *((2, k) for k in df.EVEN), (3, df.A)]:
        spin, grav = _gravity_rows(bg, terms, order, key)
        residual = spin+grav
        # The first scalar row is held out at the cubic fundamental.
        if order == 3:
            dipole = bg.gamma*residual[0]
            errors.append(abs(residual[1]))
        else:
            errors.extend(abs(residual))
        norm = float(np.sqrt(bg.w@abs(t[order, key])**2))
        records.append(dict(order=order, key=list(key), trace_norm=norm, log_gradient_norm=abs(g)*norm,
                            scale_rows=[_pair(z) for z in spin], gravity_rows=[_pair(z) for z in grav],
                            residual=[_pair(z) for z in residual]))
    checks["scale_rows"] = float(max(errors))
    require(max(checks.values()) < 1.e-8 and abs(dipole) < 1.e-8, "mass and scale variation")
    return dict(trace0=t0, trace2=t2, dlog_shape_H0=g*t0, dlog_shape_H2=g*t2, log_slopes=slopes,
                trace0_before_subtraction=sides, trace2_by_metric_order=pieces,
                sectors=records, checks=checks, cubic_scale_dipole=_pair(dipole),
                assumptions=["canonical signed pair", "fixed mass unit m_tau R",
                             "partial derivative at the saved fields", "first axis only at cubic order"],
                homogeneous_first_order_zero=True, dynamical_shape_derived=False,
                physical_prediction=False)
