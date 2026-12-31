"""Conditional minima for labelled fermion lines and the saved internal lattice."""
from itertools import combinations

from sympy import Matrix, zeros

from .gap_metric import require


def components(nodes, edges):
    unseen, result = set(nodes), []
    while unseen:
        group = {min(unseen)}
        while True:
            extended = group.union(*(set(e) for e in edges if group.intersection(e)))
            if extended == group:
                break
            group = extended
        result.append(sorted(group))
        unseen -= group
    return result


def particle(mask):
    """Pass from the saved all-left convention to particles on one line."""
    return mask if mask & 24 in (8, 16) else 31-mask


def orbits(internal, singlet=False):
    rows = {particle(int(m)): r for m, r in internal["left_basis"].items()
            if singlet or int(m)}
    edges = {"color": [], "weak": [], "scalar": []}
    for m, n in combinations(sorted(rows), 2):
        if (m ^ n) in (3, 6) and (m & 7).bit_count() == (n & 7).bit_count() == 1:
            edges["color"].append([m, n])
        if m ^ n == 24 and m & 24 in (8, 16):
            edges["weak"].append([m, n])
        if m ^ n == 16:
            edges["scalar"].append([m, n])
    old = sorted(sorted([particle(i), particle(j)]) for i, j, h, _ in internal["higgs_pairs"]
                 if h == "0" and (singlet or i))
    require(old == edges["scalar"], "neutral pairing")
    def solve(skip=None):
        return components(rows, [e for key in edges if key != skip for e in edges[key]])
    groups = solve()
    require(sorted(map(len, groups)) == [3+int(singlet), 12], "line sectors")
    return dict(groups=groups, links=edges, omitted={key: len(solve(key)) for key in edges})


def closure(links, central=True):
    """Span the complexified matrix Lie algebra by exact adjoint actions."""
    generators = []
    for i, j in links:
        a = zeros(5)
        a[i, j] = 1
        generators.extend([a, a.T])
    if central:
        generators.append(Matrix.diag(-2, -2, -2, 3, 3))
    basis = {}
    def enter(a):
        v = Matrix(list(a))
        for pivot, b in basis.items():
            if v[pivot]:
                v -= v[pivot]*b
        pivot = next((i for i, x in enumerate(v) if x), None)
        if pivot is not None:
            basis[pivot] = v/v[pivot]
            pending.append(a)
    pending = []
    for g in generators:
        enter(g)
    while pending:
        a = pending.pop()
        for g in generators:
            enter(a*g-g*a)
    return len(basis)


def algebra():
    links = [(0, 1), (1, 2), (3, 4)]
    dims = dict(full=closure(links), no_center=closure(links, False),
                no_color_edge=closure(links[1:]), no_weak_edge=closure(links[:2]),
                allow_cross=closure(links+[(2, 3)]))
    require(list(dims.values()) == [12, 11, 7, 9, 24], "block closure")
    return dims


def lattice(rows):
    """Nonnegative q solutions on the four retained lines, plus the first outsiders."""
    candidates = {
        "N": [(3, j) for j in range(2)],
        "E": [(5+4*n, 2+n) for n in range(3)],
        "U": [(6+4*n, n) for n in range(3)],
        "D": [(6+2*n, 3-n) for n in range(4)],
    }
    for s, values in candidates.items():
        require([(v["k"], v["j"]) for v in rows[s][1:]] == values[:2], "retained order")
    require(candidates["D"][2] == candidates["U"][1], "shared boundary mode")
    # k plus a penalty on a lower weak partner. At unit penalty the open gap is (10,11).
    maximum = max(k+int(s in "ED") for s, v in candidates.items() for k, j in v[:2])
    minimum = min(k+int(s in "ED") for s, v in candidates.items() for k, j in v[2:])
    require((maximum, minimum) == (10, 11), "common band")
    return dict(first_omitted={s: v[2] if len(v) > 2 else None for s, v in candidates.items()},
                retained_ceiling=maximum, omitted_floor=minimum,
                common_mode_only_possible=False, band_selected_by_dynamics=False)


def audit(saved):
    base = saved["internal"]
    return dict(minimal=orbits(base), with_neutral_singlet=orbits(base, True),
                gauge_dimensions=algebra(), band=lattice(saved["modes"]))
