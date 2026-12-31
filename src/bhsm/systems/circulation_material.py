"""Moving parent material and a coherent common photon in the folded depth projection."""
from dataclasses import dataclass

import numpy as np
from scipy.optimize import brentq

from . import relaxation_material as rm, renewal_stress as rs
from .gap_metric import require

# Comparison box around the balanced launch. Larger than the recorded shape changes.
WIDTH = .001
SHEAR = .0025


@dataclass
class Forms:
    """Diagonal nodal coefficients. The depth expansion maps (y,p) to (e.T y,e.T p)."""
    grad: np.ndarray
    magnetic: np.ndarray
    current: np.ndarray
    inverse: np.ndarray
    connection: float


def frame(model, lam, prob, h, i):
    """Forms use one clock and the one common field, with no new carrier coupling."""
    s, z, dx = model.s, model.zeta, model.sol.dx
    w = dx*lam*s
    c0 = model.sol.contact.caps.weight
    d = w/(h[:, i]*z)**2
    b = w*(2*h[:, i]/(s*z))**2
    g = dx*prob/(z*z*s*h[:, i]*np.sqrt(rs.CAPS[0]*model.r))
    v = c0*c0*h[:, i]**2/w
    k = (dx*prob/(2*z*s))@(h*h).sum(axis=1)
    return Forms(d, b, g, v, k)


def forms(model, width, shear, i):
    lam, prob = model.material(width)[:2]
    h = np.exp((model.sol.contact.strain+shear*model.s**2)[:, None]*rs.AXIS)
    return frame(model, lam, prob, h, i)


def envelope(model, width, shear, i, dw=WIDTH, dq=SHEAR):
    """Enclose even signed integration weights in the saved discrete label map."""
    s, dx = model.s, model.sol.dx
    t = s*np.sin(model.x)
    left, right = [model.f+a*t for a in (width-dw, width+dw)]
    require(min(left) > 0 and max(right) < np.pi/4, "monotone label range")
    low, high = np.sin(2*left)**2, np.sin(2*right)**2
    lo, hi = low/(dx@high), high/(dx@low)
    center = model.integral@((hi+lo)/2)
    radius = abs(model.integral)@((hi-lo)/2)
    l0 = 1-(abs(1-center)+radius)**2
    l1 = 1-np.maximum(abs(1-center)-radius, 0.)**2
    require(min(l0) > 0, "positive wave inertia")
    p0, p1 = 15/8*l0**2*lo, 15/8*l1**2*hi
    h = np.exp((model.sol.contact.strain+shear*s*s)[:, None]*rs.AXIS)
    f = np.exp(dq*s[:, None]**2*abs(rs.AXIS))
    a, b = frame(model, l0, p0, h/f, i), frame(model, l1, p1, h*f, i)
    c, d = frame(model, l0, p0, h*f, i), frame(model, l1, p1, h/f, i)
    return (Forms(c.grad, a.magnetic, c.current, d.inverse, a.connection),
            Forms(d.grad, b.magnetic, d.current, c.inverse, b.connection))


def matrices(caps, f):
    e, de = caps.basis, caps.slope
    return ((de*f.grad)@de.T+(e*f.magnetic)@e.T, (e*f.inverse)@e.T, e@f.current)


def gap(a, low, high):
    return np.maximum(a-low, high-a)


def estimates(caps, f, low, high):
    """Use a fixed static dual for all shape histories in the specified box."""
    e, de, w = caps.basis, caps.slope, caps.weight
    k, v, g = matrices(caps, f)
    u = np.linalg.solve(k, g)
    chi = u@g
    dg = gap(f.current, low.current, high.current)
    db = gap(f.magnetic, low.magnetic, high.magnetic)
    dd = gap(f.grad, low.grad, high.grad)
    # Dual norm of the variable-load residual using only nodal inequalities.
    y, dy = e.T@u, de.T@u
    eps = np.sqrt(np.sum((dg+db*abs(y))**2/low.magnetic+(dd*dy)**2/low.grad))
    gamma = np.sum(high.current**2/low.magnetic)
    j = chi+dg@abs(y)
    m = np.sqrt(u@np.linalg.solve((e*low.inverse)@e.T, u))
    # Scaled Gram norm avoids taking absolute values before summing all modes.
    scale = np.linalg.eigvalsh((e*w)@e.T)[-1]
    speed = (np.sqrt(high.inverse@((e.T@g)**2))
             +scale*np.sqrt(max(high.inverse/w)*np.sum(dg**2/w)))**2
    return dict(chi=chi, speed0=g@v@g, magnetic=gamma, speed=speed, residual=eps,
                current=j, momentum=m)


def static_work(model, width, shear, i, u, current):
    """Differentiate the constrained minimum and the fixed-current energy once."""
    out = {}
    for name, da, db in (("width", 1.e-20j, 0.), ("shear", 0., 1.e-20j)):
        f = forms(model, width+da, shear+db, i)
        k, _, g = matrices(model.sol.contact.caps, f)
        reading = 2*(u@g.imag)*1.e20
        operator = -(u@k.imag@u)*1.e20
        shift = f.connection.imag*1.e20
        force = (current**2/2)*(reading+operator)-current*shift
        out[name] = dict(fixed_two_unit_force=round(2*(reading+operator), 11),
                         target_reading_force=round(current**2/2*reading, 7),
                         target_operator_force=round(current**2/2*operator, 7),
                         target_change_force=round(-current*shift, 7),
                         target_total_force=round(force, 7))
    return out


def radial_support(model, width, shear, energy, i):
    f = forms(model, width, shear, i)
    low, high = envelope(model, width, shear, i)
    c = estimates(model.sol.contact.caps, f, low, high)
    fixed, target = f.connection, low.connection
    # One signed homogeneous pair. Only the plane can gain from coherent rotation.
    cyc = c["residual"]
    end = cyc+c["momentum"]/np.pi
    rotation = c["momentum"]*c["speed"]**1.5 if i == 0 else 0.

    def required(eps):
        gap = target-2*c["current"]-rotation/target**3
        require(gap > 0, "positive floor")
        return .5*(gap/eps)**2

    def allowed(eps):
        offset = 2*c["current"]+np.sqrt(2*energy)*eps
        return brentq(lambda x: x-offset-rotation/x**3, .0001, 1.)

    static = 2*c["chi"]
    if i == 0:
        static = brentq(lambda x: x**2/c["chi"]-2*x-c["speed0"]/x**2, .0001, 1.)
    floor = target**2/(2*c["magnetic"])
    result = dict(launch_spatial_zero=round(fixed, 10), box_spatial_zero_lower=round(target, 10),
                  comparison_constants={k: round(v, 13) for k, v in c.items()},
                  launch_static_current_needed=round(fixed/c["chi"], 6),
                  launch_static_wave_energy_needed=round(fixed**2/(2*c["chi"]), 6),
                  launch_steady_contact_ceiling=round(static, 9),
                  magnetic_energy_floor=round(floor, 5),
                  cyclic_gap_magnitude_floor=round((2 if i == 0 else 4)*floor, 5),
                  cyclic_gap_sign="positive" if i == 0 else "negative",
                  cyclic_contact_ceiling=round(allowed(cyc), 9),
                  open_interval_contact_ceiling=round(allowed(end), 9),
                  cyclic_required_peak_energy=round(required(cyc), 3),
                  open_interval_required_peak_energy=round(required(end), 3))
    k, _, g = matrices(model.sol.contact.caps, f)
    result["static_work"] = static_work(model, width, shear, i, np.linalg.solve(k, g), fixed/c["chi"])
    if i == 0:
        omega = model.sol.contact.omega
        result.update(launch_angular_required_at_saved_rate=round(omega*fixed**2/c["speed0"], 6),
                      box_angular_required_at_saved_rate=round(omega*target**2/c["speed"], 6),
                      box_max_phase_speed_at_spatial_zero=round(c["speed"]/target**2, 10))
    return result


def audit(binding, relaxation, sol):
    """Alternatives on the folded parent only. A support test, not a new selection rule."""
    require(not binding["results"]["joint"]["self_consistent_parent"], "prior scope")
    press = relaxation["results"]["pressure"]
    motion = relaxation["results"]["motion"]
    changes = np.array([x["max_shape_change"] for x in motion["runs"].values()])
    require(max(changes[:, 0])+press["disturbed_width_increment"] < WIDTH and
            max(changes[:, 1]) < SHEAR, "comparison shape box")
    width, shear = press["balanced_width"], press["balanced_shear"]
    energy = max(motion["separated"]["common"])
    model = rm.Material(sol, limit=2, levels=2)
    plane, axis = [radial_support(model, width, shear, energy, i) for i in (0, 2)]
    require(plane["open_interval_contact_ceiling"] < .061 and
            axis["open_interval_contact_ceiling"] < .02 and
            plane["box_angular_required_at_saved_rate"] > 690 and
            min(plane["cyclic_gap_magnitude_floor"], axis["cyclic_gap_magnitude_floor"]) > 1200,
            "coherent support checks")
    return dict(status="conditional coherent support bounds in the folded projection",
                assumptions=["one homogeneous signed pair with projected common current norm at most two",
                             "saved depth basis with moving width and axial shear, fixed lapse and radius",
                             "one fixed axis or a common rotating direction at every depth",
                             "planar wave generator at most one in magnitude, no extra counterrotation",
                             "contact ceilings use the sampled common-wave maximum as an imposed cap",
                             "spatial zero is a comparison target, not a required moving electron law"],
                depth_modes=len(sol.contact.caps.d), launch_width=width, launch_shear=shear,
                half_width_range=WIDTH, half_shear_range=SHEAR, assumed_energy_cap=energy,
                open_duration_over_pi=2, saved_rate=round(sol.contact.omega, 10),
                sampled_connection_range=[min(motion["separated"]["connection"]),
                                          max(motion["separated"]["connection"])],
                energy_unit="rH", planar=plane, axial=axis,
                independent_material_photon_charge=False, moving_parent_solution_derived=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
