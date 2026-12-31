"""Cycle pressure of standing Maxwell harmonics with reversible angular symmetry."""
from itertools import combinations, product
from math import gcd, pi, sin, sqrt

from sympy import Matrix, Rational

from .gap_metric import require
from .seed_beats import coefficients, column, directions
from .seed_split_cost import readouts, required


# (radial degree, signed phi order, positive psi order). All have m-2p = 0 mod 5.
STANDING = ((2, -3, 1), (0, -6, 2), (2, 1, 3), (1, -2, 4), (0, 2, 6))


def pure_phi(modes):
    """Generator of (integer wave lattice) intersected with the phi axis."""
    minors = [m*v-u*p for (_, m, p), (_, u, v) in combinations(modes, 2)]
    return gcd(*minors)//gcd(*(p for _, _, p in modes))


def degree_seven(polys, gaps, targets):
    """Any positive solution reduces to at most five independent columns."""
    groups = list(directions())
    cols = {i: column(polys, i) for group in groups for i in group if i[1] != i[2]}
    counts = []
    for size in range(1, 6):
        count = 0
        for choice in combinations(groups, size):
            for modes in product(*choice):
                if any(i not in cols for i in modes):
                    continue
                step = pure_phi(modes)
                if step and any(d % step == 0 for d in gaps):
                    continue
                a = Matrix.hstack(*(cols[i] for i in modes))
                if a.rank() != size:
                    continue
                count += 1
                for target in targets:
                    if size < 5:
                        require(a.row_join(target).rank() > size, "target outside smaller span")
                    else:
                        require(min(a.inv()*target) < 0, "degree seven lacks positive weights")
        counts.append(count)
    return counts


def contact_bounds(duty):
    """Sharp delivery range at fixed fraction of time in contact, per full turn."""
    require(0 <= duty <= 1, "contact fraction")
    deviation = sin(pi*duty)/pi if 0 < duty < 1 else 0.
    return duty-deviation, duty+deviation


def audit(rows, x, eta):
    """Use saved triplets, archived target stretch offset and unit split coefficient."""
    require(float(eta) > 0, "positive conversion")
    polys = readouts(rows)
    targets = {"round": required(rows, 0), "archived": required(rows, Rational(x))}
    gaps = sorted({abs(a["q"]-b["q"]) for row in rows.values()
                   for a, b in combinations(row, 2) if a["q"] != b["q"]})
    require(gaps == [1, 2, 3, 4, 6, 8], "saved nonzero differences")
    repeated = [(s, i, j) for s, row in rows.items() for i, j in combinations(range(3), 2)
                if row[i]["q"] == row[j]["q"]]
    require(repeated == [("D", 0, 1)], "only D10 can mix under radial pressure")
    require(len({p for _, _, p in STANDING}) == len(STANDING), "distinct hidden orders")
    require(all((m-2*p) % 5 == 0 for _, m, p in STANDING)
            and all(d % 5 for d in gaps), "protected projected drift")
    require(all((m-2*p) % 5 for m, p in product((-1, 1), repeat=2)),
            "no off-axis rigid sources")
    step = pure_phi(STANDING)
    require(step == 10, "generated pure phi orders")
    counts = degree_seven(polys, gaps, targets.values())
    require(counts == [28, 248, 208, 145, 68], "degree seven coverage")
    a = Matrix.hstack(*(column(polys, i) for i in STANDING))
    factors = []
    for i in STANDING:
        curl, norm, gain = coefficients(i)
        require(curl == -10 and gain != 0, "common curl and active coupling")
        factors.append(gain**2/norm)
    cases = {}
    for name, h in targets.items():
        beta = a.inv()*h
        require(min(beta) > 0 and a*beta == h and h[-1] == 0, "aligned cycle means")
        # A^2 times total sideband norm squared, independent of the carrier amplitude.
        cost = sum(b/g for b, g in zip(beta, factors))
        minimum = 32*pi**2*sqrt(2*float(cost)/float(eta))
        cases[name] = dict(target=list(map(str, h)), beta=list(map(str, beta)),
                           mean=float(sum(beta)), formal_field_minimum=minimum,
                           maximum_integrated_defect=list(map(str, h[:4, :].applyfunc(abs)/16)))
    return dict(modes=list(map(list, STANDING)), pure_phi_order=step, family_gaps=gaps,
                degree_seven_independent_by_size=counts, efficiency=list(map(str, factors)),
                pressure_period="pi/8", mean_delivery_at_half_duty=list(contact_bounds(.5)),
                cases=cases, amplitudes_selected=False, nonlinear_pressure_return_proven=False,
                physical_prediction=False)
