"""Check an independent tangential Einstein equation on saved symmetric scale modes."""
import numpy as np
from numpy.polynomial import Chebyshev, Legendre
from scipy.special import roots_legendre

from .forward_tube import flight, sky
from .gap_metric import require


def profile(coefficients):
    """Convert the saved orthonormal even basis to a polynomial in y."""
    k = 2*np.arange(len(coefficients))
    c = np.zeros(k[-1]+1)
    c[k] = np.sqrt(2*k+1)*np.asarray(coefficients)
    return Legendre(c, domain=[0., 1.])


def at_contact(background, power, u, v):
    """Only the part even in both tangential directions enters this jump."""
    trial, = [p for p in background["populations"] if p["power"] == power]
    require(trial["lower_bound"] > 0, "positive population")
    a = Chebyshev(trial["low_even"], domain=[0., .5])
    b = Chebyshev(background["coefficients"]["second_even"], domain=[0., .5])
    x, y = .5*u*u, .5*v*v
    intensity = a(x)+b(y)
    drive = 4*intensity+2*x*a.deriv()(x)+2*y*b.deriv()(y)
    return intensity, drive, max(a.degree(), b.degree())


def memory(lapse, rate, mu, u, duration, ages):
    """A normalized exponential average of the lapse difference over all prior legs."""
    require(rate > 0, "retarded real growing mode")
    t, w = roots_legendre(ages)
    base = lapse(.5)
    total = np.zeros_like(duration)
    for a, b in zip(t, w, strict=True):
        age = .5*(a+1)*duration
        y = .5*(np.cos(age)+mu*np.sin(age))**2+(u*np.sin(age))**2
        total += b*np.exp(-rate*age)*(lapse(y)-base)
    return .5*rate*duration*total/(-np.expm1(-rate*duration))


def measure(background, case, level, order, ages):
    row = case[level]
    s = background["center"]
    scale = profile(row["scale_coefficients"])
    lapse = profile(row["lapse_coefficients"])
    ratio = s*scale(.5)
    require(abs(ratio-row["contact_per_parent"]) < 1.e-9, "same moving surface")
    target = -6*background["w"]*ratio
    mu, u, v, w = sky(order)
    intensity, drive, degree = at_contact(background, case["power"], u, v)
    require(2*order-1 >= 4*(degree+1), "polynomial angular moments resolved")
    moment = (u*u-v*v)*drive
    resting = -4*np.sum(w*(u*u-v*v)*intensity)
    static_error = abs(resting+2*background["w"])
    duration = flight(.5, mu, u, v)[1][0]
    average = memory(lapse, row["growth"], mu, u, duration, ages)
    supplied = -4*np.sum(w*moment*average)
    # Cauchy-Schwarz over the inner hemisphere, whose normalized mass is one half.
    sensitivity = np.sqrt(8*np.sum(w*moment**2))
    lapse_bound = np.sum(abs(lapse.coef[1:]))+abs(lapse(.5)-lapse.coef[0])
    limit = sensitivity*lapse_bound
    require(static_error < 1.e-9 and abs(supplied) <= limit+1.e-12,
            "stationary anisotropy and return bound")
    return dict(growth=row["growth"], contact_per_parent=ratio, target=target, supplied=supplied,
                difference=supplied-target, signed_fraction=supplied/target,
                static_error=static_error, sensitivity=sensitivity,
                minimum_lapse_variation=abs(target)/sensitivity, lapse_bound=lapse_bound,
                maximum_response=limit, bound_fraction=limit/abs(target))


def audit(joint_equilibrium):
    """Read both saved projection orders without fitting or solving any state anew."""
    results = joint_equilibrium["results"]
    backgrounds = {b["load"]: b for b in results["stationary"]["cases"]}
    cases = []
    for case in results["scale"]["cases"]:
        background = backgrounds[case["load"]]
        base = measure(background, case, "base", 56, 32)
        coarse = measure(background, case, "refined", 56, 32)
        fine = measure(background, case, "refined", 88, 48)
        change = abs(fine["supplied"]-coarse["supplied"])
        require(change < 1.e-8, "convergence of reflected pressure")
        cases.append(dict(load=case["load"], power=case["power"], base=base, refined=fine,
                          quadrature_change=change,
                          profile_change=abs(fine["supplied"]-base["supplied"]),
                          excluded_by_bound=bool(max(fine["bound_fraction"], base["bound_fraction"]) < 1)))
    expected = {(b["load"], p) for b in backgrounds.values() for p in b["positive"]}
    require(expected == {(c["load"], c["power"]) for c in cases} and len(cases) == len(expected),
            "same stationary populations")
    return dict(status="necessary tangential pressure jump for the saved scalar scale modes",
                assumptions=["continuous charged bulk and fixed neutral tension",
                             "symmetric scale motion on a conformal sphere with zero shift",
                             "resting specular interface and retarded linear ray response"],
                cases=cases, quadratures=[[56, 32], [88, 48]],
                normalization="unit fractional change in cube root of proper volume",
                all_saved_modes_excluded=all(c["excluded_by_bound"] for c in cases),
                full_gravity_solved=False, stability_proved=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
