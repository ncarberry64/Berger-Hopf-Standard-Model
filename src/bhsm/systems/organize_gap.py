"""Open Maxwell strip and static controls from the saved gap solution."""
from math import pi, sin, sqrt

import numpy as np

from .gap_metric import require


K = pi / 2


def cut_gram(a, b, top):
    """Gram matrix of Neumann modes 0..top restricted to a <= |y| <= b."""
    require(0 < a < b < 1 and isinstance(top, int) and top >= 0, "open cuts and mode")
    n = np.arange(top + 1)

    def integral(m):
        # Integrate cos(m k (y+1)) over both cuts, including m=0.
        return sum(sign * t * np.sinc(m * t / 2)
                   for t, sign in ((1-b, -1), (1-a, 1), (1+a, -1), (1+b, 1)))

    gram = (integral(n[:, None] - n) + integral(n[:, None] + n)) / 2
    gram[0] /= sqrt(2)
    gram[:, 0] /= sqrt(2)
    return gram


def threshold(a, b, top):
    """Trace lower bounds at omega=top*pi/2. No truncation of the wave tail."""
    gap = float(1 - np.linalg.eigvalsh(cut_gram(a, b, top))[-1])
    require(0 < gap < 1, "resolved gap in trace concentration")
    bound = K * sqrt(2 * top + 1) * gap / sqrt(1 + (K * (top + 1))**2)
    return dict(mode=top, tail_norm_fraction=round(gap, 10),
                trace_bound=round(bound, 10))


def _costs(p):
    """Compare loss of net flow with cancellation of the tip-work derivative."""
    a, b, c = p["a"], p["b"], p["C"]
    A, B = sin(K * a)**2, sin(K * b)**2
    I, J = p["gap_integral"], p["side_integral"]
    q = p["through"]
    require(0 < A < c < B < 1 and 0 < q < 2 and J > 0 and I > 0
            and p["period"] == 0 and abs(J / I - p["dperiod_dthrough"]) < 1.e-12,
            "passive separated routes")
    ratio = (A * (1 - A) / (B * (1 - B)))**.25
    delta = (A + ratio * B) / (1 + ratio) - c
    return dict(stop_through=J * q**2 / (2 * I),
                stop_around=J * (2 - q)**2 / (2 * I),
                zero_slope_period=2 * J * delta, zero_slope_through=q + 2 * I * delta,
                zero_slope_cost=2 * I * J * delta**2)


def audit(spikes):
    """Use saved integrals. No field solve, eigenmode selection or trace fit."""
    data = spikes["results"]
    p = data["period"]["cases"]["passive"]
    base = data["flow"]["by_gap"]["quarter"]
    require(p["a"] == .25 and p["b"] == .625
            and all(abs(p[name] - base[name]) < 1.e-12
                    for name in ("a", "b", "C", "through", "excess_energy")),
            "saved quarter gap")
    costs = _costs(p)
    require(0 < costs["zero_slope_cost"] < costs["stop_through"] < costs["stop_around"]
            and 0 < costs["zero_slope_through"] < p["through"], "distinct static controls")
    return dict(
        status="conditional open strip theorem and numerical checks",
        assumptions=["Fixed impermeable cuts, open strip, unit sustained incident field",
                     "Single-valued Maxwell polarization for local wave decay",
                     "Static costs compare divergence-free fields at fixed far flux",
                     "Mirrored translation keeps both lengths fixed"],
        a=p["a"], b=p["b"], steady_through=p["through"],
        threshold_checks=[threshold(p["a"], p["b"], n) for n in (0, 1, 2, 4, 8)],
        extra_energy_and_tip_balance={k: round(v, 12) for k, v in costs.items()},
        local_field_energy_norm_recovers=True, centered_global_static_minimum=True,
        arbitrary_circulation_erased=False, free_boundary_recovery_established=False,
        physical_prediction=False, empirical_reference=None, relative_error=None,
    )
