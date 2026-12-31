"""Two independent motions of the same optical orbit, with exact Maxwell work."""
from fractions import Fraction as Q
from math import comb
import numpy as np
from numpy.polynomial import Polynomial as Poly
from .gap_metric import require


def coordinate():
    return Poly([Q(0), Q(1)])


def at(p, x):
    # Polynomial.__call__ converts coordinates to floating point.
    return sum(v*Q(x)**i for i, v in enumerate(p.coef))


def integral(p):
    return sum(x / Q(i+1) for i, x in enumerate(p.coef))


def potentials(n=5):
    """Monomial Maxwell inverses for one density and its unit Hopf current."""
    y = coordinate()
    a = sum(y**j*Q(1, 4*(j+1)) for j in range(n+1))
    b = sum(y**j*Q(1, 4*(n+1)) for j in range(n+1))
    v = sum(y**j*Q(1, 4*j) for j in range(1, n+1))
    return v-integral(v), a, b


def forms(n=5):
    """Scalar and two vector cross terms as polynomials in squared axis alignment."""
    v, a, b = potentials(n)
    y, x = coordinate(), coordinate()
    h = y*a+(1-y)*b
    scalar, magnetic, cross, contrast = [0*x for _ in range(4)]
    for k in range(n+1):
        coeff = (n+1)*comb(n, k)**2*x**k*(1-x)**(n-k)
        p = y**k*(1-y)**(n-k)
        scalar += coeff*integral(p*v)
        magnetic += coeff*integral(p*h)
        half = sum(z*Q(1, 2**(i+1)*(i+1)) for i, z in enumerate(p.coef))
        contrast += coeff*half
        if k < n:
            mixed = (n+1)*comb(n, k)*comb(n, k+1)*x**(k+1)*(1-x)**(n-k)
            cross += mixed*integral(p*y*(b-a))
    return scalar, (2*x-1)*magnetic-2*cross, -magnetic, contrast-Q(1, 2**(n+1))


def interaction(mu, n=5):
    """Changes in total static energy relative to the bare pair, divided by lambda."""
    c, co, counter, contrast = forms(n)
    speed2 = Q(2*n+3)**2/(Q(2*n+3)**2+4*Q(str(mu))**2)
    electric = at(c, 1)-c
    pieces = [speed2*(at(co, 1)-g) for g in (co, counter)]
    work = [electric-b for b in pieces]
    require(at(co, 0) == at(counter, 0) and at(work[0], 1) == 0 and at(contrast, 1) == 0,
            "coincident and linked endpoints")
    require(min(work[0].coef[1:]) > 0 and max(work[1].coef[1:]) < 0,
            "opposite energy slopes")
    return electric, pieces, work, contrast


def audit(a, old):
    c, co, counter, _ = forms()
    e, b, w, q = interaction(a.mu)
    alpha = a.lam*np.pi/2
    require(abs(alpha-1/(4*np.pi*16)) < 1.e-14, "optical action normalization")
    def sample(p, x):
        return float(at(p, x))*a.lam
    require(abs(sample(e, 0)-old["electric"]) < 1.e-6 and
            abs(sample(b[0], 0)-old["magnetic"]) < 1.e-6, "static field energy")
    derivative = old["electric"]-old["magnetic"]
    data = {}
    for name, j, x, angular in [("linked", 0, 0, [5, -5]), ("together", 0, 1, [11, 1]),
                                ("opposed", 1, 1, [0, 0])]:
        shift = sample(w[j], x)
        data[name] = dict(shift=round(shift, 13), electric=round(sample(e, x), 13),
                          magnetic=round(sample(b[j], x), 13),
                          pair_total=round(2*a.energy+shift, 12),
                          work_from_linked=round(shift-sample(w[0], 0), 13),
                          angular=angular)
    diff = data["linked"]["pair_total"]-old["pair_energy"]
    require(0 < diff < 1.e-7, "stationary energy comparison")
    x = [Q(i, 100) for i in range(101)]
    return dict(optical_alpha=round(alpha, 14), optical_inverse_alpha=round(1/alpha, 10),
                lambda_optical=round(a.lam, 14), mu=round(a.mu, 15),
                stationary_derivative_log_alpha=round(derivative, 12),
                trial_minus_stationary=round(diff, 12), endpoints=data,
                coefficients_in_ascending_alignment={name: [str(v) for v in p.trim().coef]
                    for name, p in zip(("scalar", "together", "opposed", "contrast"),
                                       (c, co, counter, q))},
                trace=dict(alignment=[float(i) for i in x],
                           charge=[round(float(at(q, i)), 10) for i in x],
                           together=[round(sample(w[0], i), 12) for i in x],
                           opposed=[round(sample(w[1], i), 12) for i in x]))
