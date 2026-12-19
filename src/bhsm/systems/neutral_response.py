"""Conditional neutral source moments in the fixed-pair, coherent wake model.

Only the first column and its next two projected iterates are used. The
rational implementation covers real symmetric blocks, including Hermitian
chains after diagonal rephasing. There is no physical flavor assignment.
"""

from dataclasses import dataclass
from fractions import Fraction as Q

from bhsm.interface.completion.pair_wake_neutrino_bvp_v14_55 import THREE_SHAPE_CHANNELS
from neutral_bridge_pmns_source import neutral_operator


def _exact(value):
    if isinstance(value, bool) or not isinstance(value, (int, str, Q)):
        raise TypeError("use integers, rational strings or Fraction")
    return Q(value)


@dataclass(frozen=True)
class Moments:
    """First three Laurent coefficients of the centered source self-energy."""

    m0: Q
    m1: Q
    m2: Q

    @property
    def loss(self):
        """Return ordinary t^2 and t^4 coefficients of survival loss."""
        return self.m0, -(4 * self.m0**2 + self.m2) / 12

    @property
    def gram(self):
        """Detect whether v and Dv span both complementary directions."""
        return self.m0 * self.m2 - self.m1**2


def source_moments(block):
    """Compute (v'v, v'Dv, ||Dv||^2) at slot zero, without a spectral solve."""
    h = tuple(tuple(map(_exact, row)) for row in block)
    if len(h) != 3 or any(len(row) != 3 for row in h) or h != tuple(zip(*h)):
        raise ValueError("expected a symmetric three-slot block")
    x, y = h[1][0], h[2][0]
    u = (h[1][1] - h[0][0]) * x + h[1][2] * y
    w = h[2][1] * x + (h[2][2] - h[0][0]) * y
    return Moments(x*x + y*y, x*u + y*w, u*u + w*w)


def loss_inverse(loss2, loss4):
    """Return the two determined moments and the sharp upper bound on m1²."""
    a, c = _exact(loss2), _exact(loss4)
    s = -12*c - 4*a*a
    if a < 0 or s < 0 or (a == 0 and s != 0):
        raise ValueError("inconsistent coherent survival coefficients")
    return a, s, a*s


def chain_inverse(loss2, loss4, far2, far4):
    """Infer squared 01 edge, 12 edge and 10 diagonal gap on a 0–1–2 chain.

    Requires a slot-resolved appearance Taylor series at slot 2. A dark
    source leaves the latter two quantities undetermined.
    """
    a, s, _ = loss_inverse(loss2, loss4)
    f = 4 * _exact(far4)
    if _exact(far2) != 0 or not 0 <= f <= s:
        raise ValueError("incompatible with the nearest-neighbor chain")
    if not a:
        return a, None, None
    return a, f/a, (s-f)/a


def audit(baseline):
    """Attach the historical diagnostic to the checked capture slot ledger."""
    capture = baseline["capture"]
    current = capture["current_modes"]
    historical = capture["historical_modes"]
    if (capture["created"] != "nu_e" or capture["physical_flavor_transport"] is not None
            or current != [[0, 0], [3, 0], [3, 1]]
            or historical != [[k-2*j, j] for k, j in current]):
        raise ValueError("review capture source and neutral slot correspondence")

    # Inspect the stored support only. No rounded shape amplitude enters the proof.
    support = [
        (row["label"], [(i, j) for i in range(3) for j in range(3) if row["matrix"][i][j]])
        for row in THREE_SHAPE_CHANNELS
    ]
    expected = [[(0, 0)], [(0, 1), (1, 0)], [(1, 2), (2, 1)]]
    if support != [(f"M_({q},{j})", edges) for (q, j), edges in zip(historical, expected)]:
        raise ValueError("review v14.55 channel support")

    h = neutral_operator()
    m = source_moments(h)
    if h[2][0] or not m.m0:
        raise ValueError("expected a reachable nearest-neighbor historical seed")
    # Second-order amplitude from the independent two-step matrix product.
    far4 = sum(h[2][j] * h[j][0] for j in range(3))**2 / 4
    edges = chain_inverse(*m.loss, 0, far4)
    expected_edges = h[1][0]**2, h[2][1]**2, (h[1][1] - h[0][0])**2
    if edges != expected_edges or m.gram != 4 * m.m0 * far4:
        raise ArithmeticError("projected response and appearance disagree")

    return {
        "status": "conditional",
        "assumptions": ["historical seed as fixed coherent generator", "source at slot 0"],
        "slot_labels": [label for label, _ in support],
        "self_energy_m0_m1_m2": list(map(str, (m.m0, m.m1, m.m2))),
        "loss_t2_t4": list(map(str, m.loss)),
        "loss_only_m1_squared_upper": str(loss_inverse(*m.loss)[2]),
        "slot2_appearance_t4": str(far4),
        "recovered_squared_01_12_gap10": list(map(str, edges)),
        "source_gram_determinant": str(m.gram),
        "weak_slot_intertwiner": None,
        "physical_retarded_response": None,
        "empirical_reference": None,
        "relative_error": None,
        "physical_prediction": False,
    }
