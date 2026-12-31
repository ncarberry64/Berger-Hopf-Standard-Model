"""Which weak coefficients can the three leptonic transition pairs identify?"""
from fractions import Fraction as Q

from .gap_metric import require
from .weak_matching import projected_exchange


def audit(rates):
    """Real canonical sources and a positive massive static complement only."""
    # Columns are the doublet followed by three orthogonal massive directions.
    h = [[int(i == j) for i in range(4)] for j in range(4)]
    h[0][0] = "1/4"
    currents = [[1, 1, 0, 0], [1, 0, 1, 0], [1, 0, 0, 1]]
    hidden = projected_exchange(h, currents)
    labels = list(rates["inputs_Y"])
    matrix = hidden["PL_pair_times_v2"]
    require(labels == ["tau", "mu", "e"] and not hidden["universal"],
            "orthogonal mode test")
    changes = {}
    for key, channel in rates["channels"].items():
        heavy, light = key.split("_")
        y = Q(rates["inputs_Y"][heavy])
        c = Q(matrix[labels.index(heavy)][labels.index(light)])*y*y/2
        changes[key] = str((c/Q(channel["C_times_M_squared"]))**2)
    require(len(changes) == 3 and set(changes.values()) == {"1"},
            "off-diagonal coefficients changed")
    require(all(Q(matrix[i][i]) == Q(5, 2) for i in range(3)), "diagonal test")
    # A second control saturates the lower bound on the diagonal excess
    # for a specified common negative shift in the signed transition strengths.
    edges = [[1, 1, -1, 0], [1, 0, 1, -1], [1, -1, 0, 1]]
    reduced = projected_exchange(h, edges)["PL_pair_times_v2"]
    delta = 2-Q(reduced[0][1])
    extra = sum(Q(reduced[i][i])-2 for i in range(3))
    require(all(Q(reduced[i][j]) == 2-delta for i in range(3) for j in range(3) if i != j)
            and delta > 0 and extra == 6*delta, "common suppression inequality")
    return {
        "scope": "conditional controls in the real positive static exchange class",
        "family_order": labels, "hidden_self_coupling_example": hidden,
        "width_and_cross_section_multipliers": changes,
        "suppression_example": reduced, "signed_transition_deficit": str(delta),
        "minimum_total_diagonal_excess_for_this_deficit": str(extra),
        "all_six_observables_identify_universality": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
