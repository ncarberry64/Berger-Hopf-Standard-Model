"""Constraints of a classical exterior monopole and dipole, with quantum controls."""
from math import isfinite, pi

import numpy as np

from .gap_metric import require

# Comparison inputs only, 2022 CODATA. The magnetic sign resides in q.
ALPHA = 7.2973525643e-3
G_ABS = 2.00231930436092


def exterior(q, mu, radius, z=1.):
    """Energy and axial angular momentum outside radius in the flat Maxwell control."""
    require(all(map(isfinite, (q, mu, radius, z))) and min(radius, z) > 0, "exterior data")
    return dict(electric=q*q/(8*pi*z*radius), magnetic=mu*mu/(12*pi*z*radius**3),
                angular=q*mu/(6*pi*z*radius))


def sheet(q, mu, radius, z=1.):
    """A separate thin sheet carrying uniform charge and sin(theta) azimuthal current."""
    ext = exterior(q, mu, radius, z)
    e = q/(4*pi*z*radius**2)
    b = mu/(4*pi*z*radius**3)
    pe, pb = .5*z*e*e, z*b*b
    return dict(electric=pe, magnetic=pb, normal_quadrupole=-pb,
                tangent_sin_cos=6*pb, magnetic_total=3*ext["magnetic"],
                tension_quadrupole=2*radius*pb, further_normal_quadrupole=5*pb)


def radial(pe, pb, exterior_pressure, slope):
    """Mean stiffness times R, and source work per dV on a homothetic dilation."""
    require(all(map(isfinite, (pe, pb, exterior_pressure, slope))) and min(pe, pb) >= 0,
            "pressure inputs")
    return dict(stiffness_radius=3*pe+(5-2*slope)*pb+exterior_pressure,
                magnetic_drive_per_volume=2*(slope-1)*pb)


def spin_check():
    """Compare symmetrized second moments with products of first moments."""
    sigma = np.asarray([[[0, 1], [1, 0]], [[0, -1j], [1j, 0]], [[1, 0], [0, -1]]])
    product = sigma[:, None]@sigma[None, :]
    sym = .5*(product+product.swapaxes(0, 1))
    identity = np.eye(3)[:, :, None, None]*np.eye(2)
    error = float(np.max(abs(sym-identity)))
    require(error < 1.e-14, "Pauli anticommutator")
    mean = sigma[:, 0, 0].real
    second = sym[:, :, 0, 0].real
    return dict(anticommutator_error=error, second_moment=second.tolist(),
                product_of_means=np.outer(mean, mean).tolist())


def audit():
    """Evaluate dimensionless limits only. No input selects any physical state."""
    spin = spin_check()
    h = G_ABS/2
    w = 2*ALPHA*h/3
    return dict(
        status="conditional classical comparison and exact spin algebra",
        assumptions=["static flat Maxwell exterior with pure electric monopole and magnetic dipole",
                     "compact one-sign causal current only for the spin fraction bounds",
                     "regular interior and pure surface current only for the thin sheet test"],
        empirical_reference=dict(alpha=ALPHA, absolute_g=G_ABS,
                                 source="CODATA 2022, Rev. Mod. Phys. 97, 025002, pp. 45-46"),
        relative_error=None,
        spin=spin,
        comparison=dict(required_mR_for_all_exterior_spin=w,
                        compact_minimum_mR=h, sheet_minimum_mR=1.5*h,
                        compact_spin_fraction_upper=2*ALPHA/3, sheet_spin_fraction_upper=4*ALPHA/9,
                        sheet_magnetic_over_electric_upper=2/9,
                        sheet_stress_per_unit_magnetic=sheet(0., 4*pi, 1.)),
        radius_selected=False, quantum_stress_derived=False,
        physical_prediction=False, formal_promotion=False)
