"""Limited-band return from a bounded test current along a uniform strip."""
from math import factorial, pi, sqrt, sin, cos

from scipy.optimize import brentq

from .gap_metric import require


def concentration(p, z, n):
    """Necessary high-angular-mode power for a beam, then a Bessel tail bound."""
    require(0 < p < 1 and n >= 0 and 0 < z < n+2, "band and angular order")
    gap = sqrt(1-cos(pi/(2*n+2)))
    if gap <= sqrt(1-p):
        return 1.
    delta = (gap-sqrt(1-p))/(gap+sqrt(2))
    tail = 2*(z**(n+1)/factorial(n+1))**2/(1-(z/(n+2))**2)
    return min(1., tail/delta**2)


def audit(front):
    """Compare with conversion of the saved inventory, no residual or recoil."""
    h = front["half_length"]
    energy, _, py = front["at_pinch"]
    p = abs(py)/energy
    beta = brentq(lambda x: sin(x)/x-p, 1.e-10, pi)
    omega = 1/h
    # The image of the post-contact diamond lies within radius h from the event.
    factor = concentration(p, omega*h/2, 8)
    areas = front["diamond_areas"]
    bands = {k: (omega*a)**2/(8*pi) for k, a in areas.items()}
    require(0 < factor < beta/pi < 1 and bands["open"] < bands["through"], "beam cap")
    return dict(cutoff=omega, radius_bound=h, angular_order=8, momentum_fraction=p,
                best_arc_half_angle=beta, arc_fraction=beta/pi, tail_factor=factor,
                energy_cap_per_squared_current=bands,
                directed_cap_per_squared_current={k: bands[k]*factor for k in ("through", "open")},
                matched_has_same_momentum=False, full_spectrum_bounded=False)
