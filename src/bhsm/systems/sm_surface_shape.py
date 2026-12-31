"""Conditional Maxwell shape test on the regular constant-tension surface."""
from fractions import Fraction
from math import comb, cos, exp, factorial, pi, sin, sqrt

from scipy.integrate import quad, solve_ivp

from .equilibrium_surface import sphere
from .gap_metric import require
from .organize_flow import number


def pressure_cap(x):
    """Strict upper boundary on net inward pressure times areal radius / tension."""
    require(0 <= x <= pi/2, "cap angle in [0, pi/2]")
    c, h = cos(x), sin(x)
    return 4*h**5/(3*(pi-x)+c*h*(5-2*c*c))


def response(x, degree):
    """Normal field change in units of the base field times displacement / radius."""
    require(0 <= x <= pi/2 and degree in (1, 2), "dipole or quadrupole")
    c, h, a = cos(x), sin(x), pi-x
    if degree == 1:
        return 2*h**3/(a+c*h)
    return (3*a+c*h*(5-2*c*c))/(3*c*a+h*(2+c*c))


def integrated(x, degree):
    """Independent regular solution using the logarithmic derivative from the far pole."""
    require(0 < x <= pi/2 and degree >= 1, "curved exterior harmonic")

    def rate(t, w):
        return (degree*(degree+1)-w*(w+cos(t)))/sin(t)

    start = 1.e-4
    y = degree+degree*start**2/(4*degree+6)
    result = solve_ivp(rate, (start, pi-x), [y], method="DOP853", rtol=5.e-12, atol=1.e-13)
    require(result.success, "regular exterior field")
    return result.y[0, -1]-2*cos(x)


def stiffness(x, inward, degree):
    """Positive is restoring. The non-electric pressure difference is held fixed."""
    require(0 <= x <= pi/2 and isinstance(degree, int) and degree >= 0, "degree and angle")
    electric = 2*cos(x)+inward
    require(electric >= 0., "nonnegative electric pressure")
    if degree == 0:
        return sphere(0, 4*cos(x)*electric)
    if degree == 2:
        return 2*response(x, 2)*(pressure_cap(x)-inward)
    if x == 0:
        gain = degree-1
    else:
        gain = response(x, 1) if degree == 1 else integrated(x, degree)
    return sphere(degree, -2*electric*gain)


def series(order=4):
    """Exact coefficients for area and fixed-charge energy on a volume-preserving path."""
    def coefficient(power, shift, weight):
        return sum(weight(k)*sum((-1)**j*comb(k, j)*(shift-3*j)**power
                                 for j in range(k+1))/factorial(power) for k in range(power+1))

    def area(k):
        return Fraction(comb(2*k, k), (2*k+1)*4**k)

    result = []
    for n in range(order+1):
        a = (Fraction((-1)**n, factorial(n))+coefficient(n, Fraction(1, 2), area))/2
        b = coefficient(n, Fraction(-1), lambda k: Fraction(1, 2*k+1))
        result.append((a, b, a+2*b))
    return result


def spheroid(u):
    """Area and exterior energy ratios by quadrature at fixed volume and charge."""
    a, c = exp(-u/2), exp(u)
    surface = quad(lambda y: a*sqrt(c*c*(1-y*y)+a*a*y*y), 0., 1., epsabs=1.e-13)[0]
    field = quad(lambda y: 1/(c*(1-(1-(a/c)**2)*y*y)), 0., 1., epsabs=1.e-13)[0]
    return surface, field


def audit():
    rows = []
    for x in (0., .01, .1, .5, 1., 1.2, 1.4):
        cap = pressure_cap(x)
        error = max(abs(integrated(x, n)-response(x, n)) for n in (1, 2)) if x else None
        require(error is None or error < 1.e-9, "closed and integrated angular response")
        rows.append(dict(angle=x, inward_cap=number(cap), inward_lower_exclusive=number(.5/cos(x)-2*cos(x)),
                         error=number(error) if x else None,
                         stiffness_at_zero_inward=[number(stiffness(x, 0., d)) for d in (0, 1, 2, 3)]))
    path = []
    for u in (-.02, -.01, .01, .02):
        a, b = spheroid(u)
        path.append(dict(log_axis=u, area_ratio=number(a), energy_ratio=number(b),
                         normalized_total_change=number(a+2*b-3)))
    coefficients = [[str(z) for z in row] for row in series()]
    require(coefficients[3][-1] == "-4/35" and path[-1]["normalized_total_change"] < 0,
            "flat marginal downhill path")
    return dict(status="conditional fixed-charge equipotential comparison",
                assumptions=["constant positive surface tension, fixed non-electric pressure difference",
                             "quasistatic exterior electric field, field-free interior, fixed total charge",
                             "flat exterior or round spatial hypersphere with fixed opposite point charge"],
                empirical_reference=None, relative_error=None, physical_prediction=False,
                stiffness_order=[0, 1, 2, 3], caps=rows, flat_spheroid=path,
                coefficient_order=["area ratio", "field energy ratio", "area plus twice field"],
                coefficients_by_power=coefficients, electron_boundary_condition_derived=False)
