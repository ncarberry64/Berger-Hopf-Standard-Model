"""Independent selection, representation, mixing and current-rank checks."""
from copy import deepcopy
from fractions import Fraction as Q
import json
from pathlib import Path

import mpmath as mp
import pytest
import sympy as sp
from sympy.physics.wigner import clebsch_gordan

from bhsm.systems import electron_families as ef

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def baseline():
    return json.loads((ROOT/"artifacts/systems/baseline.json").read_bytes())


@pytest.fixture(scope="module")
def record(baseline):
    return ef.audit(baseline)


def test_index_does_not_fix_total_modes(record):
    index = record["index"]
    for n, m in index["finite_control_kernel_cokernel"]:
        # Full Dirac kernel includes both chiralities.
        a = sp.zeros(m+1, n+1)
        a[0, 0] = 1
        d = sp.zeros(n+1).row_join(a.T).col_join(a.row_join(sp.zeros(m+1)))
        assert len(d.nullspace()) == n+m
        assert len(a.nullspace())-len(a.T.nullspace()) == 3
    assert index["visible_sector_labels"].count("lepton") == 1
    assert not record["physical_three_family_count_derived"]


def test_nonnegative_hopf_ladder_and_mass_order(record):
    scan = [(k, j) for k in range(64) for j in range(k//2+1) if 2*j-(k-2*j) == 3]
    assert scan == [ef.excitation(i) for i in range(len(scan))]
    assert scan[2] == tuple(record["next_unselected_example_k_j"])
    assert 2*1-(1-2*1) == 3 and (1, 1) not in scan  # q=-1 is outside the scan
    assert [s["q"] for s in record["slots"]] == [0, 1, 3]
    assert record["slots"][0]["family"] == record["lowest_internal_cost"] == "tau"
    assert record["slots"][-1]["family"] == record["lightest_retained_tree_mass"] == "e"
    costs = [Q(s["internal_cost"]) for s in record["slots"]]
    assert costs[0] == 0 < costs[1] < costs[2]
    weights = [Q(s["kernel_Y_12_significant_digits"]) for s in record["slots"]]
    assert weights[0] > weights[1] > weights[2] > 0
    n, a = sp.symbols("n a", nonnegative=True)
    k, q = 5+4*n, 1+2*n
    cost = k*(k+2)+(a*a-1)*q*q
    assert sp.expand(cost.subs(n, n+1)-cost) == (24*n+8*a*a*n+56+8*a*a)


def test_time_ordered_common_spin_response_and_family_selective_contrast(record):
    x, z = sp.Matrix([[0, 1], [1, 0]]), sp.diag(1, -1)
    u = (3*sp.eye(2)+4*sp.I*x)/5
    v = (5*sp.eye(2)+12*sp.I*z)/13
    assert u*v != v*u
    common = sp.kronecker_product(sp.eye(3), v)*sp.kronecker_product(sp.eye(3), u)
    assert common == sp.diag(v*u, v*u, v*u)
    operator = sp.diag(*(sp.Rational(row["kernel_Y_12_significant_digits"]) for row in record["slots"]))
    mass = sp.kronecker_product(operator, sp.eye(2))
    assert common*mass == mass*common
    assert record["spin"]["multiplicities_after_family_extension"] == [3, 3]
    # A single normalized internal bridge breaks commutation with the same mass operator.
    link = sp.Matrix([[0, 0, 0], [0, 0, 1], [0, 1, 0]])
    assert (link*operator-operator*link).rank() == 2


def test_lowest_harmonics_by_direct_haar_integral_and_wigner_contraction(record):
    t = sp.Symbol("t")
    # |z1|²=t is uniform. Phases cancel in each stretched product.
    def norm2(k, j):
        return sp.integrate(t**(k-j)*(1-t)**j, (t, 0, 1))

    pairs = record["conditional_internal_bridges"]
    assert [p["required_q"] for p in pairs] == [1, 3, 2]
    assert pairs[-1]["allowed_degrees"] == [4, 6, 8, 10, 12, 14]
    rows = {r["family"]: r for r in record["slots"]}
    for entry in pairs:
        a, b = rows[entry["from"]], rows[entry["to"]]
        ell, q = entry["allowed_degrees"][0], entry["required_q"]
        k, j = a["k"], a["j"]
        haar = norm2(b["k"], b["j"])/(norm2(k, j)*norm2(ell, (ell-q)//2))
        assert haar == Q(entry["first_degree_highest_component_overlap_squared"])
        cg = clebsch_gordan(*(sp.Rational(v, 2) for v in (k, ell, b["k"], a["q"], q, b["q"])))
        contraction = sp.Rational((k+1)*(ell+1), b["k"]+1)*cg**4
        assert contraction == Q(entry["first_degree_identity_frame_overlap_squared"])
    assert haar == sp.Rational(10, 7) and contraction == sp.Rational(100, 147)


def test_three_distinct_formation_currents_separate_fixed_weights(record):
    with mp.workdps(55):
        y = [mp.mpf(s["kernel_Y_12_significant_digits"]) for s in record["slots"]]
        w = mp.matrix([1, mp.mpf("0.25"), mp.mpf("0.75")])
        for key in ("three_formations_kernel", "formation_at_each_kernel_mass"):
            control = record[key]
            matrix = mp.matrix(3)
            for i, p in enumerate(map(mp.mpf, control["p_over_tau_mass"])):
                for j, g in enumerate(y):
                    # z is the positive eigenvalue's derivative at fixed mass.
                    matrix[i, j] = -2*mp.diff(lambda x: mp.sqrt(x*x+(g/y[0])**2), p)
                    low, high = map(mp.mpf, control["pair_currents"][i][j])
                    assert low <= matrix[i, j] <= high
            for name, value in (("determinant", mp.det(matrix)),
                                ("condition_infinity", mp.mnorm(matrix, "inf")*mp.mnorm(matrix**-1, "inf"))):
                low, high = map(mp.mpf, control[name])
                assert low <= value <= high
            assert mp.norm(mp.lu_solve(matrix, matrix*w)-w) < mp.mpf("1e-47")
        assert mp.mpf(record["three_formations_kernel"]["condition_infinity"][0]) > 3900
        assert mp.mpf(control["condition_infinity"][1]) < 14


def test_input_guards_and_replay(baseline, record):
    assert json.dumps(record, sort_keys=True) == json.dumps(ef.audit(baseline), sort_keys=True)
    assert record["physical_mixing_operator"] is None and record["physical_poles"] is None
    for masses, p in (((1, 1, 1), (1, 2, 3)), ((1, 2, 3), (1, 2, 2)), ((1, 2, 3), (0, 2, 3))):
        with pytest.raises(ValueError):
            ef.current_probe(masses, p)
    with pytest.raises(ValueError):
        ef.excitation(-1)
    for key, value in (("shape", "1"), ("historical_charge_anchor", False),
                       ("kernel_Y_12_significant_digits", ["1", "1", "1"])):
        changed = deepcopy(baseline)
        changed["results"]["family"][key] = value
        with pytest.raises(ValueError):
            ef.audit(changed)
