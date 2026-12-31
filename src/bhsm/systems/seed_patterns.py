"""Inverse constraints on admissible seed responses. No shape or fit is assumed."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from itertools import combinations, permutations, product

from math import ceil, factorial

from sympy import Matrix, Poly, Rational, jacobi, symbols
from sympy.physics.wigner import clebsch_gordan

from .gap_metric import require


def weights(mask):
    """Ordered slots r,g,b,+,0. Conjugation complements all five."""
    c, p, n = (mask & 7).bit_count(), (mask >> 3) & 1, mask >> 4
    return (c, p+n), F(p+n, 2)-F(c, 3), F(p-n, 2)


def representations(bundle):
    names = {(0, 0): "nu_c", (2, 0): "u_c", (0, 2): "e_c",
             (1, 1): "Q_L", (3, 1): "L_L", (2, 2): "d_c"}
    data = {row["name"]: row for row in bundle["chiral_bundle"]["multiplets"]}
    counts = Counter()
    rows = {}
    for m in range(32):
        shape, y, t = weights(m)
        _, cy, ct = weights(31-m)
        require((y, t) == (-cy, -ct), "conjugate")
        if m.bit_count() % 2:
            continue
        name = names[shape]
        counts[name] += 1
        require(F(data[name]["Y"]) == y, "hypercharge")
        rows[m] = dict(slots="".join(a for i, a in enumerate("rgb+0") if m & (1 << i)) or "-",
                       field=name, Y=str(y), T3=str(t), Q=str(y+t))
    require(counts == {k: v["dimension"] for k, v in data.items()}, "multiplicities")
    # Search all unordered pairs with repetitions, both Higgs weights and both signs.
    pairs = []
    for m, n in product(rows, repeat=2):
        if m > n:
            continue
        for h, sign in product((8, 16), (-1, 1)):
            occupation = [(m >> i & 1)+(n >> i & 1)+sign*(h >> i & 1) for i in range(5)]
            if len(set(occupation)) == 1:  # color and weak Cartan and Y vanish
                require(n == m ^ (31 ^ h) and sign == (1 if not m & h else -1), "H partner")
                pairs.append([m, n, "+" if h == 8 else "0", sign])
    require(len(pairs) == 16 and sum(m > 0 for m, *_ in pairs) == 14, "Yukawa count")
    squares = [[m, m ^ 15, m ^ 24, m ^ 23] for m in (0, 9, 10, 12)]
    require(sorted(sum(squares, [])) == sorted(rows), "partition")
    # Directed elementary replacements. Diagonal traceless generators added separately.
    off = defaultdict(Counter)
    for i, j in permutations(range(5), 2):
        qi, qj = [sum(weights(1 << a)[1:]) for a in (i, j)]
        block = "color" if max(i, j) < 3 else "weak" if min(i, j) >= 3 else "outside"
        off[block][str(qj-qi)] += 1
    return dict(left_basis=rows, higgs_pairs=pairs, squares=squares,
                exchange_charges=off, diagonal_directions=["color 1", "color 2", "W3", "Y"],
                neutral_H_stabilizer="T3+Y", optional="nu_c")


SECTORS = {"N": ("L_L", "upper", "nu_c"), "E": ("L_L", "lower", "e_c"),
           "U": ("Q_L", "upper", "u_c"), "D": ("Q_L", "lower", "d_c")}


def sectors(flavor):
    saved = flavor["reset_spectral_seed"]["sectors"]
    rows = {}
    for sector, (block, side, partner) in SECTORS.items():
        src = saved[block][side]
        require(src == saved[partner]["singlet"], "unpaired mode")
        c, s = int(block == "Q_L"), 1 if side == "upper" else -1
        rows[sector] = []
        for index, (k, j) in enumerate(src["modes"]):
            q = k-2*j
            omega = (2*c-1)*q+(-2*s+c*(1-s))*j
            require(0 <= q <= k and omega == (3*(3*c-s) if index else 0), "mode line")
            require(k*(k+2) == src["dimensionless_R_squared_eigenvalues"][index], "round")
            rows[sector].append(dict(k=k, j=j, q=q, omega=omega, K=k*(k+2), slope=q*q,
                                     charge=str(F(s-1, 2)+F(2*c, 3))))
    return rows


def coincidences(rows):
    slots = {s+str(i): (r["K"], r["slope"]) for s in rows for i, r in enumerate(rows[s])}
    def ties(x):
        groups = defaultdict(list)
        for name, (k, m) in slots.items():
            groups[(k, m) if x is None else k+x*m].append(name)
        return [v for v in groups.values() if len(v) > 1]
    special = {F(b-a, m-n) for (a, m), (b, n) in combinations(slots.values(), 2) if m != n}
    diff = lambda a, b: Matrix(slots[a])-Matrix(slots[b])
    require(2*diff("U1", "D1") == 9*diff("N1", "N2"), "shared stretch")
    require(3*diff("U2", "D2")-4*diff("U1", "D1") == Matrix([120, 0]), "sector response")
    return dict(permanent=ties(None), exceptional_x={str(x): ties(x) for x in sorted(special) if x > -1})


def currents():
    # U,D,N,E each have three components. Last column represents W+.
    def nullity(mixed):
        eq = []
        for b, i, j in product((0, 6), range(3), range(3)):
            if mixed or i == j:
                row = [0]*13
                row[b+i], row[b+3+j], row[-1] = 1, -1, -1
                eq.append(row)
        a = Matrix(eq)
        invariants = Matrix([[2]*3+[-1]*3+[0]*3+[-3]*3+[3], [1]*6+[0]*7,
                             [0]*6+[1]*6+[0]]).T
        require((a*invariants).is_zero_matrix and invariants.rank() == 3, "daughter sums")
        return 13-a.rank()
    return dict(paired_only=nullity(False), all_pairs=nullity(True))


def audit(bundle, flavor):
    rows = sectors(flavor)
    return dict(cycle=cycle_constraint(rows), internal=representations(bundle), modes=rows, coincidences=coincidences(rows),
                positive_weight=response_test(rows), additive_dimensions=currents(),
                common_scalar_exchange=bridges(rows))


def edges(upper, lower):
    for i, u in enumerate(upper):
        for j, d in enumerate(lower):
            p = u["q"]-d["q"]
            yield (i, j), (p, max(abs(p), abs(u["k"]-d["k"])), u["k"]+d["k"])


def cover(intervals):
    """Smallest parity-compatible triangle cover. Exact for the necessary conditions."""
    latest = {}
    used = []
    for p, left, right in sorted(intervals, key=lambda e: e[2]):
        require((right-left) % 2 == (right-p) % 2 == 0, "parity")
        if latest.get(p, -1) < left:
            latest[p] = right
            used.append((right, p))
    return used


def projected(upper, lower, profile):
    # Unnormalized Wigner D modes with both magnetic indices q/2.
    a = Matrix.zeros(3)
    for (i, j), (p, left, right) in edges(upper, lower):
        u, d = upper[i], lower[j]
        for ell, h in profile:
            if h == p and left <= ell <= right and (ell-p) % 2 == 0:
                args = [d["k"], ell, u["k"], d["q"], h, u["q"]]
                a[i, j] += clebsch_gordan(*(Rational(x, 2) for x in args))**2
    return a


def bridges(rows):
    e = {pair: dict(edges(rows[pair[0]], rows[pair[1]])) for pair in ("UD", "NE")}
    minima = []
    for a, b in product(permutations(range(3)), repeat=2):
        selected = [e[key][i, j] for key, perm in (("UD", a), ("NE", b))
                    for i, j in enumerate(perm)]
        minima.append(len(cover(selected)))
    four = [(0, 0), (6, 0), (6, 6), (4, 4)]
    dense = four+[(8, -4), (10, 8), (2, 2), (6, -2), (3, 3), (3, 1), (9, -3), (5, -1)]
    all_edges = [item for graph in e.values() for item in graph.values()]
    result = {}
    for key, profile, bound in [("full_rank", four, min(minima)),
                                ("all_direct", dense, len(cover(all_edges)))]:
        require(len(profile) == bound, "exchange lower bound")
        witness = {}
        for pair in e:
            a = projected(rows[pair[0]], rows[pair[1]], profile)
            require(a.det() != 0 and (key != "all_direct" or all(a)), "exchange witness")
            witness[pair] = dict(matrix=[list(map(str, r)) for r in a.tolist()], det=str(a.det()))
        result[key] = dict(necessary_and_sufficient=bound, profile=profile, witness=witness)
    return result


def response_test(rows):
    """Screen every pair of charged-sector excitations against a common positive weight."""
    t = symbols("t")
    profiles, ceilings = {}, {}
    for sector in "EUD":
        for idx in (1, 2):
            key = sector+str(idx)
            r = rows[sector][idx]
            k, j, q = r["k"], r["j"], r["q"]
            p = Poly((k+1)*t**q*jacobi(j, 0, q, 2*t-1)**2, t)
            primitive = p.integrate()
            require(primitive.eval(1)-primitive.eval(0) == 1, "profile normalization")
            profiles[key] = p
            # lambda >= K-q^2, 4*pi < 88/7. Round upper bounds out to millionths.
            y = F(7*(r["K"]-q*q), 88)
            upper = 1/sum(y**i/factorial(i) for i in range(24))
            ceilings[key] = ceil(10**6*upper)
    excludes = []
    for a, b in combinations(profiles, 2):
        total = profiles[a]+profiles[b]
        cutoff = Rational(ceilings[a]+ceilings[b], 10**6)
        if total.eval(0) > cutoff and (total-cutoff).count_roots(0, 1) == 0:
            excludes.append([a, b])
    gap = profiles["E2"]+profiles["D1"]-Rational(3, 5)
    require(gap.eval(0) > 0 and gap.count_roots(0, 1) == 0, "common positive weight")
    require(ceilings["E2"]+ceilings["D1"] < 23000, "screen ceiling")
    down = profiles["D1"]+profiles["D2"]-Rational(3, 25)
    require(down.eval(0) > 0 and down.count_roots(0, 1) == 0, "down sector")
    require(ceilings["D1"]+ceilings["D2"] < 29000, "down ceiling")
    return dict(D1_D2_lower="3/25", D1_D2_screen_upper="29/1000",
                charged_slot_upper_millionths=ceilings, excluded_by_pair_sum=excludes,
                E2_D1_lower="3/5", E2_D1_screen_upper="23/1000",
                gap_coefficients_descending=list(map(str, gap.all_coeffs())),
                gap_closed_interval_roots=0, single_orientation=True)

def cycle_constraint(rows):
    """Recover the two integrated coefficients from an interior convex relation."""
    def point(s):
        r = rows[s][1]
        return Matrix([r["K"], r["slope"]])
    edges = Matrix.hstack(point("D"), point("U"))
    a, b = edges.inv()*point("E")
    require(min(a, b, 1-a-b) > 0, "strict interior point")
    return dict(point="E1", weights={"D1": str(a), "U1": str(b), "origin": str(1-a-b)},
                determinant=int(edges.det()), fixed_basis=True, common_positive_average=True,
                integrated_coefficients_selected=False)
