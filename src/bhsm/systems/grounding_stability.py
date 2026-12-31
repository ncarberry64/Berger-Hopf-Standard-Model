"""Force, storage and memory tests on the central reflecting tube's first modes."""
from math import cosh, exp, expm1, isclose, isfinite, sqrt

import numpy as np

from .forward_tube import flight, sky
from .gap_metric import require


def kick(rate, time, speed):
    """Unique single change in speed that cancels the growing projection."""
    require(rate > 0 and time >= 0, "positive growth and causal intervention")
    dv = -2*exp(rate*time)/rate
    return dv, dv*(speed+dv/2)


def joint_jump(rate, time, position):
    """Independent simultaneous access to speed and the full in-flight sky."""
    scale = exp(rate*time)
    gap = 2*scale*(position-cosh(rate*time))
    require(gap >= -1.e-6, "free growth lower bound")
    return dict(position=position, position_floor=cosh(rate*time),
                minimum_norm=sqrt(2)*scale, work_at_minimum_norm=1+gap,
                minimum_net_work=1., norm_at_minimum_work=sqrt(2*(scale**2+gap)))


def peak(rate, delay, duration, balanced=False):
    """Sharp force cap for a time window, optionally with zero signed impulse."""
    require(rate > 0 and delay >= 0 and duration > 0, "positive growth and open interval")
    parts = 2 if balanced else 1
    return 2*exp(rate*delay)/(-expm1(-rate*duration/parts))**parts


def required_response(s, load, order):
    """Retained stiffness plus s times residual impedance for a root at s > 0."""
    require(s > 0 and load > 0, "test on positive real axis")
    mu, u, v, weights = sky(order)
    value = 0.
    for delay, phase, _ in flight(.5, mu, u, v)[1:]:
        z = s*delay
        # cosh(z) - cos(theta), arranged for small arguments.
        den = 2*np.sinh(z/2)**2+.5*abs(1-phase)**2
        value += np.sum(8*weights*mu**3*np.sinh(z)/den)
    return float(2-s*s-s*load*value)


def audit(seed, prior):
    """Read the previous growth rates and velocities without advancing any orbit."""
    launch = seed["results"]["launch"]
    tube = prior["results"]["tube"]
    rates = {case["intensity_per_tension"]: case["exponent"] for case in tube["isotropic_growth"]}
    index = launch["pairs"].index([1, 0])
    displacement = launch["state_columns"].index("displacement")
    column = launch["state_columns"].index("speed")
    require(launch["stiffness"][index] == -2 and len(rates) == len(launch["cases"]),
            "central first-mode launches")
    cases = []
    for row in launch["cases"]:
        load = row["intensity_per_tension"]
        r = rates[load]
        require(isclose(r, row["rate"], rel_tol=1.e-11) and 0 < r < 2**.5,
                "paired growth exponents")
        floor = 2/r**2
        samples = []
        for t, state in zip(row["sampled_times"], row["sampled_state"], strict=True):
            speed = state[index][column]
            dv, work = kick(r, t, speed)
            require(work >= floor-1.e-6 and isfinite(work), "impulse work floor")
            joint = joint_jump(r, t, state[index][displacement])
            samples.append(dict(time=t, free_speed=speed, delta_speed=dv, work=work,
                                joint_jump=joint))
        end = samples[-1]["time"]
        half = r/2
        coarse, fine = [required_response(half, load, n) for n in (192, 384)]
        require(3*r*r/4 < fine < 2., "passive response at half growth")
        cases.append(dict(intensity_per_tension=load, rate=r, kick_work_floor=floor,
                          kicks=samples, duration=end, peak=peak(r, 0., end),
                          zero_impulse_peak=peak(r, 0., end, balanced=True),
                          half_rate=half, half_rate_required_stiffness_plus_sZ=fine,
                          half_rate_grid_change=abs(coarse-fine)))
    return dict(status="conditional work and retained stiffness tests",
                assumptions=["Unit displacement, zero initial speed and sky, one real first harmonic",
                             "Wall force only except for a separate ideal joint jump of speed and sky",
                             "Finite events release the wall to the original free dynamics",
                             "Persistent scalar load has a retained spring and passive residual memory"],
                cases=cases, finite_event_minimum_net_work=1., critical_retained_stiffness=2.,
                empty_passive_finite_event_suffices=False, pure_radiative_damping_suffices=False,
                magnetic_load_derived=False, nonlinear_stability_proved=False,
                empirical_reference=None, relative_error=None, physical_prediction=False)
