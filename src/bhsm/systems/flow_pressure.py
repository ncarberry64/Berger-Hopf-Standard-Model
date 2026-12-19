"""Regular tip and pressure tests for a transmitted current on the frozen caps.

The inverse profiles are mathematical controls. No law selecting a transmission
or creating additional current is assumed. See docs/flow_pressure.md.
"""
import mpmath as mp

from .phase_bounds import check


def moments(ctx):
    """Integrals of (pi F/4)^a sin(x)^n cos(x)^m, by endpoint recurrence."""
    tables = {}

    def integral(a, n, m):
        check((a+n) % 2 == 0 and (a+m) % 2 == 1 and 0 <= a <= 3 and m > 0,
              "moment parity")
        if (a, m) not in tables:
            if a % 2:
                first = a*integral(a-1, 0, m+3)/(m+1)
            elif m == 1:
                first = ctx.mpf(1) if a == 0 else (ctx.pi/4)**2-2*integral(1, 1, 2)
            else:
                first = ((m-1)*integral(a, 0, m-2)
                         - (a*integral(a-1, 1, m+1) if a else 0))/m
            tables[a, m] = [first]
        table = tables[a, m]
        while len(table) <= n//2:
            j = 2*len(table)+a % 2
            extra = a*integral(a-1, j-1, m+3) if a else 0
            table.append(((j-1)*table[-1]+extra)/(j+m))
        return table[n//2]

    return integral


def _sum(*terms):
    result = {}
    for factor, poly in terms:
        for n, v in poly.items():
            result[n] = result.get(n, 0)+factor*v
    return {n: v for n, v in result.items() if v}


def _product(left, right):
    result = {}
    for i, a in left.items():
        for j, b in right.items():
            result[i+j] = result.get(i+j, 0)+a*b
    return result


def _deriv(poly, weight):
    """(1-s²)P'(s) - weight*s*P(s) for s=sin(x)."""
    return _sum((1, {i-1: i*v for i, v in poly.items() if i}),
                (-1, {i+1: (i+weight)*v for i, v in poly.items()}))


def basis():
    """Fields c^6 b(s). The first three equal (1-s^(2n))³."""
    def cutoff(n):
        row = {2*j: 1 for j in range(n)}
        return _product(_product(row, row), row)

    profiles = [cutoff(n) for n in (8, 16, 1)]+[{1024: 1}, {2048: 1}]
    result = []
    for b in profiles:
        d = _deriv(b, 6)
        e = _sum((4, b), (-1, _deriv(d, 6)))
        result.append((b, d, e))
    return result


def forms(ctx):
    """Enclose both linear observations and the static quadratic forms."""
    integral = moments(ctx)
    alpha = 16/ctx.pi**2
    zeta = 512*(43264-3675*ctx.pi**2)/(11025*ctx.pi**5)
    K = 15/(2*ctx.pi*zeta)
    A = 4*K*(integral(0, 0, 1)-alpha*integral(2, 0, 1))-5

    def mean(poly, a, m):
        return sum(v*integral(a, n, m) for n, v in poly.items())

    def weighted(poly, a, m):
        return mean(poly, a, m)-alpha*mean(poly, a+2, m)

    mass, tail, energy, pressure = [], [], [], []
    profiles = basis()
    for b, d, e in profiles:
        mass.append(4*weighted(b, 0, 5))
        tail.append(weighted(_product(e, {1: 1}), 1, 2)
                    +2*alpha*mean(_product(d, {1: 1}), 2, 5))
        erow, prow = [], []
        for y, h, _ in profiles:
            pair = _sum((1, _product(d, h)), (4, _product(b, y)))
            work = _sum((1, h), (1, _product({1: 1}, y)))
            erow.append(weighted(pair, 0, 11))
            prow.append(A*erow[-1]+alpha*mean(pair, 2, 11)
                        -weighted(_product(e, work), 1, 8)
                        -2*alpha*mean(_product(d, work), 2, 11))
        energy.append(erow)
        pressure.append(prow)
    return A, K, mass, tail, energy, pressure


def _dot(x, y):
    return sum(i*j for i, j in zip(x, y, strict=True))


def _bilinear(matrix, left, right):
    return _dot(left, [_dot(row, right) for row in matrix])


def _plus(x, a, y):
    return [i+a*j for i, j in zip(x, y, strict=True)]


def path(ctx, data, gain):
    """Enforce the two linear constraints, then the fixed field energy."""
    A, _, mass, tail, energy, pressure = data
    det = mass[0]*tail[1]-mass[1]*tail[0]
    check(det > 0, "independent tip tests")

    def lift(total, moment):
        return [(total*tail[1]-mass[1]*moment)/det,
                (mass[0]*moment-total*tail[0])/det, 0, 0, 0]

    base = lift(1, A)
    slack = gain-_bilinear(energy, base, base)
    check(slack > 0, "energy sphere empty")

    def tangent(vec):
        v = _plus(vec, -1, lift(_dot(mass, vec), _dot(tail, vec)))
        norm = ctx.sqrt(_bilinear(energy, v, v))
        check(norm > 0, "zero tangent")
        return [u/norm for u in v]

    center = tangent([0, 0, 1, 0, 0])
    edge = tangent([0, 0, 0, 1, -tail[3]/tail[4]])
    check(abs(_bilinear(energy, center, edge)) < 1, "collapsed arc")

    def evaluate(t):
        v = _plus(center, t, _plus(edge, -1, center))
        q = _bilinear(energy, v, v)
        ell = _bilinear(energy, base, v)
        radius = (ctx.sqrt(ell*ell+q*slack)-ell)/q
        coeff = _plus(base, radius, v)
        value = (_bilinear(pressure, base, base)
                 +radius*(_bilinear(pressure, base, v)+_bilinear(pressure, v, base))
                 +radius**2*_bilinear(pressure, v, v))
        return value, coeff

    return evaluate


def samples(coeff, K):
    """Transmitted derivative relative to the probability at specified depths."""
    values = []
    for c2 in (1, mp.mpf(1)/2, mp.mpf(1)/128, mp.mpf(1)/256,
               mp.mpf(1)/512, mp.mpf(1)/1024, mp.mpf(1)/2048):
        c, s = mp.sqrt(c2), mp.sqrt(1-c2)
        F = 2*(mp.acos(c)+s*c)/mp.pi
        lam = 1-F**2

        def evaluate(poly):
            return sum(v*s**n for n, v in poly.items())

        j = sum(u*c**5*(lam*evaluate(e)+8*F*c**3*evaluate(d)/mp.pi)
                for u, (_, d, e) in zip(coeff, basis(), strict=True))
        values.append(j/(K*c*lam**2))
    return values


def _display(x):
    return mp.nstr(x, 15)


def audit(prior, electron):
    """Check the archived controls, then ask what an unrestricted return costs."""
    cap = electron["results"]["electron"]
    source = prior["results"]["parent_support"]["normal"]
    saved = prior["results"]["separate_caps"]
    ref = cap["radial_comparison"][-1]
    check(saved["shared_static_gain"] == ref["gain"] and cap["kinetic_control_KF5"] == 1
          and cap["fixed_material_and_round_geometry"] and not cap["smooth_cartesian_tip"]
          and ref["dimension"] == source["basis_per_parity"] == 16, "cap controls")
    with mp.workdps(48):
        iv = type(mp.iv)()
        iv.dps = 58
        intervals = forms(iv)
        A, K = intervals[:2]
        check(K**2*iv.pi**2/64*5/4*128/315 < iv.mpf(".40"), "transmission bound")
        check(abs(A-iv.mpf(cap["moment_per_trace"])) < iv.mpf("1e-16"),
              "archived material response")
        gain = mp.mpf(ref["gain"])
        check(mp.mpf(".365") < gain < mp.mpf(".39")
              and abs(gain-mp.mpf(source["shape"]["static_gain"])) < mp.mpf("1e-9"),
              "archived transfer")
        arc = path(iv, intervals, iv.mpf([".365", ".39"]))
        top, bottom = arc(0)[0], arc(1)[0]
        check(top > 0 and bottom < -50, "regular pressure bracket")

        def midpoint(data):
            return [midpoint(t) for t in data] if isinstance(data, (tuple, list)) else mp.mpf(data.mid)

        data = midpoint(intervals)
        A, K, mass, tail, energy, _ = data
        evaluate = path(mp, data, gain)
        rows = {}
        for name in ("e", "mu", "tau", "joint"):
            record = source["rows"][name]
            trace, gamma = (mp.mpf(record[key]) for key in ("geometry_pressure", "field_source_norm"))
            # Each of two legs per family has |T3| <= 1/2 and |Y| <= 1.
            # Keep the one projected scalar gradient and the saved unit radius.
            joint = prior["results"]["joint_caps"]
            values = (joint["z_tau_mu_e"] if name == "joint"
                      else [saved["separate_families"][name]["stationary"]["z"]])
            count, S = len(values), sum(mp.mpf(z) for z in values)
            check(.7*count < S <= count, "positive charged branch")
            norm = ((count+S/4)**2/(8*mp.pi**2)
                    + (2*count+S/4)**2/(40*mp.pi**2/3))
            floor = A*trace-mp.mpf(".4")*norm
            check(floor > 0, "fixed charged inventory leaves a pressure deficit")
            target = -A*trace/gamma
            check(-50 < target < 0 and trace > 2 and gamma > 0, "archived stress and source")
            lo, hi = mp.mpf(0), mp.mpf(1)
            for _ in range(80):
                t = (lo+hi)/2
                value, coeff = evaluate(t)
                if value > target:
                    lo = t
                else:
                    hi = t
            signed = samples(coeff, K)
            residual = max(abs(_dot(mass, coeff)-1), abs(_dot(tail, coeff)-A),
                           abs(_bilinear(energy, coeff, coeff)-gain), abs(gamma*value+A*trace))
            check(residual < mp.mpf("1e-18") and min(signed) < 0 < max(signed),
                  "inverse test")
            rows[name] = {
                "pressure_trace": record["geometry_pressure"],
                "charged_pairs": count, "electric_only_peak_factor_ceiling": _display(count/S),
                "independent_channels_squared_load_ceiling": _display(norm),
                "charged_inventory_moment_floor": _display(floor),
                "source_norm": record["field_source_norm"],
                "unit_transmission_moment_floor": _display(A*trace-mp.mpf(".4")*gamma),
                "necessary_peak_factor_above": _display(mp.sqrt(-target/mp.mpf(".4"))),
                "target_moment_per_source_norm": _display(target),
                "inverse_arc_parameter": _display(t),
                "regular_field_coefficients": [mp.nstr(x, 30) for x in coeff],
                "sampled_min_multiplier": _display(min(signed)),
                "sampled_max_multiplier": _display(max(signed)),
            }
        return {
            "scope": "static round caps, material label transport, no extra stress or radial inertia",
            "material_factor": _display(A), "archived_gain": ref["gain"],
            "regular_profile_basis": ["(1-s^16)^3", "(1-s^32)^3", "c^6", "c^6 s^1024", "c^6 s^2048"],
            "gain_interval_for_bracket": ["0.365", "0.39"],
            "inverse_arc_start_moment_positive": True, "inverse_arc_end_moment_below": -50,
            "rows": rows,
            "arbitrary_signed_static_inverse_exists": True,
            "unit_transmission_sufficient_on_saved_probability": False,
            "odd_return_alone_removes_even_linear_tip": False,
            "transmission_selected_by_action": False, "full_pressure_closure": False,
            "parent_geometry_solved": False, "physical_prediction": False,
            "empirical_reference": None, "relative_error": None,
        }
