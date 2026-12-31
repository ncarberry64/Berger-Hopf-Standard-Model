"""Checks on the exact 21-level support classification."""
from fractions import Fraction as Q
from itertools import permutations
import json
from pathlib import Path

import numpy as np

from bhsm.systems import exchange_support as support
from bhsm.systems.cycle_source import harmonic
from bhsm.systems.organize_flow import environment


def electron():
    root = Path(__file__).resolve().parents[1]
    return json.loads((root/"artifacts/systems/electron.json").read_bytes())


def test_integer_elimination_and_singular_cases():
    # Include a zero pivot requiring a row exchange and a zero first column.
    p = support.PRIME
    assert all(p % k != 0 for k in range(2, int(p**.5)+1))
    rng = np.random.default_rng(41)
    data = rng.integers(0, 5, (50, 4, 4))
    data[0, :, 0] = 0
    data[1, 0] = data[1, 2]
    data[2] = np.eye(4)[::-1]
    expected = np.zeros(len(data), dtype=int)
    for order in permutations(range(4)):
        inversions = sum(x > y for i, x in enumerate(order) for y in order[i+1:])
        expected += (-1)**inversions*np.prod(data[:, np.arange(4), order], axis=1)
    assert np.array_equal(support._full_rank(data), expected % p != 0)


def test_exact_cut_bulk_gram():
    # The age average removes unequal Laurent indices.
    p = support.PRIME
    w, square, powers = support._face()
    modes = [sum(a*f for a, f in zip(support.poly(j, 1, 0), powers)) % p for j in range(1, 8)]
    for i, (a, b) in enumerate(modes, 1):
        for j, (c, d) in enumerate(modes, 1):
            products = (a*c-(b*d % p)*square) % p
            value = np.sum(w*products) % p
            assert value == (pow(6*(i+1), -1, p) if i == j else 0)


def test_mixed_pair_with_independent_floating_point_cut():
    layer = environment(electron(), 5, 7, 10)
    f = harmonic(layer.skin, 14)
    norm = np.sqrt(float(support.pair(-1, -1)[0]*support.pair(0, 0)[0]))
    b = np.sqrt(np.arange(2., 9.))*np.array(support.pair(-1, 0)[2], dtype=float)/norm
    residual = f.residual(b)
    assert np.linalg.norm(residual[:-1]) < 1.e-12
    assert 1.e-5 < abs(residual[-1]) < 2.e-5


def test_exception_requires_adjusted_products():
    mat = support.rows(5)
    edges = support.edges(5)
    i, j = edges.index((-9, -4)), edges.index((4, 9))
    assert mat[0][i] != 0 and mat[0][j] != 0
    assert all(row[i]-Q(1720, 33)*row[j] == 0 for row in mat)
    # Two same-sign levels eight indices apart are invisible to these angular rows.
    assert not any(support.pair(0, 8)[2])


def test_all_supports_and_claim_boundary():
    check = support.audit(electron())
    assert check["checked_nonempty_supports"] == 2**21-1
    assert check["compatible_sizes_one_to_four"] == [21, 118, 90, 30]
    assert check["no_restricted_gaps"] == 239
    assert check["tuned_gap_fourteen"] == 19
    assert check["tuned_gap_ten"] == 1
    assert check["excluded_by_product_consistency"] == 45
    assert check["larger_unclassified"] == 85303
    assert check["mixed_last_pivot"] == 81458
    assert not check["interacting_classification"]
