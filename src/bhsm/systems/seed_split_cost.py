"""Exact integral bounds for nonnegative split energy at first contact."""
from sympy import Matrix, Poly, Rational as R, Symbol, rf

from .gap_metric import require
from .seed_velocity import radial, Y


def readouts(rows):
    p = {s: [(v["k"]+1)*Poly(Y**v["q"], Y)*radial(v["k"], v["q"])**2
             for v in row] for s, row in rows.items()}
    return [p[u][i]-p[d][i] for u, d in ("UD", "NE") for i in (1, 2)]+[radial(6, 0)]


def required(rows, x):
    def lam(s, i):
        r = rows[s][i]
        return r["K"]+x*r["slope"]
    return Matrix([lam(d, i)-lam(u, i) for u, d in ("UD", "NE") for i in (1, 2)]+[0])


def lower(polys, h, dual, limit):
    """Check an integer dual certificate on the whole closed interval."""
    gap = limit-sum(k*p for k, p in zip(dual, polys))
    require(gap.eval(0) > 0 and gap.count_roots(0, 1) == 0, "positive dual gap")
    return Matrix(dual).dot(h)/limit


def beta_witness(polys, h, indices, n=65536):
    """Unit-integral Bernstein densities. Integrate by rational rising factorials."""
    moments = Matrix([[sum(p.nth(k)*rf(i+1, k)/rf(n+2, k) for k in range(p.degree()+1))
                       for i in indices] for p in polys])
    weights = moments.inv()*h
    require(min(weights) > 0 and moments*weights == h, "positive primal witness")
    return weights


def polynomial_checks(rows, shape):
    polys = readouts(rows)
    x = Symbol("x")
    h = required(rows, x)
    universal = lower(polys, h, [-28, -1, -46, 138, 0], 198)
    require(universal == (10712+2528*x)/198, "all angular profiles")
    # Isolating supports and rounded dual vectors from a preliminary linear search.
    # The following certificates make the verification independent of the search.
    cases = [
        ("round", R(0), [15895, -65038, -5264, 55444, -183755], 100002,
         [2192, 2193, 23601, 60422, 60423]),
        ("archived", R(shape)**2-1, [19711, -74197, -5561, 50628, -202554], 100004,
         [2363, 2364, 23760, 59955, 59956]),
    ]
    result = {}
    for name, stretch, dual, limit, indices in cases:
        target = h.subs(x, stretch)
        low = lower(polys, target, dual, limit)
        weights = beta_witness(polys, target, indices)
        high = sum(weights)+R(1, 10000)  # smooth positive lift through the second phase
        require(low < high < low*R(10004, 10000), "radial bracket")
        result[name] = dict(x=str(stretch), dual=dual, limit=limit, indices=indices,
                            lower=str(low), upper=str(high), weights=list(map(str, weights)),
                            degree=65536, pedestal="1/10000")
    return dict(unrestricted_diagonal_lower=str(universal), radial_at_rest=result)


def charge_check(rows, prior):
    """Fixed phase, common charge response in rotating family coordinates."""
    x = Symbol("x")
    h = required(rows, x)
    uq, lepton = (h[0]+h[1])/3, (h[2]+h[3])/3
    a = (3*uq+lepton)/4
    b = 3*(uq-lepton)/4
    require(a == -R(4, 3)-21*x and b == -36-21*x, "charge mean")
    for u, d in ("UD", "NE"):
        qu, qd = [R(rows[s][0]["charge"]) for s in (u, d)]
        require((a*(qu-qd)+b*(qu**2-qd**2)).expand() ==
                (uq if u == "U" else lepton), "charge differences")
    pulse = prior["pulse"]["sectors"]
    w = {s: {k: R(val) for k, val in z["squared_edges"].items()} for s, z in pulse.items()}
    def level(s, i):
        v = rows[s][i]
        return v["K"]+x*v["slope"]
    c = sum(sign*sum(w[s].get("0"+str(i), 0)*level(s, i) for i in [1, 2])
            for sign, s in [(1, "D"), (-1, "U"), (-1, "E"), (1, "N")])
    # Dropping the positive cross term gives an upper bound for the scaled minor.
    bound = (c*(h[0]-h[2])-w["U"]["01"]*level("U", 1)**2
             -w["E"]["01"]*level("E", 1)**2).expand()
    require(all(u < 0 for u in Poly(bound.subs(x, x-1), x).all_coeffs()), "negative minor")
    return dict(linear=str(a), quadratic=str(b), curvature_00=str(c),
                scaled_minor_upper=str(bound), passive_only_possible=False)
