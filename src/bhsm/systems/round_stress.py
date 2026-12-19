"""Polarized neutral connection launch and volume-preserving stress test."""
from fractions import Fraction as Q

from bhsm.interface.ae3_c2_coexact_su2l_neutral import weak_neutral_representation_ledger

from .phase_bounds import check, val
from .slice_current import current


def neutral_trace():
    """Exact tr_48(T3², T3 Y, Y²) using the admitted weak ledger in sixths."""
    ledger = weak_neutral_representation_ledger()
    rows = ledger["one_family_rows"]

    def sixth(x):
        value = Q(round(6*x), 6)
        check(float(value) == x, "changed neutral ledger grid")
        return value

    pairs = [(sixth(t), sixth(row["Y"])) for row in rows.values()
             for t in row["T3_eigenvalues"] for _ in range(row["multiplicity_each"])]
    check(len(pairs) == 16 and ledger["family_factor"] == "I3", "neutral dimension")
    result = tuple(3*sum(t**(2-k)*y**k for t, y in pairs) for k in range(3))
    check(result == (6, 0, 10), "neutral trace convention")
    return result


def neutral_mode(A, C, w, b, z_sum):
    """Invariant n=0 mode on a Berger slice. Pressures here are integrated per axis."""
    A, C, w, b, s = map(val, (A, C, w, b, z_sum))
    check(A > 0 and C > 0, "positive metric lengths required")
    p = C/(2*A*A)+1/C
    shifted = (w+3*b)/(4*C)
    transverse = s*C/(A*A)
    parallel = 2*s*(1/C+shifted)-transverse
    check(2*transverse+parallel == 2*s*(p+shifted), "stress trace")
    return {
        "p": p, "curl": 2*C/(A*A), "Z_coefficient": p+shifted,
        "identity_coefficient": (b-w)/(4*C),
        "J3": -s/2, "JY": -3*s/2, "JQ": -2*s,
        "P_perp": transverse, "P_parallel": parallel,
        "paired_flux": -(w-b)*s/(2*C),
    }


def axial_flux(C, w, b, z_sum, scalar_angular):
    """Integrated axial momentum of the paired and homogeneous scalar sources."""
    C, w, b, s, angular = map(val, (C, w, b, z_sum, scalar_angular))
    check(C > 0, "positive axial length required")
    return -(w-b)*(s+angular)/(2*C)


def pressure_identity(kinetic, magnetic, gradient, interaction):
    """Integrated anisotropy for quadratic shape weights +2,+2,-2 and a linear source.

    Returns P_parallel-P_perp and the proper-time derivative of a dot P.
    A round solution without other shear would require the first to vanish.
    """
    t, u, v, e = map(val, (kinetic, magnetic, gradient, interaction))
    check(t >= 0 and u >= 0, "positive time kinetic and magnetic forms required")
    difference = -2*t-2*u+2*v+e
    rate = 2*t-2*u-2*v-e
    check(difference+rate == -4*u, "shape and Hamiltonian identity")
    return difference, rate


def _dot(u, v):
    return sum(a*b for a, b in zip(u, v, strict=True))


def _solve(metric, source):
    """Exact elimination. Positive unpivoted pivots test a symmetric kinetic matrix."""
    n = len(source)
    m = [list(map(val, row)) for row in metric]
    check(n and len(m) == n and all(len(row) == n for row in m), "kinetic dimensions")
    check(m == list(map(list, zip(*m))), "symmetric kinetic matrix required")
    rhs = list(source)
    for k in range(n):
        check(m[k][k] > 0, "positive kinetic matrix required")
        for j in range(k+1, n):
            coeff = m[j][k]/m[k][k]
            rhs[j] -= coeff*rhs[k]
            for l in range(k, n):
                m[j][l] -= coeff*m[k][l]
    answer = [Q(0)]*n
    for k in reversed(range(n)):
        answer[k] = (rhs[k]-_dot(m[k][k+1:], answer[k+1:]))/m[k][k]
    return tuple(answer)


def launch(metric, weak, hypercharge, z_sum, radius):
    """Zero spatial connection and electric data at launch. No other driving source.

    metric is the full positive time-kinetic matrix at launch, with its V/C² factor
    already included. weak and hypercharge map the coordinates to w and b.
    Each t² entry is the Taylor coefficient, not the second derivative.
    """
    w, b = (tuple(map(val, v)) for v in (weak, hypercharge))
    s, r = map(val, (z_sum, radius))
    check(r > 0 and len(w) == len(b), "round radius and endpoint maps")
    c = tuple((u+3*v)/4 for u, v in zip(w, b))
    direction = _solve(metric, c)
    gain = _dot(c, direction)
    accel = tuple(-2*s*v/r for v in direction)
    electric = 2*s*s*gain/r**2
    shift = s*_dot(c, accel)/r
    check(shift == -electric and gain >= 0, "failed electric exchange")
    return {
        "endpoint_gain": gain,
        "weak_acceleration": _dot(w, accel),
        "hypercharge_acceleration": _dot(b, accel),
        "broken_difference_acceleration": _dot(w, accel)-_dot(b, accel),
        "electric_energy_t2": electric,
        "interaction_energy_t2": shift,
        "parallel_minus_perp_t2": shift-2*electric,
        "required_compensating_stress_t2": 2*electric-shift,
    }


def _photon(photon):
    """Preserve the frozen isolated-trace domain and the two different ratios."""
    check(photon["artifact"] == "BHSM_AE3_C2_PHOTON_SYMBOL_AUDIT"
          and photon["action_version"] == "BHSM-AE-3.0.0"
          and photon["validation_passed"] is True, "unrecognized photon diagnostic")
    claim = photon["claim_boundary"]
    check(all(claim[k] is False for k in (
        "physical_photon_pole_derived", "retained_exact_local_Maxwell_identification_repaired",
        "complete_mode_ratio_is_universal_Lorentz_symmetry_test", "empirical_input_used",
        "global_causal_or_quantum_propagator_derived", "numerical_outward_enclosure"))
        and claim["frozen_isolated_trace_has_no_zero_on_reference_Maxwell_shell"] is True
        and claim["static_quotient_and_spectral_derivative_distinguished"] is True,
        "changed photon authority")
    shell = photon["reference_Maxwell_shell_witness"]
    matches = [t for t in photon["mode_witnesses"] if t["level"] == 2]
    check(len(matches) == 1 and shell["level"] == 2, "missing unique lowest harmonic")
    t = matches[0]
    positive = str(shell["N_on_reference_Maxwell_shell"])
    check(Q(str(shell["q_squared"])) == Q(str(shell["spatial_eigenvalue"]))
          == Q(str(t["spatial_eigenvalue"])) == 4 and Q(positive) > 0, "changed Maxwell shell")
    quotient, derivative = (str(t[k]) for k in ("complete_mode_ratio", "derivative_ratio"))
    check(0 < Q(quotient) < Q(derivative) < 1, "changed photon ratios")
    return {
        "scope": "stored binary64 witnesses of the isolated frozen round trace",
        "static_mode_ratio": quotient, "derivative_ratio": derivative,
        "N_on_reference_Maxwell_shell": positive,
        "physical_photon_pole_derived": False, "kinetic_normalization_supplied": False,
    }


def audit(photon):
    """Compare exact finite controls with the status of the saved photon block."""
    t, mix, y = neutral_trace()
    zero = (0, 0, 0)
    up, down = (current(4, 3, (s*Q(4, 5), 0, s*Q(3, 5)), 0, 0, zero)
                for s in (1, -1))
    mode = neutral_mode(Q(1, 2), Q(1, 2), 0, 0, Q(3, 5))
    for key, label in (("t3_current", "J3"), ("y_current", "JY"), ("longitudinal", "JQ")):
        check(up[key]-down[key] == mode[label], "inconsistent spin orientation")
    berger = neutral_mode(2, 3, 1, -1, Q(3, 5))
    check(berger["paired_flux"] == Q(-1, 5)
          and axial_flux(3, 1, -1, Q(3, 5), Q(-3, 5)) == 0, "axial momentum balance")
    trace_case = launch(((t, mix), (mix, y)), (1, 0), (0, 1), 1, 1)
    ratio = trace_case["weak_acceleration"]/trace_case["hypercharge_acceleration"]
    check(ratio == Q(5, 9) and trace_case["parallel_minus_perp_t2"] == Q(-2, 5),
          "unexpected neutral acceleration or stress")
    # Two radial amplitudes per connection, with the same endpoint sum.
    radial = ((2, 1), (1, 3))
    metric = tuple(tuple(weight*radial[i % 2][j % 2] if j//2 == i//2 else 0
                         for j in range(4)) for i, weight in enumerate((t, t, y, y)))
    many = launch(metric, (1, 1, 0, 0), (0, 0, 1, 1), 1, 1)
    check(many["endpoint_gain"] == Q(1, 25), "radial test")
    return {
        "scope": "exact first anisotropic stress coefficient for a polarized finite launch",
        "assumptions": ["round at launch, no other shear source through order two",
                        "positive kinetic matrix scaling as V/C² under shape changes",
                        "spatial connection and its momentum initially zero"],
        "trace_T3_squared_T3Y_Y_squared": [str(v) for v in (t, mix, y)],
        "dimensionless_controls": "R=1, sum z=1, unit illustrative common scale",
        "weak_over_hypercharge_acceleration": str(ratio),
        "berger_control": {"A": 2, "C": 3, "w": 1, "b": -1, "sum_z": "3/5",
                           "scalar_angular_momentum": "-3/5", "balanced_axial_flux": "0",
                           **{k: str(v) for k, v in berger.items()}},
        "trace_control": {k: str(v) for k, v in trace_case.items()},
        "two_radial_modes_control": {k: str(v) for k, v in many.items()},
        "photon": _photon(photon),
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
