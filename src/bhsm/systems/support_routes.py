"""Signed angular moment and stress transport on a shifted pair of sharp screens.

The route moment measures the conserved strip current after subtracting the
incident flow. Conversion to an angular momentum of the parent is unspecified.
"""
import numpy as np
from scipy.special import roots_legendre

from .gap_metric import require

K = np.pi/2


def rule(order):
    x, w = roots_legendre(order)
    return np.sin(K*(x+1)/2)**2, w/2


def coefficients(a=.25, b=.625, order=64):
    """Same-sense periods on a mirror pair. Unit real amplitude H."""
    require(0 < a < b < 1, "separate screens")
    u, w = rule(order)
    lo, hi = np.sin(K*np.array([a, b]))**2
    s = lo+(hi-lo)*u
    y = np.arcsin(np.sqrt(s))/K
    side = w/np.sqrt(1-s)
    flank = w@(1/np.sqrt(hi-lo+(1-hi)*u))
    moment = 4*side@(1-y*y)
    energy = 2*side.sum()*flank
    return dict(moment=moment, energy=energy, mobility=moment**2/(2*energy),
                each_period=2*side.sum(), upper_change=-flank, lower_change=flank)


def _passive(h, a, b, order):
    """Solve the two period equations with the endpoint roots removed."""
    require(0 < a < b < 1 and abs(h.real)+b < 1, "open routes")
    u, w = rule(order)
    ends = np.array([-b, -a, a, b])+h
    t = np.sin(K*ends)
    slits = []
    for i in (0, 2):
        v = t[i]+(t[i+1]-t[i])*u
        weight = 2*w/np.sqrt((1-v*v)*(v-t[2-i])*(v-t[3-i]))
        slits.append((v, weight))
    p, c = np.linalg.solve([[w@v, w.sum()] for v, w in slits],
                           [-w@(v*v) for v, w in slits])
    moments = []
    for sign, (v, weight) in zip((1, -1), slits):
        y = np.arcsin(v)/K
        moments.append(2*sign*weight@((1-y*y)*(v*v+p*v+c)))
    # End stress factors with analytic signs, including for complex-step checks.
    tips = []
    for i, x in enumerate(t):
        denominator = np.prod([x-t[j] for j in range(4) if j != i])
        tips.append((x*x+p*x+c)**2/(K*np.cos(K*ends[i])*denominator))
    return t, p, c, np.array(moments), np.pi*sum(tips)


def susceptibility(a=.25, b=.625, order=64):
    """Small translation. Differentiate the moment and the tip force."""
    step = 1.e-20
    _, _, _, moments, force = _passive(1j*step, a, b, order)
    slope = moments.imag.sum()/step
    curvature = force.imag/step
    require(curvature > 0, "positive translation stiffness required for mobility")
    return dict(slope=slope, curvature=curvature, mobility=slope**2/curvature)


def _opening(roots, p, c, i, order):
    """Signed current across one opening indexed from bottom to top."""
    points = np.r_[-1., roots, 1.]
    u, w = rule(order)
    k = 2*i
    t = points[k]+(points[k+1]-points[k])*u
    outside = np.delete(points, [k, k+1])
    return (-1)**i*2*w@((t*t+p*t+c)/np.sqrt(np.prod(t[:, None]-outside, axis=1)))


def _walls(roots, p, c, order, start=0.):
    """Quadratic energy from the upper-wall drop and torque from both walls."""
    node, weight = roots_legendre(max(order, 128))
    # r=exp(-K*x) makes the infinite wall a finite interval.
    r = (1+node)*np.exp(-K*start)/2
    x = -np.log(r)/K
    # Integrate the torque on a separate x interval to avoid a log endpoint.
    def field(t):
        return (t*t+p*t+c)/np.sqrt(np.prod(t[:, None]-roots, axis=1))

    upper = field(np.cosh(K*x))
    excess = 2*(weight@((upper-1)/(1+node)))/K
    x = start+12*(node+1)
    t = np.cosh(K*x)
    torque = 6*weight@(x*(field(t)**2-field(-t)**2))
    return excess, torque


def displaced(h, a=.25, b=.625, order=64):
    """Translate both cuts by h. Hold gap, lengths, walls and drive fixed."""
    t, p, c, moments, derivative = _passive(h, a, b, order)
    energy, torque = _walls(t, p, c, order)
    lower, through, upper = [_opening(t, p, c, i, order) for i in range(3)]
    return dict(offset=h, linear=p, constant=c, moment=moments.sum(), energy=energy,
                derivative=derivative, torque=torque, lower=lower, through=through, upper=upper)


def two_layers(axial, mobility):
    """Necessary conversion at distinct depth weights in a two-layer test."""
    m, a, v, _ = axial["results"]["geometry"]["shift"]["test_moment_gradient_variance_and_bound"]
    joint = axial["results"]["joint"]
    d = 4*a+2*v
    rows = []
    for energy in joint["disturbance_budgets"]:
        g = (m*m/energy-d)/2
        require(g > 0., "positive route response required")
        rows.append(dict(budget=energy, minimum_mobility=g,
                         minimum_scaled_conversion=np.sqrt(2*g/mobility),
                         threshold_fraction=2*g/(2*g+d),
                         threshold_opposing_moment=2*g*m/(2*g+d)))
    return rows


def audit(axial, spikes):
    base = spikes["results"]["flow"]["by_gap"]["quarter"]
    a, b = base["a"], base["b"]
    centered, right, left = [displaced(h, a, b) for h in (0., .125, -.125)]
    require(abs(centered["moment"]) < 1.e-12 and abs(centered["constant"]+base["C"]) < 1.e-12
            and abs(centered["through"]-base["through"]) < 1.e-12
            and abs(centered["energy"]-base["excess_energy"]) < 1.e-12, "same centered flow")
    require(abs(right["through"]-left["through"]) < 1.e-12 and
            abs(right["moment"]+left["moment"]) < 1.e-12 and
            abs(right["torque"]+left["torque"]) < 1.e-12 and
            abs(sum(right[k] for k in ("through", "upper", "lower"))-2.) < 1.e-12,
            "offset controls")
    require(right["moment"] > .06 and right["energy"] > centered["energy"]
            and right["derivative"] > 0 and right["torque"] < -.02, "unequal bypasses")
    free = coefficients(a, b)
    shift = susceptibility(a, b)
    require(shift["slope"] > .48 and shift["curvature"] > .046, "small offsets")

    def clean(data):
        return {key: round(float(value), 11) for key, value in data.items()}

    return dict(scope="stationary strip current on the spacetime side, angular conversion test",
                assumptions=["unit prescribed far drive, no normal flow on cut faces",
                             "two fixed-length cuts with a common displacement",
                             "separate circulation test with supplied equal periods"],
                quarter_gap=a, outer_end=b, mirror_current_moment=0,
                positive_offset=clean(right), negative_offset=clean(left),
                added_strip_energy=round(float(right["energy"]-centered["energy"]), 11),
                translation=clean(shift), same_period=clean(free),
                two_layers={name: [clean(item) for item in two_layers(axial, row["mobility"])]
                            for name, row in (("period", free), ("linear_translation", shift))},
                calibration_known=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
