"""Orbit constraints, invisible directions, and a meridian load test at the saved event."""
from math import pi
import numpy as np
from scipy.special import eval_legendre

from .cycle_beat import matched
from .equilibrium_memory import parts
from .gap_metric import require
from .parent_stationary_energy import model
from .preparation_skin import basis
from .preparation_waves import Waves
from .recirc_loop import T
from .sustain_history import ARMS


def tail_weights(a):
    """Changes in the integrated |Y|-weighted tail above a for unit D2 and H4."""
    return np.array([a*a*(1-a)**2*(8*a+1)/15, a**3*(1-a)**2*(3*a-2)*(4*a-1)/3])


def slack_bound(c, b, d, a):
    """Initial excess over the tangent bound at constant intensity c, launch c+bY-dX."""
    require(0 < d <= b < c/2 and 0 < a < (1-b/c)**.25, "two-sided contact bound")
    lo, hi = (a/(1+s*b/c)**.25 for s in (1., -1.))
    upper = d+(b-d)*hi
    lower = max(0., d-(b+d)*lo)
    factor = ((1+b/c)**(-1.5)+(1-b/c)**(-1.5))/2
    return a*a*factor*(upper**3+lower**3)/(24*d*c)


def slack(c, b, d, a, order=32):
    """Independent numerical check, split at every sign of the end-point positive parts."""
    from scipy.optimize import brentq
    lo, hi = (a/(1+s*b/c)**.25 for s in (1., -1.))
    def residual(y):
        return abs(c*(1-(a/y)**4))

    knots = {lo, a, hi}
    for left, right in ((lo, a), (a, hi)):
        for sign in (-1, 1):
            def f(y):
                return abs(b*y+sign*d*(1-y))-residual(y)
            if f(left)*f(right) < 0:
                knots.add(brentq(f, left, right))
    knots = sorted(knots)
    x, w = np.polynomial.legendre.leggauss(order)
    value = 0.
    for left, right in zip(knots[:-1], knots[1:]):
        y = (left+right+x*(right-left))/2
        def positive(t):
            return np.sign(t)*np.maximum(0., abs(t)-residual(y))**2
        h = positive(b*y+d*(1-y))-positive(b*y-d*(1-y))
        value += (right-left)/(8*d)*(w@(y*h))
    return value


def allowable(c, b, d, prior, a=7/16):
    """Necessary bounds for the two-term sign average with nonnegative D2."""
    q = slack_bound(c, b, d, a)
    approx = slack(c, b, d, a)
    u, v = tail_weights(a)
    require(0 < approx <= q and u > 0 > v, "positive tail witness")
    center = prior["controls"]["central"]
    k = np.array([center["angular"][2], -center["fourth"][2]])
    ceiling = np.array([8/15, -prior["fourth_center_bounds"][0]])
    require(np.all((0 < k) & (k < ceiling)), "two first-mode slopes")
    slope = q*max(ceiling/[u, -v])
    return dict(bath=c, second=b, first=d, witness=a, tail_weights=[float(u), float(v)],
                slack=approx, slack_bound=q, quadratic_upper=q/(u-.6*v),
                negative_fourth_upper=-q/v, aligned_slope_upper=slope,
                aligned_slope_with_numerical_coefficients=q*max(k/[u, -v]),
                tension_per_radius_upper=slope/2)


def drag(degree, order=24):
    """Torque derivative w.r.t. a speed profile per unit change of each even coefficient."""
    x, w = np.polynomial.legendre.leggauss(order)
    r = (1+x)/2
    y = r*r
    e = basis(y, degree)[0]
    # dy*r = 2*r^2 dr, and the speed and torque share the same basis.
    return np.array([e.T@((w*y*f)[:, None]*e) for f in
                     (.5+0*y, (5*y-3)/40, -eval_legendre(4, r)/48)])


def endpoint(l, waves, rec, matrices):
    """Read right limits from a saved departure and current memory, no continuation."""
    m, skin, eps = l.loop, l.skin, rec["model"]["eps"]
    state = np.asarray(rec["state"])
    _, _, memory, _, v, d, _, moment, delay, _ = parts(l, state)
    tr = np.asarray(rec["trace"])
    inc = tr[0, :l.n]-memory
    tens = tr[:, l.n:l.n+waves.n]
    wave = tens[0]-delay
    gap = inc-skin.u@v
    shear = waves.split*(wave+waves.k@d)
    jump = (2*eps/T)*(m.q@gap)
    sjump = (2*eps/T)*(waves.q@shear)
    contact = skin.u.T@jump
    # Split cost plus relative mechanical work equals the loss of incident perturbation energy.
    angular_loss = (1-eps)*(gap@jump)
    balance = (inc-eps*gap)@jump-angular_loss-v@contact
    zero = (waves.split == 0) & (abs(waves.rot).sum(axis=0) == 0)
    frozen = np.max(abs(moment[zero]))
    trace = np.max(abs(tens[:, zero]))
    require(zero.sum() == 2 and max(frozen, trace, abs(balance)) < 1.e-12, "orbit means and work")
    torque = -2*eps/(pi*m.scale)*(matrices[1:]@v)
    sign = np.linalg.svd(torque, compute_uv=False)
    require(sign[1] > 1.e-7, "two independent meridian readings")
    return dict(zero_diagonal_moment_max=frozen, zero_diagonal_trace_max=trace,
                torque=m.scale*contact[0], relative_power=v@contact, split_cost=angular_loss,
                shear_cost=(1-eps)*(shear@sjump), balance_error=abs(balance),
                torque_derivatives=torque.tolist(), power_derivatives=(torque@v/m.scale).tolist(),
                sensitivity_singular_values=sign.tolist())


def audit(electron, prior, restart):
    """Admissible conditional transfer from the matched or earlier rigid launch."""
    require(prior["turns"] == restart["turns"] == 1431 and set(restart["comparisons"]) == set(ARMS),
            "same 1431 data")
    rows = {"e": restart["trials"]["e"], **restart["comparisons"]}
    cfg = rows["e"]["model"]
    l = model(electron, cfg["mu"]).layer
    m, waves = l.loop, Waves(l)
    c = m.scale**2/4
    _, left, right, _ = matched(l)
    b, d = m.scale*right[0], -m.scale*left[0]
    require(np.allclose([b, d], [30, 80/3]) and cfg["winding"] == 5 and
            all(z["model"] == cfg and z["turns"] == 1431 for z in rows.values()), "matched budget")
    matrices = drag(l.degree)
    base = np.max(abs(matrices[0]-2*l.skin.u.T@m.q@l.skin.u))
    require(max(base, *abs(matrices[1:, 0, 0])) < 1.e-12, "rigid drag and angular work")
    old = prior["results"]["tube"]
    return dict(status="conditional orbit bounds and separated angular-contact sensitivities",
                assumptions=["same unit optical chart at the two endpoints",
                             "cyclic second angle, homogeneous ray propagation and reciprocal splits",
                             "finite positive launch controls extend only the specified first variations",
                             "sign-averaged final pattern restricted to the given D2 and H4 terms",
                             "load derivatives hold incidence fixed on the resting meridian"],
                matched=allowable(c, b, d, old), rigid=allowable(c, b, b, old),
                derivative_rows=["quadratic_at_fixed_unsigned_second_momentum", "fourth"],
                rigid_speed_readout=matrices[1:, :, 0].tolist(), drag_error=base,
                cases={name: endpoint(l, waves, rec, matrices) for name, rec in rows.items()},
                nonlinear_distribution_selected=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
