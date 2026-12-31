"""Exterior energy return for the saved wave operator in the differential."""
from fractions import Fraction
from math import comb, factorial, pi, sqrt

import numpy as np
from scipy.special import roots_legendre

from . import axial_response, return_contact, support_formation
from .gap_metric import require

L = 3*pi/8
UNIT = 1 << 48


class Bounds:
    """Fixed-point rational intervals with outward rounding."""

    def __init__(self, low, high=None):
        self.low = low
        self.high = low if high is None else high

    def __neg__(self):
        return Bounds(-self.high, -self.low)

    def __add__(self, b):
        b = b if isinstance(b, Bounds) else Bounds(b*UNIT)
        return Bounds(self.low+b.low, self.high+b.high)

    __radd__ = __add__

    def __sub__(self, b):
        return self+(-b)

    def __mul__(self, b):
        b = b if isinstance(b, Bounds) else Bounds(b*UNIT)
        nums = [x*y for x in (self.low, self.high) for y in (b.low, b.high)]
        return Bounds(min(nums)//UNIT, -(-max(nums)//UNIT))

    __rmul__ = __mul__

    def reciprocal(self):
        require(self.low > 0, "positive divisor")
        return Bounds(UNIT**2//self.high, -(-UNIT**2//self.low))


def series(r, k, factor=1, derivative=False):
    """Alternating expansions in r=y², ending with a bounded remainder."""
    result = Bounds(0)
    for n in range(12, int(derivative)-1, -1):
        num = (-1)**n * factor**(2*n+k) * (2*n if derivative else 1) * UNIT
        den = factorial(2*n+k)
        term = Bounds(num//den, -(-num//den))
        if n == 12:
            term = Bounds(0, term.high)
        result = result*r+term
    return result


def weighted_derivative(y):
    """Enclose (y²W)'/y without forming a singular expression."""
    r = y*y
    u, v, t = series(r, 1), series(r, 0), series(r, 3, 2)
    du, dt = series(r, 1, derivative=True), series(r, 3, 2, True)
    inv_pi = Bounds(113*UNIT//355, -(-106*UNIT//333))
    f = 1+(-r*y*t*inv_pi)
    df = -4*y*u*u*inv_pi
    q = t*(1+f)
    dq = dt*(1+f)+t*df
    h, w = u.reciprocal(), q.reciprocal()
    dw = -w*w*dq
    half = Bounds(UNIT//2)
    return (-15*half*h*h*h*du-half
            +12*((df*u*v+f*du*v-f*u*u)*w+f*u*v*dw)
            -32*u*u*u*w*(2*du*w+u*dw))


def certificate(count=128):
    """Potential and a positive polynomial test for the exterior wave floor."""
    length = 59*UNIT
    den = 50*count
    vals = [weighted_derivative(Bounds(length*i//den, -(-length*(i+1)//den)))
            for i in range(count)]
    lo, hi = min(v.low for v in vals), max(v.high for v in vals)
    require(-5*UNIT < lo < hi < 0, "exterior multiplier sign")
    coeff = [Fraction(1)]
    for k in range(1, 8):
        coeff.append(-32*coeff[-1]/(k*(10+4*k)))
    bern = [sum(coeff[i]*Fraction(comb(k, i), comb(7, i)) for i in range(k+1))
            for k in range(8)]
    require(min(bern) > Fraction(8, 1000) and coeff[-1] < 0, "positive test")
    return lo/UNIT, hi/UNIT, 32/L**2-2.5


def required(T, energy):
    """Mean squared derivative pressure without forcing, and drive to hide it."""
    require(T > 2*L and energy > 0, "full exterior traversal and positive energy")
    radius = np.hypot(T-L, L)
    ratio = sqrt(1+(T-2*L)/radius)-1
    return (1/L-2/T)*energy, ratio*sqrt(2*energy)/T


def forcing(branch, order=128):
    """L² norms of the two saved spatial sources restricted to the outer cap."""
    c = branch.caps
    t, weights = roots_legendre(order)
    y = L*(t+1)/2
    tail = (2*y-np.sin(2*y))/pi
    measure = L/2*weights*tail*(2-tail)*np.sin(y)
    k, change = return_contact.harmonics(c)
    modes = np.cos(np.outer(pi/2-y, k))@change
    source = modes@np.column_stack([c.g, c.h])
    return branch.ratio*np.sqrt(measure@(source**2))


def audit(support, parent, mixed, path, coupled):
    """Reconstruct only the stationary coefficients, with no disturbed histories."""
    lo, hi, floor = certificate()
    c, r, initial, _ = axial_response.inputs(parent, mixed, path, coupled)
    branch = support_formation.form(c, r, initial)
    old = support["results"]["formation"]["formed"]
    require(abs(old["radius_ratio"]-branch.ratio) < 1.e-9 and
            abs(old["omega"]-branch.omega) < 1.e-9, "same stationary inputs")
    harmonic = 2*branch.omega*branch.ratio
    require(harmonic < 4.465 and floor > 20.55 > 4.465**2, "exterior spectrum")
    coeff = forcing(branch)
    require(np.max(abs(coeff-forcing(branch, 192))) < 1.e-10, "source norm refinement")
    state = return_contact.unpack(branch.state)[0]
    current = np.linalg.norm(return_contact.mi.expect(state, return_contact.mi.Q))
    budget = max(support["results"]["joint"]["disturbance_budgets"])
    cases = {}
    for trips in (1, 2):
        mean, drive = required(trips*pi, budget)
        require(mean > 0 and drive > .24*current*coeff[0], "nonzero boundary or forcing")
        cases[str(trips)] = dict(
            unforced_mean_residual_pressure_floor=round(mean, 11),
            mean_drive_if_no_derivative_mismatch=round(drive, 11),
            mean_common_current_change_if_sole_drive=round(drive/coeff[0], 9),
            common_change_over_reference=round(drive/(coeff[0]*current), 8))
    return dict(
        status="conditional continuum exterior inequality with projected source calibration",
        assumptions=["fixed weighted radial operator from the cut at pi/8 to the regular pole",
                     "zero difference at the cut relative to a single recovered orbit",
                     "energy is the positive norm of wave differences, not signed work",
                     "current conversion assumes the saved projected common source alone"],
        potential_derivative_enclosure=[np.floor(lo*1.e6)/1.e6, np.ceil(hi*1.e6)/1.e6],
        squared_frequency_above=20.55, twice_rotation_parent_clock=round(harmonic, 9),
        cut_return_time_in_parent_trips=.75,
        common_and_neutral_force_norms=coeff.round(10).tolist(),
        reference_current=round(float(current), 10), trial_energy_rH=budget,
        trips=cases, permanent_loss_established=False, recovery_established=False,
        physical_prediction=False, empirical_reference=None, relative_error=None)
