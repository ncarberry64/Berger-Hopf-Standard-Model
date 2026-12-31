"""Finite-branch estimates for the whole scalar source F'(x), including x=0."""
from math import hypot, sqrt

import numpy as np

from .gap_metric import require
from . import parent_stationary_energy as parent
from .exchange_levels import Levels

LIMIT = 1.501


def derivative_bounds(saved):
    """Use the previous optical contraction with a sharper bound on the mass forcing."""
    require(saved["branch"]["potential_norm_upper"] <= .12
            and saved["branch"]["free_gap_lower"] >= .977
            and saved["branch"]["max_mass_times_radius"] >= LIMIT, "same eigenbranch")
    require(hypot(6.5, LIMIT) < 6.672, "free energy")
    width, gap, low, high = .12, .737, 6.38, 6.8
    feedback = .525+2*.072**2/(1-.018)
    forced = (1+2*width/gap)/(2*low)
    ray = forced/(1-feedback/gap)
    op = feedback*ray
    mass = (LIMIT+width)/low
    curvature = 4*((1-mass**2)/(2*high)-2*width/(gap*2*low)-forced*op)
    # T=omega-H22 has no free positive level below 7.5. Its nearest pole
    # stays at least .587 away after both the shift and the level motion.
    require(7.5-6.672-2*width > .587, "second block")
    other = .587
    response = (1+2*width/other)/(2*low-LIMIT**2/other)
    slope = 4*(2*ray*response+response**2*(mass+2*op))
    require(curvature > .088 and slope < .55, "uniform curvature and slope")
    return dict(gap=gap, feedback_upper=.536, free_forcing_upper=.104,
                column_derivative_upper=.381, potential_derivative_upper=.204,
                curvature_lower=.088, second_gap_lower=other,
                divided_source_lipschitz=.55)


class Source:
    """Hold the geometry fixed. Vary the mass only in the exchange blocks."""

    def __init__(self, electron):
        self.response = parent.model(electron, 0.)
        self.layer = l = self.response.layer
        self.levels = Levels(l)
        self.m = l.r.a.m
        self.index = int(sum(self.levels.e < 6.5))

    def solve(self, x):
        """Return F'(x)/x without division by a small mass."""
        require(0 <= x <= LIMIT, "mass interval")
        l, n, r = self.layer, self.m, self.layer.r
        c = np.zeros(2*n)
        c[0], c[n] = 1., x/(hypot(6.5, x)+6.5)
        c /= np.linalg.norm(c)
        seed, p = c.copy(), np.zeros(r.a.field_order)
        base = r.base.copy()
        base[:n, n:] = base[n:, :n] = x*np.eye(n)
        for _ in range(25):
            state = np.r_[c, 0*c, p, 0*p]
            src, a, b, d = parent.inputs(self.response, state)
            h = base+parent.matrix(self.response, self.levels, state)
            e, v = np.linalg.eigh(h)
            col = v[:, self.index]*np.sign(v[0, self.index])
            drive = l.operators(p, *src[:2], (a-b)/l.unit)[1]
            back = self.response.stress.evaluate(state, d)[1][-len(p):]
            new_p = (drive+back)/r.omega2
            distance = max(np.linalg.norm(c-col), np.linalg.norm((new_p-p)*np.sqrt(r.omega2/r.a.lam)))
            if distance < 1.e-12:
                require(1-(col@seed)**2 < .15**2 and p@(r.omega2*p) < .09**2*r.a.lam,
                        "local solution")
                inv = np.linalg.solve(e[self.index]*np.eye(n)-h[n:, n:], col[:n])
                value = 4*col[:n]@inv
                require(abs(x*value-4*col[:n]@col[n:]) < 1.e-11, "force quotient")
                return value
            c, p = col, new_p
        raise ValueError("stationary return did not converge")


def range_on(source, start, stop, count):
    """Cover the specified interval by equal cells centered on new solves."""
    step = (stop-start)/count
    values = [source.solve(start+(j+.5)*step) for j in range(count)]
    pad = .55*step/2+1.e-8
    return dict(domain=[start, stop], cells=count, midpoint_min=float(min(values)),
                midpoint_max=float(max(values)), slope_and_numeric_margin=pad,
                lower=float(min(values)-pad), upper=float(max(values)+pad))


def audit(electron, stationary):
    bounds = derivative_bounds(stationary)
    solver = Source(electron)
    light = range_on(solver, 0., .1, 256)
    rest = range_on(solver, .1, LIMIT, 1024)
    require(light["lower"] > .3078 and light["upper"] < .30815
            and rest["lower"] > .2996 and rest["upper"] < .3085, "source bounds")
    return dict(status="finite stationary branch, numerical matrix assumptions",
                assumptions=["fixed optical radius, winding five and common layer",
                             "saved finite stationary contraction bounds",
                             "midpoint error allowance 1e-8, no directed matrix rounding"],
                derivative_bounds=bounds, light=light, rest=rest,
                full_bounds=[.2996, .3085], light_bounds=[.3078, .30815],
                interval_certified=False, empirical_reference=None, relative_error=None,
                physical_prediction=False)
