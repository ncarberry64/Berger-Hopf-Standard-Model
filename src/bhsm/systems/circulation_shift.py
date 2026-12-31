"""Projected current and stress of transverse drift on the optical contact comparison."""
import numpy as np

from .binding_contact import constants, radial
from .gap_metric import require

E1, E2, E3 = np.eye(3)


def projection(lam, speed=1., mass=2., field=3., displacement=0.):
    """Necessary moment for a forward interval. Inputs use the lapse-weighted average."""
    require(0 < speed <= 1 and mass >= 0 and field > 0 and displacement >= 0,
            "projection inputs")
    target = field**2/lam - field*(mass*(1+speed)+displacement/lam)/2
    energy = (max(0., target)*lam/(field*speed))**2/(2*lam)
    return target, energy


def speed_floor(lam, electric_sq=None):
    """Held magnetic field, F=1, one causal unit pair, arbitrary smooth shifts."""
    # Augment the RMS drift contribution by the worst allowed charge-field term.
    a = lam/3
    if electric_sq is None:
        lin, off = a*(1+np.pi), a
    else:
        lin, off = a, a+electric_sq/36
    return (np.sqrt(lin**2+4*max(0., 1-off))-lin)/2 if off < 1 else 0.


def stream(x, time, tubes):
    """Local Maxwell construction. x is a unit Hopf height vector away from the axes."""
    lam = tubes.coupling
    delta = lam/48
    baseline = 1-2*delta
    f = baseline+delta*x[1]
    grad = 2*delta*np.array([-x[2], 0., x[0]])
    y = (1+x[0])/2
    r = np.sqrt(radial(y))
    normal = np.array([0., x[2], -x[1]])/r
    sign = 1 if y <= .5 else -1
    q, g, dq = tubes.current(min(y, 1-y), time)
    d = lam*sign*q/r
    charge_field = d*normal
    flux = sign*dq*normal/r
    # Split the signed Maxwell current into two separately conserved occupations.
    magnet = 6*(f*np.cross(grad, E3)-(1-f*f)*E3)/lam
    correction = (charge_field*grad[0]-E1*(charge_field@grad))/lam
    common = delta*x[1]*g*E1
    return dict(shift=f*E1, magnetic=-3*E3, electric=charge_field-3*f*E2,
                normal=normal, return_density=g, child=magnet+correction+common,
                compensator=flux+common)


def normal_stress(y, q, lam):
    """Old and shifted mean stresses per cut multiplied by the fourth spatial power."""
    k = radial(y)
    d2 = lam**2*q*q/k
    return (9-d2)/(2*lam), (9*(lam/48)**2*k/4-d2)/(2*lam)


def audit(binding, electron):
    """Use the stored volume, radial speeds and field energy without replaying the cycle."""
    mu, lam = constants(electron)
    old = binding["results"]["contact"]
    a = old["outer_edge"]
    first = old["history"][0]
    require(abs(old["required_circulating_current"]-6/lam) < 1.e-7 and
            first["enclosed"] == 1-2*a and old["whole_charge"] == 0,
            "same holding field and net charge")
    target, energy = projection(lam)
    saved = 2*lam*(first["energy"]+1.e-10)
    speed = speed_floor(lam)
    refined = speed_floor(lam, saved)
    require(.997 < speed < refined < 1 and target > 2836 and energy > 1415,
            "required transverse transport")

    delta = lam/48
    baseline = 1-2*delta
    rmin = np.sqrt(radial(3*a/4))
    peak = 1+7.5/a
    child = 6*np.sqrt(40)*delta/lam + delta/rmin + delta*peak
    ret = np.hypot(delta, a/(16*rmin))
    require(child < .81 and ret < .0065, "two causal streams")
    max_factor = first["lapse_max"]+1.e-8
    cold = mu*max_factor*(1/np.sqrt(1-child**2)+1/np.sqrt(1-ret**2))
    angular = 9*baseline/lam
    extra = 9*(baseline**2+delta**2/3)/(2*lam)
    before, after = normal_stress(a, a-.5, lam)
    null = binding["results"]["clock"]["scaled_mean_null_contraction_mid_collar"]
    require(cold < .003 and angular > 2841 and after < 0 < before and null < -541,
            "pressure and angular constraints")
    return dict(
        status="conditional moving-frame Maxwell solution with two causal currents",
        assumptions=["held reference Hopf magnetic field, conformal spatial scale, F=1",
                     "one unit in each sign with prescribed density histories",
                     "linked tubes oriented about a transverse invariant axis",
                     "spatial shift chosen explicitly, no dynamical selection",
                     "cold stress comparison uses two positive masses equal to the saved mR",
                     "gravity checks conditional on the four-dimensional Einstein equation"],
        projection=dict(required_shift_momentum=round(target, 8),
                        transverse_electric_energy_floor=round(energy, 8),
                        magnetic_energy=round(9/(2*lam), 8),
                        shift_supremum_floor_arbitrary_density=round(speed, 10),
                        shift_supremum_floor_saved_density=round(refined, 10),
                        torus_tangent_momentum_ceiling=round(3*np.pi/2, 9)),
        construction=dict(delta=round(delta, 13), shift_range=[round(1-3*delta, 10),
                                                              round(1-delta, 10)],
                          child_speed_ceiling=round(child, 10), return_speed_ceiling=round(ret, 10),
                          imposed_enclosed=first["enclosed"],
                          added_normal_electric_energy=round(extra, 8),
                          face_mean_stress_times_scale_fourth=[round(before, 10), round(after, 10)],
                          face_pressure_ratio=round(after/before, 12),
                          electromagnetic_killing_momentum=round(angular, 8),
                          cold_carrier_energy_ceiling=round(cold, 10),
                          missing_countermomentum_with_cold_carriers=round(angular-cold, 8)),
        separate_clock_collar_expansion_derivative_ceiling=round(1.5*null, 5),
        autonomous_flow_derived=False, dirac_evolution_established=False,
        self_consistent_pressure=False, physical_prediction=False, empirical_reference=None,
        relative_error=None)
