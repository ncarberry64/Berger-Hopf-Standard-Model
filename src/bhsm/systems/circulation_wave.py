"""Retaining a projected Hopf field with the moving charge as its only transverse source."""
import numpy as np

from .binding_contact import constants
from .binding_feedback import UNIT, majorant, up
from .gap_metric import require

R = 1.5
TURN = np.pi/np.sqrt(13.)


def rates(state):
    """Reuse the induced Maxwell estimate with forcing from the two mass legs."""
    values = list(majorant(state))
    values[0] += 93000000000-3167000000
    values[2] += 892000000-3167000000
    return values


def enclose(steps=4096):
    """Monotone integer enclosure over [0,6.284]. Axis order as in binding_feedback."""
    box = [3*UNIT, UNIT//10, UNIT//100, UNIT//1000, UNIT//5]
    h = (6284000000000+steps-1)//steps
    rise = [up(h, v) for v in rates(box)]
    z = [0]*5
    selected = []
    for i in range(steps):
        trial = [x+y for x, y in zip(z, rise)]
        require(all(x < cap for x, cap in zip(trial, box)), "mobile comparison chart")
        z = [x+up(h, v) for x, v in zip(z, rates(trial))]
        if i == (872000000000+h-1)//h-1 or i == steps-1:
            selected.append(z)
    return np.array(selected)/UNIT

def drive_limits(lam, energy, capacity=2.):
    """Limits for the entire constant-coefficient +2 curl projection."""
    eps = lam*capacity/4
    require(0 < eps < R/2, "bounded current in transverse triplet")
    first_zero = .5*np.arccos(-eps/(R-eps))
    lower = 2*R*(R-eps)/lam
    impulse = max(0., 4*R-2*np.sqrt(lam*energy))/lam
    return dict(instantaneous_projected_current_budget=capacity,
                release_from_rest_zero_time_upper=round(first_zero, 10),
                minimum_midpoint_angular_momentum=round(lower, 8),
                minimum_axial_field_pressure=round(2*lower, 8),
                minimum_constant_amplitude_rate=round(np.sqrt(4-lam*capacity/R), 10),
                comparison_initial_field_energy=energy,
                formation_impulse_lower=round(impulse, 8),
                formation_cycles_lower=round(impulse/(2*np.pi*capacity), 8))


def leading(t, lam):
    """Massless rotating reference and its exact first induced axial field."""
    freq = np.sqrt(1+R*R)
    k = R/freq**2
    u, v = 2*t, 2*freq*t
    current = k*(1-np.cos(v))
    probability = 1-(np.sin(freq*t)/freq)**2
    position = lam*k/4*(1-np.cos(u)+(np.cos(v)-np.cos(u))/R**2)
    speed = lam*k/2*(np.sin(u)+(np.sin(u)-freq*np.sin(v))/R**2)
    return current, probability, position, speed


def release(lam, charge):
    """Bounds for the rotating launch with only the evolving particle driving transverse modes."""
    turn, last = enclose()
    require(turn[2] < .00078 and last[2] < .00582 and last[0] < 1.96, "feedback control")
    y, h, d, f, j = last
    start_j, start_p, start_x, _ = leading(TURN, lam)
    end_x = leading(2*np.pi, lam)[2]
    peak_error = turn[2]+lam*(TURN-np.sin(2*TURN)/2)/4
    alignment_error = lam*(1-np.cos(2*TURN))/(4*R)
    t, freq = 2*np.pi, np.sqrt(1+R**2)
    integrated = lam*R*t*(1+2/R**2)/(4*freq**2)
    require(lam*t*t/2 < 1., "feedback integral inversion")
    error = (d+integrated)/(1-lam*t*t/2)
    # The axial response plus a Duhamel bound on the current remainder.
    axial_rate = lam*R*(1+(1+freq)/R**2)/(2*freq**2)
    wave = np.hypot(lam/R, axial_rate)+2*lam*t*error
    # Difference of the homogeneous stress quadratic forms plus all other modes.
    fdot = .003167*(2+1.283*y)*d
    hdot = 2*.003167*(1+1.283*y)*y
    other = ((.00499+fdot/np.sqrt(3)+f)**2+f*f)/(2*lam)
    stress = wave*(2*np.sqrt(18.)+wave)/(2*lam)+other
    projection = 3-wave-.00499-1.283*(1.155*hdot+j)
    twist = 2*(3-wave)**2-2*f*j
    require(peak_error < .00109 and start_x-lam*TURN*peak_error > .00029 and
            end_x+lam*t*error < -.00007 and error < .01084 and projection > 2.8 and
            twist > 17.9 and stress < 4.2, "rotating field and charge")
    return dict(launch_energy=round(9/lam, 8),
                cycle_charge_lower=round(charge-d, 10),
                current_maximum_reference_time=round(TURN, 10),
                peak_reference_current=round(start_j, 10),
                peak_current_lower=round(start_j-2*peak_error, 10),
                peak_current_upper=round(start_j+2*peak_error, 10),
                peak_spin_upper=round(start_p+peak_error+alignment_error, 10),
                peak_spin_lower=round(start_p-peak_error-alignment_error, 10),
                peak_reference_induced_axial_potential=round(start_x, 12),
                peak_axial_potential_lower=round(start_x-lam*TURN*peak_error, 12),
                final_reference_induced_axial_potential=round(end_x, 12),
                final_axial_potential_upper=round(end_x+lam*t*error, 12),
                moving_reference_error_upper=round(error, 10),
                projected_current_error_upper=round(2*error, 10),
                stress_error_upper=round(stress, 8), net_curl_pairing_lower=round(twist, 8),
                pointwise_incident_projection_lower=round(projection, 8),
                homogeneous_field_error_upper=round(wave, 10),
                early_comparison=turn.tolist(), final_comparison=last.tolist(),
                exact_cycle_return=False)


def audit(electron, binding, mixed):
    mu, lam = constants(electron)
    old = binding["results"]
    bounds, saved = old["feedback"]["bounds"], mixed["results"]["induction"]
    require(abs(float(saved["mR"])-mu) < 1.e-12 and mu < .000446 and
            abs(float(saved["stiffness"])*2*np.pi**2*lam-1.) < 1.e-12 and
            .003166 < lam < .003167 and old["contact"]["outer_edge"] == 1/32 and
            bounds["gradient"] < .00499 and bounds["laplacian"] < .046,
            "same charge, field and optical chart")
    return dict(status="finite-time projected forcing and nonlinear rotating comparison",
                assumptions=["conformal comparison and prescribed longitudinal compensation",
                             "drive bounds allow both units of absolute charge at light speed",
                             "rotating launch driven transversely only by the child after launch",
                             "prepared electric and magnetic amplitudes three, no extra incident waves",
                             "no source action or gravitational balance for the supplied geometry"],
                budget=drive_limits(lam, float(saved["field_energy"])),
                release=release(lam, old["joint"]["imposed_contact_charge"]),
                autonomous_formation_derived=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
