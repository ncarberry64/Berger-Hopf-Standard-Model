"""Conditional separated-time Yukawa response on a finite C2 slice.

The input is the frozen *action* Y in tau, muon, electron order. Outputs
are coefficients of a retarded inverse kernel, not mass or anomaly data.
The short-time expansion and its scope are in docs/systems_charged.md.
"""

from decimal import Decimal
from fractions import Fraction as Q


def _value(value):
    if type(value) not in (str, int, float, Decimal, Q):
        raise TypeError("expected an action eigenvalue")
    return Q(str(value))


def _kernel():
    """Pauli conjugation of the two neutral exchanges, in the I,X,Y,Z basis."""
    by_x = (1, 1, -1, -1)
    by_y = (1, -1, 1, -1)
    both = tuple(a+b for a, b in zip(by_x, by_y))
    if both[1:3] != (0, 0):
        raise ArithmeticError("neutral doublet cancellation lost")
    # D_h-D_pi starts at -Delta^3*(mu_h^2-mu_pi^2)/6.
    # The overall self-energy sign is minus. The identity coefficient
    # +2i*m*Delta^2 gives a real contribution after multiplying by exp(iE*Delta).
    return {
        "opposite_neutral_linear_terms": [-by_x[1], -by_y[1]],
        "imaginary_identity_per_mass_delay_squared": both[0],
        "mass_splitting_per_delay_cubed": str(Q(by_x[1], 6)),
        "phase_per_energy_squared": -both[0],
        "window_third_moment": str((1-Q(1, 2)**4)/4),
    }


def _two_modes(y, kernel):
    """Return exact coefficients on (lambda*v^2/3, v^2, 1/R^2), with K removed."""
    phase = kernel["phase_per_energy_squared"]
    split = 6*Q(kernel["mass_splitting_per_delay_cubed"])
    rows = [(split*y, phase*y**3/2, phase*y*(n+Q(3, 2))**2) for n in (0, 1)]
    change = tuple(b-a for a, b in zip(*rows))
    # Filter (E1^2 L0 - E0^2 L1)/(E1^2 - E0^2). The difference is
    # proportional to 1/R^2 and E1^2-E0^2=4/R^2.
    if change[:2] != (0, 0):
        raise ArithmeticError("mode subtraction left a background dependence")
    energy_zero = (0, y*y/2, Q(9, 4))
    filtered = tuple(x-e*change[2]/4 for x, e in zip(rows[0], energy_zero))
    if filtered != (y, 0, 0) or change[2] != -8*y:
        raise ArithmeticError("incorrect charged projection")
    return rows, filtered[0], change[2]/8


def _rows(diagonal):
    """Map normalized family coefficients to relative log diagnostics."""
    a, b, c = diagonal
    t, u = (0, b, -c), (-a, b, 0)
    minor = t[1]*u[2]-u[1]*t[2]
    if not minor:
        raise ArithmeticError("degenerate relative rows")
    return {
        "family_diagonal": list(map(str, diagonal)),
        "t": list(map(str, t)),
        "u": list(map(str, u)),
        "R": [str(-x-8*z) for x, z in zip(t, u)],
        "mu_e_minor": str(minor),
    }


def response(yukawas):
    """Evaluate the two projections for supplied positive, ordered action Y.

    Each column compares +X with -X on one complete signed angular
    multiplet of *one* family. Fractions apply to the submitted decimal
    representation. They do not certify the input precision or the remainder.
    """
    if isinstance(yukawas, (str, bytes, dict, set)):
        raise TypeError("expected an ordered sequence of three action weights")
    values = tuple(_value(y) for y in yukawas)
    if len(values) != 3 or not (values[0] > values[1] > values[2] > 0):
        raise ValueError("need Y_tau > Y_mu > Y_e > 0")
    kernel = _kernel()
    terms, mass, delta = zip(*(_two_modes(y, kernel) for y in values))
    blocked = [
        "same history, interacting state, constraints and temporal readout",
        "full gauge, scalar, self-energy and contact terms with renormalization",
        "physical pole and photon residues and independent transverse vertex",
        "uniform remainder, uncertainty and correspondence to observations",
    ]
    return {
        "schema_version": 1,
        "status": "conditional",
        "physical_prediction": False,
        "sources": [
            "theory/ae31_c2_intrinsic_m4_lepton_action.md",
            "theory/ae31_c2_chiral_green_domain.md",
            "theory/ae31_c2_lr_susceptibility_factorization.md",
            "theory/ae31_c2_fixed_history_state_nonuniqueness.md",
            "theory/ae31_c2_state_observable_audit.md",
            "theory/ae31_c2_local_em_ward_identity.md",
        ],
        "inputs": {
            "order": ["tau", "mu", "e"],
            "Y": list(map(str, values)),
            "external_modes": [0, 1],
            "state_change": "+X minus -X on both signs of one complete Weyl multiplet",
            "clock": "positive proper delay in [L/2,L] in a regular C2 interior",
        },
        "assumptions": [
            "round C2 slice and homogeneous real v>0, canonical intrinsic doublet",
            "two Yukawa vertices with free lines, zero gauge vertices or mixing",
            "common scalar and neutrino data, independent family CAR rotations",
            "same slice energy and negative charge for both state comparisons",
        ],
        "accepted": [
            "separated retarded exchange contrast with both neutral components",
            "two independent relative rows of the leading proper-delay coefficient",
        ],
        "outputs": {
            "kernel": kernel,
            "K": "15*rho*L^4/(64*sqrt(2)*v)",
            "coefficient_basis": ["lambda_H*v^2/3", "v^2", "1/R^2"],
            "coefficients_per_K_by_family_then_mode": [
                [list(map(str, row)) for row in pair] for pair in terms
            ],
            "two_mode_scale": "8*K/R^2",
            "two_mode_rows": _rows(delta),
            "scalar_filter_scale": "K*lambda_H*v^2/3",
            "scalar_filter_rows": _rows(mass),
            "relative_rank": 2,
            "remainder": "O(L^5) for smooth fixed input, no numerical bound",
        },
        "missing": blocked,
        "blocked": blocked,
        "empirical_reference": None,
        "relative_error": None,
        "physical_poles": None,
        "physical_F2": None,
        "physical_anomaly": None,
    }
