"""Two independent routes in the same planar slit comparison as spike_flow."""
from math import isfinite, pi, sin

import numpy as np

from .gap_metric import require
from .spike_flow import K, _gauss, solve


def response(a, b, *, period=None, through=None, points=64):
    """Opposite circulation on the two screens, with unit far drive."""
    require(0 < a < b < 1 and (period is None) != (through is None),
            "two separate screens and one closure datum")
    zero = solve(a, b, points=points)
    A, B = sin(K*a)**2, sin(K*b)**2
    t, w = _gauss(points)
    s = np.sin(K*t)**2
    gap = float(w@(1/np.sqrt((1-A*s)*(B-A*s))))
    flank = A+(B-A)*s
    side = float(w@(1/np.sqrt(flank*(1-flank))))
    inverse = side/gap
    if period is None:
        period = inverse*(through-zero["through"])
    require(isfinite(period), "finite period")
    c = zero["C"]+period/(2*side)
    flux = zero["through"]+period/inverse
    extra = period**2/(2*inverse)
    return dict(a=a, b=b, C=c, period=period, through=flux, around=2-flux,
                gap_integral=gap, side_integral=side, dperiod_dthrough=inverse,
                excess_energy=zero["excess_energy"]+extra, circulation_cost=extra,
                inner_tip=(c-A)**2/((B-A)*K*sin(2*K*a)),
                outer_tip=(c-B)**2/((B-A)*K*sin(2*K*b)))


def difference(row, step=1.e-5):
    """Compare virtual work with tip strength at fixed signed throughflow."""
    q, a, b = row["through"], row["a"], row["b"]

    def energy(u, v, flux):
        return response(u, v, through=flux)["excess_energy"]

    def derivative(i, j, k):
        def value(t):
            return energy(a+i*t, b+j*t, q+k*t)
        return (value(step)-value(-step))/(2*step)

    error = (derivative(1, 0, 0)+2*pi*row["inner_tip"],
             derivative(0, 1, 0)-2*pi*row["outer_tip"],
             derivative(0, 0, 1)-row["period"])
    return max(map(abs, error))


def audit(flow):
    base = flow["by_gap"]["quarter"]
    a, b, c = base["a"], base["b"], base["C"]
    zero = response(a, b, period=0.)
    side = zero["side_integral"]
    cases = {"passive": zero, "balanced_net_gap": response(a, b, through=0.)}
    for name, endpoint in (("inner", a), ("outer", b)):
        cases[name+"_regular"] = response(
            a, b, period=2*side*(sin(K*endpoint)**2-c))
    # Equal increments of opposite orientation have equal excess cost.
    for sign in (-1, 1):
        cases["period_"+str(sign)] = response(a, b, period=float(sign))
    error = max(difference(row) for row in cases.values())
    require(error < 2.e-7 and abs(zero["through"]-base["through"]) < 1.e-12,
            "route energy and period")
    require(cases["inner_regular"]["inner_tip"] < 1.e-25
            and cases["outer_regular"]["outer_tip"] < 1.e-25,
            "one regular tip pair at a time")
    return dict(scope="conditional harmonic circulation on two separated sharp screens",
                assumptions=["unit far current, both walls impermeable",
                             "opposite supplied periods, no local vorticity",
                             "fixed signed gap flux for shape derivatives"],
                cases=cases, max_virtual_work_error=error, step=1.e-5,
                simultaneous_cancellation_possible=False, period_physically_selected=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
