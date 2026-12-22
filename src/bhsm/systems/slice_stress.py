"""Finite Dirac stress on a round slice, in proper orthonormal components.

Energy and spatial trace are integrated over one normalized mode. Flux is
the coefficient of the unit Killing field for n=0 only, multiplied by volume.
Use matched differences after evaluating the two occupation matrices.
"""
from fractions import Fraction as Q

from .phase_bounds import check, val


def _triple(a):
    check(isinstance(a, (tuple, list)) and len(a) == 3, "three Pauli components required")
    return tuple(map(val, a))


def stress(m, p, rho, dm, dp, drho):
    """One trace-one occupation and a two-sided tangent in a fixed Pauli frame.

    rho is (Tr rho X, Tr rho Y, Tr rho Z). The n=0 flux assumes a fixed spin
    axis, signed p = +/-3/(2R), and a unitary identification of the round slices.
    mass_source is the derivative with respect to m, before multiplying by dm/dv.
    """
    m, p, dm, dp = map(val, (m, p, dm, dp))
    check(m > 0 and p != 0, "require positive mass and nonzero signed slice momentum")
    x, y, z = _triple(rho)
    dx, dy, dz = _triple(drho)
    radius2 = x*x+y*y+z*z
    check(radius2 <= 1, "nonpositive occupation matrix")
    check(radius2 < 1 or x*dx+y*dy+z*dz == 0, "pure state tangent changes norm")
    trace = p*z
    d_trace = dp*z+p*dz
    return {
        "energy": m*x+trace, "trace": trace, "mass_source": x,
        "d_energy": dm*x+m*dx+d_trace, "d_trace": d_trace, "d_mass_source": dx,
        "flux": 2*p/3, "d_flux": 2*dp/3,
    }


def evolve(m, p, rho, dm, hubble):
    """Intrinsic free mode on a homogeneous background, derivative in proper time."""
    m, p, dm, h = map(val, (m, p, dm, hubble))
    x, y, z = _triple(rho)
    motion = (-2*p*y, 2*(p*x-m*z), 2*m*y)
    data = stress(m, p, rho, dm, -h*p, motion)
    check(data["d_energy"] + h*data["trace"] == dm*x, "mass work mismatch")
    check(data["d_flux"] + h*data["flux"] == 0, "Killing momentum mismatch")
    return data


def recover(m, p, hubble, energy, trace, trace_rate):
    """Infer one occupation from three integrated stress readings in this sector."""
    m, p, h, e, t, dt = map(val, (m, p, hubble, energy, trace, trace_rate))
    check(m > 0 and p != 0, "singular stress reconstruction")
    result = ((e-t)/m, (dt+h*t)/(2*p*m), t/p)
    check(sum(a*a for a in result) <= 1, "incompatible with trace-one occupation")
    return result


def scalar_exchange(g, v, speed, p, rho, hubble, scalar_residual):
    """A = V(v'' + 3 H v' + U') is supplied independently of the lepton.

    The homogeneous scalar is the sole exchange sector in this test.
    Check its field equation even at zero speed, where energy alone cannot.
    """
    g, v, speed, p, h, a = map(val, (g, v, speed, p, hubble, scalar_residual))
    check(g > 0 and v > 0, "positive Yukawa coefficient and real positive background")
    data = evolve(g*v, p, rho, g*speed, h)
    work = data["d_energy"]+h*data["trace"]
    return {
        "lepton_work": work, "scalar_work": speed*a,
        "equation_residual": a+g*data["mass_source"],
        "total_balance_residual": work+speed*a,
    }


def _saved_contrast(kernel):
    """Re-use each saved occupation contrast, no loop or trajectory calculation."""
    inputs = kernel["inputs"]
    check(inputs["order"] == ["tau", "mu", "e"]
          and inputs["state_change"] == "+X minus -X on both signs of one complete Weyl multiplet",
          "different covariance comparison")
    weights = tuple(map(val, inputs["Y"]))
    check(len(weights) == 3 and weights[0] > weights[1] > weights[2] > 0,
          "incompatible family data")
    # Divide energies by v/sqrt(2) and pressure accelerations by 4 p^2
    # times that same scale. Sum both signs per degeneracy index. The
    # occupation on the C+ branch is P_-X because occupation = I - C.
    energies, accelerations = [], []
    for m in weights:
        energy = acceleration = Q(0)
        for sign in (1, -1):
            for branch in (1, -1):
                x = -branch
                data = evolve(m, sign, (x, 0, 0), 0, 0)
                check(data["trace"] == data["d_trace"] == 0, "initial pressure")
                energy += branch*data["energy"]
                dy = 2*sign*x
                acceleration += branch*sign*(2*m*dy)/4
        energies.append(energy/4)
        accelerations.append(acceleration/4)
    output = kernel["outputs"]
    scalar = output["scalar_filter_rows"]["family_diagonal"]
    motion = output["two_mode_rows"]["family_diagonal"]
    check(energies == accelerations == list(map(val, motion)) == [-val(y) for y in scalar],
          "kernel and occupation conventions disagree")
    return {
        "order": inputs["order"],
        "delta_energy_over_2sqrt2_d_v": list(map(str, energies)),
        "delta_spatial_trace_over_2sqrt2_d_v": ["0"]*3,
        "delta_trace_second_over_8sqrt2_d_v_p_squared": list(map(str, accelerations)),
        "delta_Killing_flux": "0",
        "scope": "Dirac contribution only, at common initial data with signed multiplicity 2d",
    }


def audit(kernel):
    """Saved charge-sector projection and independent dimensionless controls."""
    h = Q(1, 3)
    first = (Q(3, 5), Q(4, 5), 0)
    second = (Q(3, 5), Q(-4, 5), 0)
    plus, minus = [evolve(4, 3, r, 0, h) for r in (first, second)]
    check(all(plus[k] == minus[k] for k in ("energy", "trace", "flux", "mass_source")),
          "lost phase ambiguity")
    for data, state in ((plus, first), (minus, second)):
        check(recover(4, 3, h, data["energy"], data["trace"], data["d_trace"]) == state,
              "phase reconstruction")
    balance = scalar_exchange(2, 2, Q(5, 3), 3, first, h, Q(-6, 5))
    check(balance["equation_residual"] == balance["total_balance_residual"] == 0
          and balance["lepton_work"] == 2, "scalar cancellation")
    return {
        "status": "conditional finite source on round C2 slice",
        "assumptions": ["canonical intrinsic tree block and matched finite occupations",
                        "homogeneous mass and radius, local flux only for lowest Killing modes"],
        "saved_contrast": _saved_contrast(kernel),
        "phase_control": {
            "energy": str(plus["energy"]), "spatial_trace": str(plus["trace"]),
            "flux_along_K_times_volume": str(plus["flux"]),
            "trace_rates": [str(d["d_trace"]) for d in (plus, minus)],
        },
        "scalar_control": {k: str(v) for k, v in balance.items()},
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
        "physical_total_stress": None, "metric_solution": None,
    }
