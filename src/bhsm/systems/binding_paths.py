"""Sharp work of opening or blocking multiple paths in the saved potential-current strip."""
from math import cos, isfinite, log, pi, tan

import numpy as np

from .gap_metric import require
from .spike_flow import K


def arrangement(ends):
    """Endpoint angles, roots of the slit polynomial and positive tip weights."""
    y = np.asarray(ends, dtype=float)
    require(y.ndim == 1 and len(y) >= 2 and not len(y) % 2 and
            -1 < y[0] and y[-1] < 1 and min(np.diff(y)) > 0, "disjoint interior cuts")
    theta = K*y
    t = np.sin(theta)
    product = np.prod(abs(t[:, None]-t)+np.eye(len(y)), axis=1)
    return theta, t, 1/(np.cos(theta)*product)


def optimum(ends, incident=1.):
    """Monic-at-unit-drive numerator from a trigonometric product at alternating roots."""
    theta, t, _ = arrangement(ends)
    n = len(t)//2
    phases = theta.copy()
    phases[::2] = pi-theta[::2]
    length = sum(theta[1::2]-theta[::2])/K
    coefficient = (-.5)**n*cos(K*length/2)

    def trig(x):
        return np.prod(np.sin((x[:, None]-phases)/2), axis=1)
    return incident*(trig(theta)+trig(pi-theta))/(2*coefficient)


def force(ends, numerator):
    """Derivative for paired tip advances by half a unit at each end of every cut."""
    _, _, weight = arrangement(ends)
    return float(weight@np.square(numerator))


def envelope(count, extent):
    """Unit-drive minimum, slope and stiffness in the total blocked length."""
    require(count >= 1 and int(count) == count and 0. <= extent < 2., "strip geometry")
    x = K*extent/2
    return (-2*log(cos(x))/(count*K), tan(x)/count, K/(2*count*cos(x)**2))


def driven(count, extent, resistance, drop):
    """Source-adjusted work under fixed far potential drop, with passive routes."""
    e, slope, stiff = envelope(count, extent)
    require(isfinite(resistance) and resistance > 0. and isfinite(drop), "finite drive")
    den = 2*resistance+e
    speed = drop/den
    return -drop*speed, speed**2*slope, speed**2*(stiff-2*slope*slope/den)


def critical(count, extent):
    """Baseline resistance at which the fixed-drop tangent stiffness changes sign."""
    e, slope, stiff = envelope(count, extent)
    return slope**2/stiff-e/2


def free_period_work(a, b, period):
    """Work potential at fixed unit incident flux and supplied opposite periods."""
    from .spike_period import response
    trial = response(a, b, period=period)
    return trial["excess_energy"]-period*trial["through"]


def audit(relaxation, sol, spikes):
    # Compare the exact lower envelope against the earlier route splits as stored.
    old = spikes["results"]
    base = old["flow"]["by_gap"]["quarter"]
    a, b = base["a"], base["b"]
    count, L = 2, 2*(b-a)
    e, slope, stiff = envelope(count, L)
    cases = old["period"]["cases"]
    control = relaxation["results"]["spin"]
    broadening = control["fixed_velocity_separated_with_electric"]
    require(control["energy_unit"] == "rH" and broadening > 0 and
            abs(sol.dx@sol.material.P-1) < 1.e-9, "prior unit column and angular ledger")
    work = {name: pi*(row["inner_tip"]+row["outer_tip"])
            for name, row in cases.items()}
    center = old["flow"]["by_gap"]["centered"]
    centered = envelope(2, 2*(center["b"]-center["a"]))
    require(abs(centered[0]-center["excess_energy"]) < 1.e-12 and
            abs(2*centered[1]-pi*(center["inner_tip"]+center["outer_tip"])) < 1.e-12
            and min(work.values()) >= count*slope and base["excess_energy"] > e,
            "saved centered saturation and off-center strict cost")
    examples = {}
    for name, ends in [("pair", [-b, -a, a, b]),
                       ("unequal", [-.9, -.77, -.58, -.23, .31, .58])]:
        _, t, weight = arrangement(ends)
        n = len(t)//2
        length = sum(np.diff(ends)[::2])
        p = optimum(ends)
        residual = np.linalg.norm(np.vander(t, n, increasing=True).T@(weight*p))
        floor = n*envelope(n, length)[1]
        require(residual < 1.e-10 and abs(force(ends, p)-floor) < 1.e-12,
                "extremal current and endpoint work")
        examples[name] = dict(ends=ends, blocked=round(length, 8),
                              derivative_per_simultaneous_width=round(floor, 10))
    t = 1.e-5
    period = cases["period_1"]["period"]
    derivative = (free_period_work(a-t/2, b+t/2, period)-
                  free_period_work(a+t/2, b-t/2, period))/(2*t)
    require(abs(derivative-work["period_1"]) < 1.e-7, "source-subtracted work")
    return dict(status="conditional planar path constraint",
                assumptions=["dimensionless strip, blocked segments with free placement",
                             "stationary potential current with supplied flux or its conjugate drive",
                             "work includes source terms for maintained potentials",
                             "pressure jump is conjugate to total blocked length only in this test",
                             "no conversion from strip work to angular energy is selected"],
                blocked=L, cuts=count, unit_incident_energy_floor=round(e, 10),
                saved_energy_above_floor=round(base["excess_energy"]-e, 10),
                simultaneous_width_slope_floor=round(count*slope, 10),
                saved_width_slopes={name: round(v, 10) for name, v in work.items()},
                minimum_energy_by_count={str(n): round(envelope(n, L)[0], 10)
                                         for n in (1, 2, 3, 4, 8)},
                extremal_examples=examples, derivative_at_fixed_period=round(derivative, 9),
                equilibrium_unit_pressure_jump=round(slope, 10),
                fixed_incident_stiffness=round(stiff, 10),
                critical_background_resistance=round(critical(count, L), 10),
                saved_fixed_velocity_charge_frame_cost=broadening,
                required_converted_slope_squared=round(4*broadening/stiff, 9),
                geometry_to_angular_state_derived=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
