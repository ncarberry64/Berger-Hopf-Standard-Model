"""Equal optical inventory with fixed resting fields. No dynamical data enter the choice."""
import numpy as np
from scipy.optimize import brentq
from scipy.special import eval_legendre, roots_legendre

from .electron_sky import Population, _moment_error
from .gap_metric import require


def matched(flux, bath, order):
    """The lowest odd stress-invisible Legendre harmonic on the q axis."""
    t, w = roots_legendre(order)
    p, q = np.meshgrid(t, t, indexing="ij")
    weight = np.outer(w, w)/4
    f = bath-flux.signed((p+q)/2, (p-q)/2)
    g = eval_legendre(3, q)
    safe = bath-flux.bath
    require(safe > 0 and np.min(f) >= safe, "positive everywhere by the Chebyshev bound")

    def mean(x):
        return np.sum(weight*x)

    def secant(d):
        if not d:
            return .75*mean(f**(-.25)*g)
        return mean(f**.75*np.expm1(.75*np.log1p(d*g/f)))/d

    right = .9*safe
    require(secant(0.) > 0 > secant(right), "bracket distinct equal-inventory root")
    step = brentq(secant, 0., right, xtol=2.e-13)
    c = np.zeros((4, 4))
    c[0, 3] = step
    other = Population(flux, c)
    alt = bath-other.signed((p+q)/2, (p-q)/2)
    energy = mean(f)
    original = mean((f/energy)**.75)
    revised = mean((alt/energy)**.75)
    moments = [mean(p*f), mean(q*f), mean(eval_legendre(2, p)*f)]
    require(abs(moments[0]) < 1.e-10 and min(abs(x) for x in moments[1:]) > 1.,
            "torus frequencies depend on both variables and the first moment fixes q")
    require(abs(revised-original) < 1.e-13 and abs(mean(alt-f)) < 1.e-10, "matched control")
    return other, dict(order=order, coefficient=step, floor=safe-step,
                       initial_derivative=secant(0.), secant_at_upper=secant(right),
                       third_moment_change=mean((alt-f)*g), rms_change=np.sqrt(mean((alt-f)**2)),
                       energy=energy, normalized_inventory=[original, revised],
                       moments_p_q_P2p=moments, moment_error=_moment_error(other))


def comparison(a, state, saved):
    """Both populations are preparations, not freely interchangeable states of a history."""
    bath = 4.5/a.lam
    _, coarse = matched(state[3], bath, 64)
    alternative, fine = matched(state[3], bath, 128)
    require(abs(fine["coefficient"]-coarse["coefficient"]) < 1.e-9 and
            fine["moment_error"] < 1.e-10 and
            abs(fine["normalized_inventory"][0]-saved["archived_inventory"]) < 1.e-10,
            "same pressure, phase measure and independent resolution")
    return alternative, dict(control="add d P3(q), fixed by inventory alone", scans=[coarse, fine],
                             same_reversible_history=False, stationary_branch_selected=False)
