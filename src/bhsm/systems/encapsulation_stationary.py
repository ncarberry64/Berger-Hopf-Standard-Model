"""Mass-row alignment and kinetic normalization on the moving stationary branch."""
import numpy as np
from scipy.linalg import null_space

from . import parent_stationary_energy as steady
from .exchange_levels import Levels
from .gap_metric import require


def split(h, x):
    """Separate the equal and opposite fields in the two spatial rows."""
    m = len(h)//2
    require(np.linalg.norm(h-h.T) < 1.e-10 and
            np.linalg.norm(h[:m, m:]-x*np.eye(m)) < 1.e-11, "mass is the only row exchange")
    return (h[:m, :m]+h[m:, m:])/2, (h[:m, :m]-h[m:, m:])/2


def alignment(h, omega, c, x):
    """Resolve the mismatch without dividing a tiny difference of two energies."""
    v, direction = split(h, x)
    u, d = np.split(c, 2)
    a = u@d/(u@u)
    require(a > 0 and np.linalg.norm(h@c-omega*c) < 1.e-10, "stationary pair")
    q = null_space(u[None, :])
    residual = q.T@(d/a)
    op = q.T@(direction-v)@q+(omega-x*a)*np.eye(q.shape[1])
    drive = q.T@(v@u)
    gap = np.min(abs(np.linalg.eigvalsh(op)))
    require(gap > 0 and np.linalg.norm(op@residual-2*drive) < 1.e-8, "spatial mismatch")
    mismatch = np.linalg.norm(residual)/np.linalg.norm(u)
    forcing = np.linalg.norm(drive)/np.linalg.norm(u)
    factor = 1/np.hypot(1., mismatch)
    require(abs(factor-u@d/(np.linalg.norm(u)*np.linalg.norm(d))) < 1.e-12
            and mismatch <= 2*forcing/gap+1.e-9, "row projection bound")
    return dict(alignment=factor, gap=gap, forcing=forcing, mismatch=mismatch,
                alignment_floor=1/np.hypot(1., 2*forcing/gap), second=d@d)


def reduced(h, omega, c):
    """Exact inverse kernel and frequency derivative for a fixed returned field."""
    m = len(h)//2
    retained = [0, m]
    other = np.delete(np.arange(2*m), retained)
    a = h[np.ix_(retained, retained)]
    b = h[np.ix_(other, retained)]
    op = omega*np.eye(len(other))-h[np.ix_(other, other)]
    gap = min(abs(np.linalg.eigvalsh(op)))
    require(gap > .7, "spatial complement gap")
    w = np.linalg.solve(op, b)
    r = c[retained]
    kernel = omega*np.eye(2)-a-b.T@w
    k = np.eye(2)+w.T@w
    require(np.linalg.norm(w@r-c[other]) < 1.e-10 and np.linalg.norm(kernel@r) < 1.e-10
            and abs(r@k@r-1) < 1.e-10, "normalized retained mode")
    e, u = np.linalg.eigh(k)
    root = (u/e**.5)@u.T
    return dict(complement_gap=gap, kinetic_change=e[-1]-1,
                unnormalized=-kernel[0, 1]/a[0, 1],
                normalized=-(root@kernel@root)[0, 1]/a[0, 1])


def tangent(response, state, omega):
    """Differentiate the constrained stationary state, including all returned fields."""
    l = response.layer
    n = l.r.size
    c, _, p, _ = l.r.unpack(state)
    y = np.r_[c, p, omega]
    mass = np.roll(c, n//2)

    def equations(v):
        col, field = v[:n], v[n:-1]
        trial = np.r_[col, 0*col, field, 0*field]
        src, a, b, d = steady.inputs(response, trial)
        pressure, back = response.stress.evaluate(trial, d)
        rate = l.rate(trial, src, (a-b)/l.unit, v[-1])+back
        # One common scaling of the variational equations gives a symmetric Jacobian.
        residual = np.r_[rate[n:2*n], rate[-len(p):]/(2*l.r.a.lam), .5*(col@col-1)]
        return residual, pressure, d, src[2]

    step = 1.e-20
    jac = np.column_stack([equations(y+1j*step*v)[0].imag/step for v in np.eye(len(y))])
    require(np.max(abs(jac-jac.T)) < 1.e-9, "reciprocal stationary variation")
    rhs = np.r_[mass, np.zeros(len(y)-n)]
    slope = np.linalg.solve(jac, rhs)
    residual, dp, ds, dj = [out.imag/step for out in equations(y+1j*step*slope)]
    require(np.linalg.norm(residual-rhs) < 1.e-10 and abs(c@slope[:n]) < 1.e-12,
            "returned mass tangent")
    return dict(curvature=4*mass@slope[:n], frequency_slope=slope[-1],
                pressure_slope_norm=np.linalg.norm(dp), strain_slope_norm=np.linalg.norm(ds),
                angular_slope_norm=np.linalg.norm(dj))


def branch(electron, x, degree, order):
    """Reconstruct the unsaved column, then evaluate two different projections."""
    response = steady.model(electron, x, degree, order)
    l = response.layer
    state, omega = steady.solve(response)
    c = state[:l.r.size]
    h = l.r.base+steady.matrix(response, Levels(l), state)
    load = response.stress.evaluate(state, np.zeros(4))[0]
    strain = -response.shape@load
    return dict(x=x, frequency=omega, pressure_norm=np.linalg.norm(load),
                strain_norm=np.linalg.norm(strain),
                **tangent(response, state, omega), **alignment(h, omega, c, x), **reduced(h, omega, c))


def audit(electron, xs, archive):
    result = {}
    for key, x in xs.items():
        row = branch(electron, x, 7, 10)
        if key in archive["cases"]:
            old = archive["cases"][key]
            require(all(abs(row[k]-old[k]) < 1.e-9 for k in ("frequency", "strain_norm", "x")),
                    "same moving layer")
        fine = branch(electron, x, 9, 12)
        result[key] = dict(**row, resolution_change={
            k: abs(row[k]-fine[k]) for k in ("alignment", "normalized", "strain_norm", "forcing",
                                                    "curvature", "pressure_slope_norm")})
    return result
