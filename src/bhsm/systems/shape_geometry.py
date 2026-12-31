"""Homogeneous P1 shape equation and separate diagonal-quotient controls."""
from math import exp, expm1, log, sqrt

from bhsm.interface import aether_diagonal_sp1_m4_attachment_v15_50 as quotient
from bhsm.interface import aether_m4_standard_model_zeta_backreaction_v15_51 as cap
from bhsm.interface import p1_lorentzian_background_constraint as lorentz
from bhsm.interface import twistor_berger_action_normalization as p1
from . import parent_enclosure
from .gap_metric import require


def lengths(base, radius, b):
    """Lengths (L4,L2,L1) for r^3=L2^2 L1 and b=log(L2/L1)."""
    if min(base, radius) <= 0:
        raise ValueError("positive base and fiber lengths required")
    return base, radius*exp(b/3), radius*exp(-2*b/3)


def restoring(base, radius, b):
    """Geometric term on the left of the b equation in P1 proper time."""
    _, l2, _ = lengths(base, radius, b)
    return -expm1(-2*b)*(l2**-2+l2**2/base**4)


def stiffness(base, radius):
    """Linear coefficient at zero shape in the absence of pressure feedback."""
    _, r, _ = lengths(base, radius, 0.)
    return 2*(r**-2+r**2/base**4)


def p1_checks():
    """Project the archived three-rate system and check both moving backgrounds."""
    kinetic = lorentz.adm_kinetic(0., 1/3, -2/3)
    require(abs(kinetic-2/3) < 1.e-14, "P1 shape kinetic factor")
    loads = []
    for b in (-.2, 0., .2):
        scales = lengths(1., 1., b)
        grad = lorentz.curvature_log_gradient(*scales)
        force = restoring(1., 1., b)
        require(abs((grad[1]-2*grad[2])/3+4*force/3) < 1.e-13, "P1 curvature slope")
        require(abs(p1.p1_scalar_curvature(*scales)-lorentz.spatial_curvature(*scales)) < 1.e-13,
                "P1 curvature conventions")
        loads.append(dict(b=b, required_pressure_difference_over_kappa1=force))
    branches = {}
    for name in ("round", "jensen"):
        checks = []
        for t in (-1., 0., 1.):
            # Dimensionless controls. The two branches have unit expansion scale.
            row = lorentz.fixed_shape_solution(name, t, 42., 1.)
            base, l2, l1, h4, h2, h1 = (row[k] for k in ("a4", "a2", "a1", "H4", "H2", "H1"))
            acc = lorentz.vacuum_rhs((log(base), log(l2), log(l1), h4, h2, h1), 42., 1.)
            masses = lorentz.constraint_reduced_shape_masses(name, base)
            checks.extend((abs(lorentz.hamiltonian_constraint(base, l2, l1, h4, h2, h1, 42., 1.)),
                           abs(l2-l1), abs(h2-h1), abs(acc[4]-acc[5]),
                           abs(stiffness(base, l2)-masses[0])))
        require(max(checks) < 1.e-11, "P1 moving shape and lapse")
        branches[name] = dict(stiffness_times_L4_squared=base**2*stiffness(base, l2),
                              other_shape_times_L4_squared=base**2*masses[1],
                              maximum_check_error=max(checks))
    return dict(kinetic=kinetic, samples_at_unit_base_and_volume_radius=loads,
                branches=branches, round_fiber_invariant_at_equal_vertical_pressures=True)


def attachment_checks():
    """Compare two quotient geometries at fixed fiber radius and a horizontal lift."""
    c = cap.standard_model_casimir_coefficient()
    states = []
    for a, b in ((sqrt(2.), sqrt(2.)), (1.2, 1.6)):
        row = quotient.diagonal_quotient_geometry(a, b)
        f, radius = row["fiber_radius"], row["M4_spatial_radius"]
        require(abs(f-2) < 1.e-14 and abs(radius/f-row["radius_ratio_from_x"]) < 1.e-14,
                "round diagonal fiber and horizontal radius")
        states.append(dict(A=a, B=b, fiber_radius=f, spatial_radius=radius,
                           free_conformal_energy=c/radius))
    lift = parent_enclosure.axis_lift(2, "1/4", "1/5", "-2/5", 3, 5)
    require(lift["fiber_cubed"] == "8" and lift["log_fiber_rate"] == "0"
            and lift["shape_work_rate"] == "4/5", "horizontal shape work")
    return dict(cap_states=states, vertical_length_ratio=1,
                horizontal_lift=dict(A=2, C=.25, fiber_radius=2, work=lift["shape_work_rate"],
                                     fiber_log_rate=lift["log_fiber_rate"]),
                lift_is_parent_solution=False)


def audit():
    """Keep the provisional P1 and cap comparisons on their respective domains."""
    return dict(status="Conditional homogeneous P1 and kinematic attachment checks",
                p1=p1_checks(), attachment=attachment_checks(),
                pressure_identified_with_spatial_stress=False, historical_shape_selected=False,
                empirical_reference=None, relative_error=None, physical_prediction=False)
