"""Exactly invert four mixed current traces on three simple family slots.

The archived operators are conditional response shapes. No choice of physical
mass basis, scale, vertex normalization or measured mixing enters this audit.
"""
from fractions import Fraction as Q
from hashlib import sha256
import json
from pathlib import Path


CURRENT = "artifacts/action_extension/BHSM_AE31_C2_COEXACT_SU2L_CHARGED_CURRENT.json"
RULES = "artifacts/action_extension/BHSM_AE3_C2_QUARK_RESPONSE_SUM_RULES.json"
INPUTS = {
    CURRENT: "da03dd5da4a4dc6b38b0948dd0887f81bfb72ecb9ab16b8b54774b5693d884f3",
    RULES: "503893d3ff6f65542b7a33de0dd5b07607a090c51f99594b1a6bf6ff7f8f6f1d",
}
SLOTS = range(3)
KEYS = ("11", "12", "21", "22")


def _require(check, reason):
    if not check:
        raise ValueError(reason)


def _rational(x):
    if type(x) not in (Q, int, str):
        raise TypeError("use exact rationals, integers or strings")
    return Q(x)


def _nodes(values):
    x = tuple(map(_rational, values))
    _require(len(x) == 3 and x[0] < x[1] < x[2], "need three distinct ordered labels")
    return x


def _lagrange(nodes):
    """Row i is the ascending coefficient list of the ith cardinal polynomial."""
    rows = []
    for i, x in enumerate(nodes):
        y, z = nodes[(i+1) % 3], nodes[(i+2) % 3]
        d = (x-y)*(x-z)
        rows.append((y*z/d, -(y+z)/d, 1/d))
    return rows


def _check_table(p):
    _require(len(p) == 3 and all(len(r) == 3 for r in p), "need a 3 by 3 table")
    _require(all(min(r) >= 0 and sum(r) == 1 for r in p)
             and all(sum(c) == 1 for c in zip(*p)), "need bistochastic probabilities")
    # Squared lengths of the three terms in first/second-row orthogonality.
    a, b, c = (p[0][i]*p[1][i] for i in SLOTS)
    square = a*b - (c-a-b)**2/4
    _require(square >= 0, "no unitary current has these probabilities")
    return square


def moments(up, down, probabilities):
    """Return M11,M12,M21,M22 of a realizable unitary table as exact fractions."""
    x, y = _nodes(up), _nodes(down)
    p = [list(map(_rational, r)) for r in probabilities]
    _check_table(p)
    return {k: sum(p[i][j]*x[i]**int(k[0])*y[j]**int(k[1])
                   for i in SLOTS for j in SLOTS) for k in KEYS}


def recover(up, down, mixed):
    """Recover all probabilities, J squared and a sharp misalignment bound.

    Inputs use one unitary identification and increasing spectral coordinates.
    The omitted pure traces are fixed only under the unitary hypothesis.
    """
    x, y = _nodes(up), _nodes(down)
    _require(set(mixed) == set(KEYS), "supply exactly four mixed traces")
    m = [[Q(3), sum(y), sum(t*t for t in y)],
         [sum(x), _rational(mixed["11"]), _rational(mixed["12"])],
         [sum(t*t for t in x), _rational(mixed["21"]), _rational(mixed["22"])]]
    p = [[sum(u[a]*v[b]*m[a][b] for a in SLOTS for b in SLOTS)
          for v in _lagrange(y)] for u in _lagrange(x)]
    square = _check_table(p)
    deficit = sum(i*j for i, j in zip(x, y)) - m[1][1]
    gap = min((x[i]-x[i-1])*(y[i]-y[i-1]) for i in (1, 2))
    shifted = 3 - sum(p[i][i] for i in SLOTS)
    _require(0 <= shifted <= 2*deficit/gap, "violated mixed trace bound")
    return {"transition_probabilities": [[str(v) for v in r] for r in p],
            "J_squared": str(square), "M11_deficit": str(deficit),
            "sum_off_diagonal": str(shifted), "sum_off_diagonal_gain": str(2/gap)}


def _independence(x, y):
    """Perturb the flat unitary table in just one of the four trace coordinates."""
    u, v = _lagrange(x), _lagrange(y)
    flat = [[Q(1, 3)]*3 for _ in SLOTS]
    base = moments(x, y, flat)
    controls = {}
    for key in KEYS:
        a, b = map(int, key)
        largest = max(abs(r[a]*s[b]) for r in u for s in v)
        step = 1/(12*largest)
        altered = dict(base)
        altered[key] += step
        result = recover(x, y, altered)
        p = result["transition_probabilities"]
        _require(moments(x, y, p) == altered and Q(result["J_squared"]) > 0
                 and max(abs(Q(t)-Q(1, 3)) for r in p for t in r) == Q(1, 12),
                 "missing trace witness failed")
        controls[key] = str(step)
    return {"reference_entry": "1/3", "reference_J_squared": "1/108",
            "single_moment_increment": controls, "max_entry_change": "1/12"}


def _read(root, rel):
    raw = (root/rel).read_bytes().replace(b"\r\n", b"\n")
    _require(sha256(raw).hexdigest() == INPUTS[rel], "changed weak input " + rel)
    return json.loads(raw, parse_float=Q)


def _coordinates(sector, kernel, rules):
    """Use generator costs rather than near-coincident exponential responses."""
    spec = rules["quark_response_sum_rule_theorem"][sector]
    source = rules["attached_frozen_internal_operator_witness"]
    weights = source["comparison"][sector]["attached_ratios_to_heavy"]
    _require(1 == weights[0] > weights[1] > weights[2] > 0
             and spec["roles"] == ["heavy", "middle", "light"]
             and kernel[sector+"_response_shape"]
             == [[weights[i] if i == j else 0 for j in SLOTS] for i in SLOTS],
             "unmatched family slots")
    z = source["frozen_internal_Berger_shape"]**2 - 1
    labels = _nodes(k*(k+2)+z*(k-2*j)**2 for k, j in spec["modes"])
    return tuple((t-labels[0])/(labels[2]-labels[0]) for t in labels)


def audit(root=None):
    """Read the saved C2 kernel and response ordering without rebuilding the history."""
    root = Path(root) if root is not None else Path(__file__).resolve().parents[3]
    current, rules = _read(root, CURRENT), _read(root, RULES)
    kernel = current["canonical_quark_family_kernel"]
    _require(current["validation_passed"] and rules["validation_passed"]
             and rules["inputs"][CURRENT].lower() == INPUTS[CURRENT]
             and kernel["kernel_unitary"] and not kernel["physical_CKM_matrix_derived"]
             and not kernel["middle_up_half_dressing_inserted"], "incompatible saved current")
    x, y = (_coordinates(s, kernel, rules) for s in ("up", "down"))
    w = kernel["raising_current_family_kernel"]
    _require(w == [[int(i == j) for j in SLOTS] for i in SLOTS], "unexpected weak map")
    m = moments(x, y, [[t*t for t in r] for r in w])
    result = recover(x, y, m)
    _require(result["sum_off_diagonal"] == "0" and result["J_squared"] == "0",
             "failed to recover canonical alignment")
    return {"status": "conditional", "inputs_sha256_lf": dict(INPUTS),
            "assumptions": "simple retained spectra, unitary family current after common factor",
            "roles": ["heavy", "middle", "light"],
            "normalized_costs": {"up": list(map(str, x)), "down": list(map(str, y))},
            "mixed_traces": {k: str(v) for k, v in m.items()}, **result,
            "omission_controls": _independence(x, y),
            "generic_CP_sign_fixed": False, "physical_CKM": None, "decay_rates": None,
            "physical_prediction": False, "empirical_reference": None, "relative_error": None}
