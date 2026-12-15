"""Closed-surface response and global accounting. All quantities use one surface clock."""

from fractions import Fraction as F

from .matter import energy_residual


def _exact(x):
    if type(x) not in (F, int, str):
        raise TypeError("supply an exact rational or decimal string")
    return F(x)


def surface_response(modes, *, radius, screening_squared, coupling):
    """Solve lambda (1+B lambda) T = g rho in a real S³ harmonic expansion.

    Each row is (degree, real amplitude) in an explicitly chosen orthonormal basis.
    Distinct basis vectors may share the same positive degree. The returned
    amplitudes are the forced modes only. No inverse acts on the constant mode.
    """
    radius, B, g = map(_exact, (radius, screening_squared, coupling))
    if radius <= 0 or B < 0 or not g:
        raise ValueError("positive radius, nonnegative B and nonzero coupling required")
    uniform = None
    forced = []
    for n, amplitude in modes:
        if type(n) is not int or n < 0:
            raise ValueError("S³ degrees must be nonnegative integers")
        rho = _exact(amplitude)
        if n == 0:
            if uniform is not None:
                raise ValueError("the constant harmonic occurs once")
            uniform = g * rho
        else:
            eigenvalue = F(n * (n + 2)) / radius**2
            forced.append((n, g * rho / (eigenvalue * (1 + B * eigenvalue))))
    if uniform is None:
        raise ValueError("declare the constant source, including a proved zero")
    return {
        "nonconstant_response": [(n, str(a)) for n, a in forced],
        "constant_forcing": str(uniform),
        "static_equation_compatible": uniform == 0,
        "constant_response": None,
    }


def exchange(*, volume, volume_rate, density, density_rate, pressure, net_in,
             stored_energy_rate, release_efficiency):
    """Instantaneous energy balance of one homogeneous, moving physical volume.

    net_in excludes transfer from the store. The candidate population law is
    supplied independently. Equating it to store release needs an extra law.
    c=1. All energy, time and volume units must match.
    """
    V, dV, rho, drho, p, flow, store, eps = map(
        _exact, (volume, volume_rate, density, density_rate, pressure, net_in,
                 stored_energy_rate, release_efficiency)
    )
    if V <= 0:
        raise ValueError("positive physical volume required")
    dE = V * drho + rho * dV
    required = energy_residual(0, dE, p * dV, flow)
    return {
        "change_of_cell_energy": str(dE),
        "net_release_required": str(required),
        "candidate_density_release": str(V * eps * drho),
        "candidate_store_release": str(-store),
        "total_balance_residual": str(required + store),
    }


def controls():
    """Dimensionless exact controls, not a fit or a chosen cosmological history."""
    arg = dict(radius=2, screening_squared="1/3", coupling=1)
    static = surface_response([(0, 0), (1, 1), (2, 1)], **arg)
    mean = surface_response([(0, 1), (1, 1), (2, 1)], **arg)
    if static["nonconstant_response"] != mean["nonconstant_response"]:
        raise ArithmeticError("constant forcing contaminated a contrast")
    if mean["static_equation_compatible"] or not static["static_equation_compatible"]:
        raise ArithmeticError("constant-mode condition lost")
    cell = exchange(volume=2, volume_rate=1, density=3, density_rate=0,
                    pressure=1, net_in=1, stored_energy_rate=-3, release_efficiency=1)
    if cell["total_balance_residual"] != "0" or cell["candidate_density_release"] != "0":
        raise ArithmeticError("population and stored-energy rates conflated")
    return {"status": "conditional", "contrast": static, "uniform_offset": mean,
            "expanding_cell": cell, "global_release_epoch": None}
