"""A first angular Gauss test on a moving Hopf tube. No orbit evolution."""
import numpy as np
from numpy.polynomial.legendre import legint, legval
from scipy.special import hyp2f1

from .gap_metric import require
from .organize_flow import number
from .parent_stationary_energy import model


def weight(y):
    """Regular harmonic u(y) exp(-i phi) and u'(y), with u(1)=1."""
    y = np.asarray(y)
    require(np.all((0 < y) & (y <= 1)), "regular Hopf interval")
    u = hyp2f1(-.5, .5, 1., 1-y)/np.sqrt(y)
    du = .25*hyp2f1(.5, 1.5, 2., 1-y)/np.sqrt(y)-.5*u/y
    return u, du


def boundary(a, ey, ephi, speed=0., byphi=0.):
    """Electric covector and magnetic two-form modes at the moving cut.

    Returns lambda times the weighted charge mode minus i times the time
    derivative of the interior magnetic moment W. See identity_exterior.md.
    """
    require(0 < a < 1, "interior cut")
    u, du = weight(a)
    return -4*a*(1-a)*(u*ey+1j*du*(ephi-speed*byphi))


def limits(a, q, norm, half_angle):
    """Any rearrangement of two nonnegative occupations with this norm and net cut."""
    require(0 < a < 1 and 0 < q <= norm and 0 <= half_angle < np.pi/2, "angular comparison")
    u, du = weight(a)
    c = np.cos(half_angle)
    A = 4*a*(1-a)
    lower = max(0., norm*c-u*(norm-q))
    # Cauchy in the orthonormal frame, counting both conjugate modes.
    rms = np.sqrt(2)*lower/np.sqrt(A*u*u+A*A*a*du*du)
    return dict(cut=number(a), charge=number(q), weight=number(u),
                full_arc_lower=number(lower),
                longitudinal_first_rms_over_coupling_lower=number(rms),
                null_arc_fraction_upper=number(min(1., u*(2-q/norm)/(u+c))),
                full_arc_null_min_compensation_ratio=number(c/u),
                available_compensation_ratio_upper=number(1-q/norm))


def _measure(layer, state):
    """Read only the charge and normalization coefficients needed by the test."""
    s = np.asarray(state[:layer.size])
    r = layer.r
    re, im, _, _ = r.unpack(s)
    norm = re@re+im@im
    j = r.scalar
    c = np.zeros(max(j)+1)
    c[j] = np.sqrt(2*j+1)*layer.sources(s)[0]
    integral = legint(c)
    cuts = np.array([.4, .5, .6])
    q = .5*(legval(1., integral)-legval(2*cuts-1., integral))
    z = re+1j*im
    require(abs(q[1]-(norm-2*np.vdot(z, r.mass@z).real)) < 1.e-9, "charge normalization")
    return dict(norm=number(norm), tubes=[limits(a, x, norm, np.pi/3) for a, x in zip(cuts, q)])


def audit(electron, archives):
    """Conditional signal required of a single patch vs the exact sector zero."""
    rows = {}
    for turn in (1174, 1430):
        archive = archives[turn]
        e = archive["trials"]["e"]
        m = e["model"]
        require((m["winding"], m["radial_order"], m["degree"]) == (5, 10, 7), "optical chart")
        layer = model(electron, m["mu"]).layer
        cases = {"e": e, **archive["comparisons"]}
        require(set(cases) == {"e", "ray_minus", "ray_plus", "total_minus", "total_plus"},
                "five occupied histories")
        rows[str(turn)] = {}
        for name, case in cases.items():
            require(case["turns"] == turn and case["model"] == m, "same optical cut")
            rows[str(turn)][name] = _measure(layer, case["state"])
    return dict(status="conditional", assumptions=[
        "Round reference optical metric, Gauss normalization, no singular charge at cut",
        "Longitudinal electric traces or full fields with magnetic storage accounted for",
        "Comparison preserves both global occupation norms and one net tube charge at a time",
        "Arc fraction is relative to the dominant occupation inside that tube"],
        half_angle_degrees=60, inherited_first_mode_by_symmetry=0, cases=rows,
        empirical_reference=None, relative_error=None, physical_prediction=False,
        encapsulation_proved=False)
