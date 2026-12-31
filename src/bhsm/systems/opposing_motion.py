"""Reciprocal angular feedback with transmitted and returning sectors."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import make_interp_spline

from .gap_metric import require
from .recirc_loop import T


def budget(pair, preparation):
    """Initial combined Hamiltonian and ray quadratic cost for a polynomial preparation."""
    state, left, right, speed = preparation
    m = pair.loop
    first, second = pair.fields(pair.sources(state)[2], m.bulk@left, m.bulk@right)
    sky = (left@m.bulk@left+right@m.bulk@right)/2
    support = pair.mass*speed**2/2
    return pair.bare(state)+sky+support+.5*((first**2+second**2)@(1/m.a))


def evolve(pair, kind, cycles=2, cells=256, eps=.25, tol=1.e-9):
    """Use the same cut and Fourier transport as recirc_loop, now with a moving source."""
    m, r = pair.loop, pair.r
    require(0 <= eps <= 1 and cycles >= 1 and cells >= 32, "split and time resolution")
    initial = pair.initial(kind)
    x0, l0, r0, speed = initial
    reference, level, _ = pair.solve()
    c0 = reference[:r.size]
    n, size = pair.n, pair.size
    g, k, rot, q = m.bulk, m.k, m.rot, m.q
    gk, rk = g@k, rot@k
    grid = np.linspace(0., T, cells+1)
    # absolute moments, flight integral, support speed, cut loss, ray cost, work on pair
    state = np.r_[x0, g@l0, g@r0, np.zeros(n), speed, 0., (l0@g@l0+r0@g@r0)/2, 0.]
    previous = None
    samples = []
    for turn in range(cycles):
        def read(t, z):
            x = z[:size]
            l, b, memory = z[size:-4].reshape(3, n)
            source = pair.sources(x)
            first, second = pair.fields(source[2], l, b)
            if previous is None:
                past, old = m.rotation(-t)@l0, 0.
            else:
                lag = previous(t)
                past, old = lag[:n], lag[n:]
            incoming = past-memory
            gap = incoming+k@first-pair.u*z[-4]
            return x, l, b, memory, source, first, second, old, incoming, gap

        def rhs(t, z):
            x, l, b, memory, source, first, second, old, incoming, gap = read(t, z)
            shift = (first-second)/pair.unit
            # A common phase has no effect on any source, charge or energy.
            dx = pair.rate(x, source, shift, level)
            jump = (2*eps/T)*(q@gap)
            dz = np.empty_like(z)
            dz[:size] = dx
            a, d, f = dz[size:-4].reshape(3, n)
            a[:] = -rot@(l+gk@first)-jump
            d[:] = -rot@(b+gk@second)
            f[:] = rk@(first-old)-rot@memory
            dz[-4] = jump[0]/pair.mass
            dz[-3] = (1-eps)*(gap@jump)
            dz[-2] = -(l@rk@first+b@rk@second)-(incoming-eps*gap)@jump
            # Power -shift . dJ/dt from the angular vertex, independent of bare energy.
            re, im, p, v = r.unpack(x)
            dre, dim, dp, _ = r.unpack(dx)
            cross = np.einsum("j,jkl->kl", shift, pair.cross)
            op = (shift@pair.flat[pair.cols[1]:]+(cross@p)@pair.flat[:pair.cols[0]])
            op = op.reshape(r.base.shape)
            dz[-1] = -4*(dre@op@re+dim@op@im)-source[0]@cross@dp
            return dz

        sol = solve_ivp(rhs, (0., T), state, method="DOP853", t_eval=grid,
                        rtol=tol, atol=tol*1.e-4)
        require(sol.success, "joint delayed response")
        trace = []
        for h, (t, z) in enumerate(zip(grid, sol.y.T)):
            x, l, b, _, source, first, second, _, incoming, gap = read(t, z)
            trace.append(np.concatenate((incoming-2*eps*gap, first)))
            if turn and h == 0:
                continue
            re, im, p, v = r.unpack(x)
            norm = re@re+im@im
            field = .5*((first**2+second**2)@(1/m.a))
            bare = pair.bare(x)
            s, loss, sky, work = z[-4:]
            total = bare+field+pair.mass*s*s/2+sky+loss
            contrast = norm-2*(re@r.mass@re+im@r.mass@im)
            rho = source[0]
            em = (p@(r.omega2*p)+v@v)/r.a.lam+.5*r.a.lam*(rho@(rho/r.gauss))
            samples.append([turn+h/cells, norm, source[2][0], contrast, em,
                            m.read@(first+second)/m.scale, (re@c0)**2+(im@c0)**2,
                            loss, work, bare, total, l[0]+pair.mass*s, b[0], sky,
                            m.read@(pair.static*(source[2]/pair.unit))/m.scale])
        previous = make_interp_spline(grid, trace, k=5)
        state = sol.y[:, -1]
    keys = "turns norm moment charge em signal share loss work bare total left right sky drive"
    result = dict(zip(keys.split(), np.array(samples).T))
    return result


def checks(pair, data):
    """Check conservation, angular recoil and the independently integrated exchange."""
    return dict(norm=max(abs(data["norm"]-1)),
                work=max(abs(data["bare"]-data["bare"][0]-data["work"])),
                total=max(abs(data["total"]-data["total"][0])),
                angular=max(max(abs(pair.loop.scale*data["left"]+5)),
                            max(abs(pair.loop.scale*data["right"]-5))))


def compact(x):
    return round(float(x), 10)+0.


def record(pair, kind, cycles, cells=384, tol=5.e-11):
    """Support work and costs are optical model quantities, not particle energies."""
    data = evolve(pair, kind, cycles, cells, tol=tol)
    err = checks(pair, data)
    require(err["norm"] < 1.e-8 and err["angular"] < 1.e-9
            and max(err.values()) < 1.e-7, "norm, recoil, work and budget")
    require(min(data["sky"]) >= 0 and min(np.diff(data["loss"])) >= -1.e-10,
            "positive ray cost and contact loss")
    gap = budget(pair, pair.initial(kind))-budget(pair, pair.initial("steady"))
    require(abs(data["total"][0]-budget(pair, pair.initial(kind))) < 1.e-10, "launch budget")
    scales = ("moment", "charge", "em", "signal", "share", "drive", "work")
    intervals = {key: [compact(f(data[key])) for f in (min, max)] for key in scales}
    endpoint = {key: compact(data[key][-1]) for key in scales}
    trace = {key: np.round(data[key][::cells//64], 9).tolist()
             for key in ["turns", "moment", "charge", "signal", "share", "loss", "drive"]}
    report = dict(cycles=cycles, cells=cells, initial_excess=compact(gap), sampled=intervals,
                  loss_after_one=compact(data["loss"][cells]), loss_end=compact(data["loss"][-1]),
                  final_period_signal=[compact(f(data["signal"][-cells-1:])) for f in (min, max)],
                  endpoint=endpoint, trace=trace)
    return data, report


def audit(electron, flux, gamma):
    from .opposing_pair import Pair, saddle
    from .recirc_loop import model
    main = model(flux, gamma, degree=7)
    fine = model(flux, gamma, degree=9)
    equilibria, histories = {}, {}
    for saved, name in [(False, "rigid"), (True, "inherited")]:
        pair = Pair(electron, main, order=10, saved=saved)
        refined = Pair(electron, fine, order=12, saved=saved)
        state, level, count = pair.solve()
        reading = pair.report(state)
        check = refined.report(refined.solve()[0])
        require(max(abs(v-check[k]) for k, v in reading.items()) < 1.e-8, "stationary refinement")
        a, b, _ = saddle(pair)
        require(a < 0 <= b, "lower cost direction")
        equilibria[name] = dict(iterations=count, level=compact(level),
                                lower_direction=[compact(a), compact(b)],
                                **{k: compact(v) for k, v in reading.items()})
        data, histories[name+"_reverse"] = record(pair, "reverse", 8)
        require(max(abs(data["signal"][-385:]/reading["signal"]-1)) < .02,
                "final period of reversal")
        if saved:
            continue
        for kind in ["bare", "push"]:
            _, histories[kind] = record(pair, kind, 8)
        neutral, _ = record(pair, "neutral", 4, 192, 2.e-10)
        refined_data, histories["neutral"] = record(refined, "neutral", 4)
        for key, bound in [("moment", .003), ("charge", .0003), ("share", .00001),
                           ("signal", 2.e-7), ("loss", .00001), ("work", .00005)]:
            require(max(abs(neutral[key]-refined_data[key][::2])) < bound, "refinement "+key)
        test = histories["neutral"]
        require(test["loss_after_one"] > test["initial_excess"] > 0, "loss excludes target")
    require(equilibria["rigid"]["signal"] > 0 > equilibria["inherited"]["signal"],
            "conserved second-plane means change the sign")
    return dict(equilibria=equilibria, runs=histories, eps=.25, inertia_ratio=1,
                orders=[7, 10], neutral_orders=[9, 12], steady_refinement_below=1.e-8,
                neutral_signal_refinement_below=2.e-7, angular_residual_below=1.e-9,
                norm_residual_below=1.e-8, work_and_total_residual_below=1.e-7,
                unrestricted_attraction=False, physical_capture_derived=False)
