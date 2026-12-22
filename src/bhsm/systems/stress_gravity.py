"""One stationary total-stress variation, with an optional linearized Einstein readout.

Real Fourier coefficients, c=1, a common rest frame and no rest energy current.
See docs/stress_gravity.md for the required domain and boundary conditions.
"""
from fractions import Fraction as F

from .matter import static_boost, transverse_stress
from .observable_response import recover
from .phase_bounds import check, val


def _vector(v):
    check(not isinstance(v, (str, bytes)), "supply a three-vector")
    xyz = tuple(map(val, v))
    check(len(xyz) == 3, "three spatial components required")
    return xyz


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def _mv(a, v):
    return tuple(_dot(row, v) for row in a)


def _trace(a):
    return sum(row[i] for i, row in enumerate(a))


def _product(a, b):
    return tuple(tuple(_dot(row, col) for col in zip(*b)) for row in a)


def balanced_shear(k, seed, profile=1):
    """Double transverse projection without dividing by k^2.

    A constant symmetric seed and a compact smooth spatial profile produce a
    local, trace-free, conserved stress by this polynomial Fourier symbol.
    """
    p = transverse_stress(_vector(k), 1)
    q = static_boost(0, seed)  # validate and rationalize the symmetric seed
    pq = _product(p, q)
    t = _product(pq, p)
    half = _trace(pq)/2
    f = val(profile)
    return tuple(tuple(f*(a-half*b) for a, b in zip(row, prow)) for row, prow in zip(t, p))


def _contractions(energy, stress, directions):
    """Source contractions only. An unsupported part may be used for bookkeeping."""
    b = static_boost(energy, stress)
    clock = _trace(b)-2*val(energy)
    null = tuple(_dot(n, _mv(b, n)) for n in directions)
    return b, clock, null


def source_rows(k, energy, stress, directions):
    """Return boost, trace-reversed clock and null source rows for a complete variation.

    Tests the stated coefficient's necessary conservation conditions. At k=0
    require vanishing integrated stress for the isolated stationary domain.
    """
    k = _vector(k)
    rays = tuple(map(_vector, directions))
    s = static_boost(0, stress)
    if any(k):
        check(not any(_mv(s, k)), "stress violates static Fourier conservation")
    else:
        check(not any(map(any, s)), "uncancelled integrated support stress")
    for n in rays:
        check(_dot(n, n) == 1 and _dot(k, n) == 0, "unit ray perpendicular to k required")
    return _contractions(energy, s, rays)


def reconstruct_z(clock, rays):
    """Recover (rho, Sxx, Syy, Sxy) at one nonzero wave vector along z.

    Rays are pairs (unit transverse direction, null source). Input contractions
    must already use the same units and Fourier normalization.
    """
    equations = [[1, 1, 1, 0]]
    values = [val(clock)]
    for direction, value in rays:
        x, y, z = _vector(direction)
        check(z == 0 and x*x+y*y == 1, "unit ray in the transverse plane required")
        equations.append([1, x*x, y*y, 2*x*y])
        values.append(val(value))
    probes = [[int(i == j) for i in range(4)] for j in range(4)]
    return recover(equations, values, probes)


def _compact_record(rows):
    b, clock, light = rows
    return {"boost_x": str(b[0][0]), "clock": str(clock), "null_x": str(light[0])}


def audit(saved):
    """Use the saved cell's hidden shear direction as a dimensionless tensor test."""
    cell = saved["matter_cycle"]
    check(cell["physical_prediction"] is False and
          cell["order"] == ["Bxx", "Byy", "Bzz", "Bxy", "Bxz", "Byz", "release"],
          "unexpected cell coordinates")
    probe = cell["same_trace_with_shear"]["individual"][0]
    direction = tuple(map(val, probe["unit_change"]))
    check(probe["value"] is None and direction == (0, 0, 0, 2, 0, 0, 1),
          "saved shear control changed")
    xy = direction[3]
    seed = ((0, xy, 0), (xy, 0, 0), (0, 0, 0))
    zero, x, y, z = (0, 0, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1)
    rays = [x, y, (F(3, 5), F(4, 5), 0), (F(3, 5), -F(4, 5), 0)]

    # Matched static variation using the same illustrative 6 and 2 as the
    # cell fixture. Support cancels pressure, with zero support energy change.
    pressure = static_boost(2, (zero, zero, zero))
    support = static_boost(-2, balanced_shear(zero, seed))
    total = tuple(tuple(a+b for a, b in zip(u, v)) for u, v in zip(pressure, support))
    partial = _contractions(6, pressure, rays)
    complete = source_rows(zero, 6, total, rays)
    check(partial[1] == 12 and complete[1] == 6 and complete[2] == (6,)*4,
          "support balance failed")

    # Difference between two completions of that same variation. Remove
    # their common density and compare shear on vs off at k=(0,0,1).
    shear = balanced_shear(z, seed)
    boost, clock, light = source_rows(z, 0, shear, rays)
    check(boost == seed and clock == 0 and light == (0, 0, F(48, 25), -F(48, 25)),
          "trace-free source check")
    readings = list(zip(rays, light))
    axes = reconstruct_z(clock, readings[:2])
    oblique = reconstruct_z(clock, readings[:3])
    reconstructed = [r["value"] for r in oblique["individual"]]
    check(axes["rank"] == 3 and axes["individual"][3]["value"] is None and
          reconstructed == ["0", "0", "0", str(xy)], "incorrect recoverability")
    return {
        "status": "conditional_static_total_stress",
        "physical_prediction": False,
        "empirical_reference": None,
        "source": "artifacts/systems/shared_response.json#results/matter_cycle/same_trace_with_shear",
        "reference": "docs/stress_gravity.md",
        "support_balance": {
            "unsupported_partial_contractions_only": _compact_record(partial),
            "matched_total": _compact_record(complete),
        },
        "finite_mode": {
            "k": list(z), "boost_xy_difference": str(boost[0][1]),
            "clock_difference": str(clock),
            "null_differences_x_y_plus_minus": list(map(str, light)),
        },
        "reconstruction": {
            "clock_and_axes_rank": axes["rank"],
            "with_oblique_rank": oblique["rank"],
            "rho_xx_yy_xy": reconstructed,
            "xy_residual_gain_l1": oblique["determined_basis"][3]["residual_gain_l1"],
        },
        "limitations": ["static conserved variation without rest current",
                        "linearized Einstein comparison only",
                        "physical stress production and metric coupling remain open"],
    }
