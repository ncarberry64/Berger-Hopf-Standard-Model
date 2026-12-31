"""Two distinct scale equations, with integrated energy and trace in 1/R_i."""
from dataclasses import dataclass
from fractions import Fraction as Q
from math import pi

from .gap_metric import require

# X_eta = 7/J^2 on a round seven-dimensional join with J=2R.
FOLD = 22528/(3150*pi*pi)
VAC = 15*5**(1/3)/8
A = 21-3.5*FOLD
B = 2401*FOLD/8


def cap_volume(j):
    return pi**4*j**7/6


def rotation(j):
    """Mean FR energy density for one reflected half with J_H squared = 1/4."""
    return 1/(8*cap_volume(j)**2*FOLD*(1+343/j**6))


def turning_test(record):
    """A lower supporting line in x=1/J^2. Use coarse rational input intervals."""
    row = record["self_similar_reduction"]
    lo, hi = Q("2.02327"), Q("2.02328")
    require(lo < Q(str(row["initial_radius"])) < hi and
            Q(".0191428") <= Q(str(row["initial_G"])) < Q(".0191429")
            and row["initial_trace_rate"] < 0, "archived contracting slice")
    # Bounds on pi, its fold factor, and the cube root in VAC.
    fl, fu = 22528/(3150*Q("3.141593")**2), 22528/(3150*Q("3.141592")**2)
    require(Q(".7246") < fl < fu < Q(".7247")
            and (Q("3.206")*8/15)**3 < 5 < (Q("3.20621")*8/15)**3,
            "round coefficients")
    require(Q("18.463") < 21-Q("3.5")*fu < 21-Q("3.5")*fl < Q("18.464")
            and Q("217.46") < 2401*fl/8 < 2401*fu/8 < Q("217.51")
            and 1/(8*(3**4*lo**7/6)**2*fl) < Q(".000001"), "coarse envelope")
    t = (21*Q(".0191428")-Q("3.20621")+Q("18.463")/hi**2
         -Q("217.51")/lo**8-Q(".000001"))*lo**14
    require(t > 17900, "shear coefficient")
    x = Q(".2093")
    intercept = Q("3.206")-3*Q("217.46")*x**4-6*17900*x**7
    slope = -Q("18.464")+4*Q("217.46")*x**3+7*17900*x**6
    require(intercept > Q(".064") and slope > Q(".044"), "positive tangent")
    return {"scope": "one-scale mean using analytic carrier and archived initial constraint",
            "shear_coefficient_above": 17900, "tangent_point_inverse_J_squared": str(x),
            "lower_line_for_21G_intercept": str(intercept),
            "lower_line_for_21G_slope": str(slope),
            "mean_G_above": str(Q(".064")/21),
            "turn_with_nonnegative_added_energy": False, "physical_prediction": False}


@dataclass(frozen=True)
class Join:
    """Averaged v15.47 control with a single added total over both reflected caps."""
    initial: float
    shear: float
    source_weight: float = 1.

    @classmethod
    def saved(cls, record):
        row = record["self_similar_reduction"]
        j = row["initial_radius"]
        t = j**14*(21*row["initial_G"]-VAC+A/j**2-B/j**8-rotation(j))
        require(t > 17900, "residual shear")
        return cls(j/2, t)

    def mean(self, r):
        """Return G and dG/dlog R before attaching charged and scalar energy."""
        j = 2*self.initial*r
        x = j**-2
        rot = rotation(j)
        t = self.shear*x**7
        f = 343*x**3
        g = VAC-A*x+B*x**4+t+rot
        dg = 2*A*x-8*B*x**4-14*t+rot*(-14+6*f/(1+f))
        return g/21, dg/21

    def rates(self, r, energy, trace):
        """u^2 and u' in conformal time. u = dlog R/dtau = dR/dt."""
        g, dg = self.mean(r)
        radius = self.initial*r
        c = self.source_weight/(42*cap_volume(2*radius)*self.initial)
        return (radius**2*(g+c*energy),
                radius**2*(g+dg/2-c*(5*energy+trace)/2))

    def static_deficit(self, r, energy, trace):
        """Signed extra source pair required for both zero speed and zero acceleration."""
        g, dg = self.mean(r)
        unit = 42*cap_volume(2*self.initial*r)*self.initial/self.source_weight
        return -g*unit-energy, (7*g+dg)*unit-trace


@dataclass(frozen=True)
class Round:
    """Independent closed four-dimensional Einstein comparison without Lambda."""
    strength: float

    def rates(self, r, energy, trace):
        c = self.strength/r
        return c*energy-1, -c*(energy+trace)/2
