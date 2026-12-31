"""Forward consequences of a full even exterior block. No target charges as input."""
from collections import Counter
from fractions import Fraction as F
from itertools import permutations
from math import comb, gcd

from .gap_metric import require


def options(n):
    """The two-color subspace is always present in the full even block."""
    require(isinstance(n, int) and n >= 1, "positive integer number of color slots")
    return dict(colors=n, color_exchange=n >= 2, complement_switches_block=n % 2 == 1,
                pair_dimension=comb(n, 2), pair_fits=comb(n, 2) <= n)


def select():
    # For n >= 4 the complete two-color representation exceeds dimension n.
    admissible = [n for n in range(1, 4) if all(options(n)[key] for key in
                  ("color_exchange", "complement_switches_block", "pair_fits"))]
    require(len(admissible) == 1, "unique nontrivial color block")
    return admissible[0]


def diagonal(n):
    """Zero on the empty subset. Weak exchange fixes only a choice of charge unit."""
    divisor = gcd(n, 2)
    primitive = [-2//divisor]*n+[n//divisor]*2
    y = [F(v, 2*primitive[-1]) for v in primitive]
    t = [F(0)]*n+[F(1, 2), F(-1, 2)]
    q = [a+b for a, b in zip(y, t)]
    require(sum(q) == sum(y) == sum(t) == q[-1] == 0 and q[-2] == 1, "neutral slot")
    return primitive, y, t, q


def forward():
    n = select()
    primitive, y, t, q = diagonal(n)
    rows, pairs = {}, []
    for m in range(1 << (n+2)):
        active = [i for i in range(n+2) if m & (1 << i)]
        if len(active) % 2:
            continue

        def weight(v):
            return sum((v[i] for i in active), F())

        c = sum(i < n for i in active)
        charge = weight(q)
        rows[str(m)] = dict(colors=c, weak=len(active)-c, Y=str(weight(y)), T3=str(weight(t)),
                            Q=str(charge), square=str(charge**2))
        if m >> n == 2:
            target = m ^ (3 << n)
            pairs.append(dict(lower=m, upper=target, colors=c, delta=str(q[-2]-q[-1]),
                              square_change=str((charge+1)**2-charge**2)))
    changes = Counter()
    for i, j in permutations(range(n+2), 2):
        tag = "color" if max(i, j) < n else "weak" if min(i, j) >= n else "outside"
        changes[tag, str(q[j]-q[i])] += 1
    exchanges = {k: {d: v for (s, d), v in changes.items() if k == s}
                 for k in ("color", "weak", "outside")}
    return dict(colors=n, primitive_relative=primitive, slot_charge=list(map(str, q)),
                rows=rows, exchanges=exchanges, weak_raising=pairs,
                total_square_change=str(sum(F(pair["square_change"]) for pair in pairs)))


def doublets(n):
    """The summed square change is a weak test even for the wrong color count."""
    return [dict(colors=c, multiplicity=comb(n, c), change=str(1-F(2*c, n)))
            for c in range(1, n+1, 2)]


def compare(data, patterns):
    """Introduce the names only after obtaining all weights and multiplicities."""
    target = patterns["results"]["internal"]
    basis = {str(k): v for k, v in target["left_basis"].items()}
    rows = data["rows"]
    require(set(basis) == set(rows), "held-out exterior states")
    fields = {}
    for key, state in rows.items():
        ref = basis[key]
        require(all(F(ref[k]) == F(state[k]) for k in ("Y", "T3", "Q")), "held-out weight")
        name = ref["field"]
        shape = [state["colors"], state["weak"]]
        entry = fields.setdefault(name, dict(shape=shape, multiplicity=0))
        require(entry["shape"] == shape, "held-out multiplet")
        entry["multiplicity"] += 1
    require(data["exchanges"] == target["exchange_charges"], "held-out exchanges")
    return dict(states=len(rows), fields=fields, all_weights_equal=True, all_exchanges_equal=True)


def audit(patterns):
    data = forward()
    return dict(status="conditional exterior-block consequence",
                assumptions=["one full even exterior block, nontrivial interchangeable color slots",
                             "two weak slots, complement switches parity",
                             "only color singlets, fundamental and dual representations",
                             "additive charges, neutral vacuum, complement reverses charge",
                             "one neutral weak slot, weak raising charge chosen as one unit"],
                result=data, comparison=compare(data, patterns),
                controls=[options(n) for n in [1, 2, 3, 4, 5, 7]], five_doublets=doublets(5),
                # Without a neutral vacuum a centered additive generator allows free color charge.
                affine_example=dict(color="0", weak=["1", "0"], offset="-1/2"),
                empirical_reference=None, relative_error=None, physical_prediction=False,
                geometry_selects_block=False, physical_pressure_derived=False,
                families_derived=False)
