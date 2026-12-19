"""Separate internal family slots from the spatial curl triplet and test their observability."""
from decimal import Decimal
from fractions import Fraction as Q
from itertools import combinations
from math import comb

import sympy as sp
from sympy.physics.matrices import msigma

from bhsm.interface.master_action.topographic_profile_component_selection import (
    A_SQUASH, SECTOR_BLOCKS,
)

from .phase_bounds import Ball, box, check, pi_enclosure, val


ORDER = ("tau", "mu", "e")


def excitation(n):
    """All non-base solutions of 2j-q=3 in the nonnegative Hopf scan."""
    check(type(n) is int and n >= 0, "nonnegative excitation index required")
    return 5+4*n, 2+n


def _saved(baseline):
    row = baseline["results"]["family"]
    kernel = row["kernel"]
    check(row["status"] == "conditional" and row["historical_charge_anchor"] is True
          and kernel["physical_poles"] is None and kernel["physical_prediction"] is False,
          "changed physical scope")
    modes = [(0, 0), excitation(0), excitation(1)]
    check(row["modes"]["charged_lepton"] == [list(m) for m in modes]
          and tuple(kernel["inputs"]["order"]) == ORDER, "charged family order")
    a = val(row["shape"])
    check(a == val(str(A_SQUASH)), "changed frozen shape")
    ratios = [box(1)]+[Ball(*map(val, row["tree_ratios"][key])) for key in ("mu_tau", "e_tau")]
    tokens = row["kernel_Y_12_significant_digits"]
    y = list(map(val, kernel["inputs"]["Y"]))
    check(y == list(map(val, tokens)) and len(y) == 3 and y[0] > y[1] > y[2] > 0,
          "changed kernel weights")
    prefactor = 16*(2*pi_enclosure()).sqrt()/3969
    for token, weight, ratio in zip(tokens, y, ratios, strict=True):
        number = Decimal(token)
        half_step = Q(10)**number.as_tuple().exponent/2
        exact = prefactor*ratio
        check(len(number.as_tuple().digits) == 12
              and weight-half_step < exact.lo <= exact.hi < weight+half_step,
              "inconsistent action and rounded kernel weights")
    slots = []
    for (k, j), (J, m), name, token, ratio in zip(
            modes, SECTOR_BLOCKS["charged_lepton"], ORDER, tokens, ratios, strict=True):
        q = k-2*j
        check((k, q) == (2*J, 2*m), "internal block mismatch")
        slots.append({
            "family": name, "k": k, "j": j, "q": q,
            "internal_scalar_block_dimension": k+1,
            "round_positive_Dirac_seed_times_fiber_radius": str(Q(2*k+3, 2)),
            "internal_cost": str(k*(k+2)+(a*a-1)*q*q),
            "tree_weight_relative_to_tau": ratio.decimal(25),
            "kernel_Y_12_significant_digits": token,
        })
    return slots, y, ratios


def _spin():
    # A spatial source has three real components and acts on a two-state spin factor.
    v = (2, 3, 6)
    spin = sum((x*msigma(i) for i, x in enumerate(v, 1)), sp.zeros(2))
    full = sp.kronecker_product(sp.eye(3), spin)
    norms = sum(x*x for x in v)
    nullities = [6-(full-sign*7*sp.eye(6)).rank() for sign in (-1, 1)]
    units = [sp.kronecker_product(sp.eye(3)[:, i]*sp.eye(3)[j, :], sp.eye(2))
             for i in range(3) for j in range(3)]
    check(full**2 == norms*sp.eye(6) and nullities == [3, 3]
          and all(full*u == u*full for u in units), "family-universal spin insertion")
    return {"test_axis": list(v), "spin_eigenvalues": [-7, 7],
            "multiplicities_after_family_extension": nullities,
            "commuting_family_matrix_units": len(units), "family_splitting": False}


def _index_control():
    """Append a paired null direction to an otherwise unchanged finite chiral map."""
    example = sp.Matrix([[1, 0, 0, 0]])
    pairs = [[a.cols-a.rank(), a.rows-a.rank()] for a in (example, sp.diag(example, 0))]
    check(pairs == [[3, 0], [4, 1]], "index counterexample")
    return {"finite_control_kernel_cokernel": pairs, "net_indices": [n-m for n, m in pairs],
            "visible_sector_labels": ["lepton", "up", "down"],
            "auxiliary_collar_index_per_supplied_slot": 1}


def bridges(slots):
    """Smallest allowed internal scalar degrees and two choices of Wigner components."""
    result = []
    for source, target in combinations(slots, 2):
        k, j = source["k"], source["j"]
        ell, dj = target["k"]-k, target["j"]-j
        charge = ell-2*dj
        check(0 <= j <= k and 0 <= dj <= ell and charge > 0, "ordered charged harmonics")
        # Stretched angular momentum coupling. Each right CG factor has this square.
        right2 = Q(comb(k, j)*comb(ell, dj), comb(k+ell, j+dj))
        normalization2 = Q((k+1)*(ell+1), k+ell+1)
        result.append({
            "from": source["family"], "to": target["family"],
            "required_q": charge, "allowed_degrees": list(range(ell, ell+2*k+1, 2)),
            "first_degree_highest_component_overlap_squared": str(normalization2*right2),
            "first_degree_identity_frame_overlap_squared": str(normalization2*right2**2),
        })
    check(len({row["required_q"] for row in result}) == 3, "repeated weight difference")
    return result


def _absolute(x):
    check(x.hi < 0 or x.lo > 0, "unresolved determinant or minor")
    return x if x.lo > 0 else -x


def _maximum(rows):
    return Ball(max(v.lo for v in rows), max(v.hi for v in rows))


def current_probe(ratios, momenta):
    """Three separately formed n=0 pairs. Integrated currents in structural units.

    Masses and positive momenta share the same mass unit. Unknown inputs are
    the three common relative occupation changes across the preparations.
    """
    ratios = tuple(map(box, ratios))
    momenta = tuple(map(val, momenta))
    check(len(ratios) == len(momenta) == 3 and min(momenta) > 0 and len(set(momenta)) == 3
          and all(x.lo > 0 for x in ratios), "three positive masses and distinct positive momenta")
    currents = [[-2*p/((m*m+p*p).sqrt()) for m in ratios] for p in momenta]

    def cofactor(i, j):
        (a, b), (c, d) = [[v for k, v in enumerate(row) if k != j]
                           for l, row in enumerate(currents) if l != i]
        return (-1)**(i+j)*(a*d-b*c)

    det = sum(v*cofactor(0, j) for j, v in enumerate(currents[0]))
    norm = _maximum([sum(_absolute(v) for v in row) for row in currents])
    adj = _maximum([sum(_absolute(cofactor(i, j)) for i in range(3)) for j in range(3)])
    condition = norm*adj/_absolute(det)
    return {"p_over_tau_mass": list(map(str, momenta)),
            "pair_currents": [[v.decimal(16) for v in row] for row in currents],
            "determinant": det.decimal(20), "condition_infinity": condition.decimal(9),
            "three_environment_rank": 3, "common_polarization_one_environment_rank": 1}


def audit(baseline):
    """Reuse the stored conditional ratios and actual rounded weights separately."""
    slots, y, ratios = _saved(baseline)
    probes = (Q(1, 2), 1, 2)
    masses = [q/y[0] for q in y]
    clustered = current_probe(masses, probes)
    separated = current_probe(masses, masses[::-1])
    check(val(separated["condition_infinity"][1]) < val(clustered["condition_infinity"][0]),
          "current inversion sensitivity")
    return {
        "scope": "conditional charged-family separation and angular selection tests",
        "assumptions": ["one base and two retained nonnegative-q excitations",
                        "stored internal shape and heat law, common positive scalar amplitude",
                        "separate local positive-energy preparations with a shared polarization",
                        "internal scalar overlaps only as kinematic controls"],
        "order": list(ORDER), "slots": slots, "lightest_retained_tree_mass": "e",
        "lowest_internal_cost": "tau", "next_unselected_example_k_j": list(excitation(2)),
        "physical_three_family_count_derived": False, "index_three_alone_sufficient": False,
        "index": _index_control(), "spin": _spin(), "conditional_internal_bridges": bridges(slots),
        "three_formations_kernel": clustered, "formation_at_each_kernel_mass": separated,
        "three_formations_tree": current_probe(ratios, probes),
        "physical_mixing_operator": None, "physical_poles": None, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
