"""Reconstruct moving periodic candidates and check them with the time-domain solver."""
import numpy as np
from scipy.optimize import brentq

from .cycle_beat import matched
from .exchange_levels import Levels
from .gap_metric import require
from .motion_resonance import Fit
from .organize_flow import array, environment, number
from .preparation_force import Stresses
from .preparation_history import errors, history
from .preparation_waves import Waves
from .recirc_loop import T


def interior(plane, n):
    return np.linalg.solve(1j*n*np.eye(len(plane.rot))+plane.rot, -plane.rot@plane.k)


def prepare(levels, fit, solution, cells):
    """Populate both angular skies, tensor sky and departing traces from the radial solution."""
    t, c, p, v = solution
    freq = 6.5+.001*t[0]
    layer = levels.layer
    skin, m, r = layer.skin, layer.loop, layer.r
    w = Waves(layer)
    stress = Stresses(layer, subtract_reference=False)
    ngrid = 8*fit.K+1
    grid = T*np.arange(ngrid)/ngrid
    col = np.exp(-1j*np.outer(grid, fit.k))@c@levels.p.T
    angle = np.outer(grid, np.arange(fit.K+1))
    states = np.column_stack((col.real, col.imag, 2*np.cos(angle)@p-p[0], -2*np.sin(angle)@v))

    def series(y):
        return np.fft.rfft(y, axis=0)/ngrid
    drive = series([layer.sources(x)[2]/layer.unit for x in states])
    load = series([stress.evaluate(x, np.zeros(4))[0] for x in states])
    a, vel, rate = skin.steady(drive[0].real, layer.mass, layer.inventory)
    b = -layer.susceptibility@(layer.history+drive[0].real)
    left = layer.u*rate-m.k@a
    right = -layer.start-(~layer.mean)*(m.k@b)
    mobile = (abs(w.rot).sum(axis=0) > 0) | (w.split > 0)
    relax = -mobile[:, None].astype(float)*w.k
    strain = np.linalg.solve(np.diag(w.freq2)+w.gk.T@relax, -w.scale*load[0].real)
    tensor = relax@strain
    pos, strain_rate = np.zeros_like(vel), np.zeros(4)

    def depart(vel, a, d):
        return np.r_[skin.u@vel, -w.split*(w.k@d), a, d]
    trace = np.tile(depart(vel, a, strain), (cells+1, 1))
    extra = 0.
    for k in range(1, len(drive)):
        n = fit.n*k
        require(n > 2*layer.degree, "unresolved translating wave")
        u, h = interior(m, n), interior(w, n)
        direct = np.diag(1/m.a)-m.k.T@m.bulk@u
        velocity = (skin.k2/(n*n-skin.k2))[:, None]*skin.c
        f = np.linalg.solve(direct-layer.mass*skin.c.T@velocity, drive[k])
        g = np.linalg.solve(direct, -drive[k])
        vk = velocity@f
        dk = np.linalg.solve(np.diag(w.freq2-n*n)+w.gk.T@h, -w.scale*load[k])
        left += 2*(u@f).real
        right += 2*(u@g).real
        tensor += 2*(h@dk).real
        vel += 2*vk.real
        pos += 2*((vk+skin.c@f)/(1j*n)).real
        strain += 2*dk.real
        strain_rate += 2*(1j*n*dk).real
        miss, cut = skin.u@vk-u@f, -w.split*((h+w.k)@dk)
        extra += np.vdot(miss, m.q@miss).real+np.vdot(cut, w.q@cut).real
        trace += 2*np.outer(np.exp(1j*n*np.linspace(0., T, cells+1)), depart(vk, f, dk)).real
    sky = .5*(left@m.bulk@left+right@m.bulk@right+tensor@w.bulk@tensor)+extra
    state = np.r_[states[0], m.bulk@left, m.bulk@right, np.zeros(len(left)), pos, vel,
                  strain, strain_rate, w.bulk@tensor, np.zeros(w.n), 0., 0., sky, 0., 0.]
    model = dict(winding=r.a.n, radial_order=r.a.order, degree=layer.degree, mass=layer.mass,
                 scale=m.scale, mu=r.a.mu, cells=cells, eps=.25, strains=True, rigid_only=True)
    return dict(state=state.tolist(), model=model, trace=trace.tolist(), turns=0), freq, extra


def launch(levels, init, tol, cycles=1):
    layer = levels.layer
    out = {}
    h = history(layer, cycles=cycles, cells=init["model"]["cells"], tol=tol,
                resume=init, free_launch=matched(layer), save=out)
    stats = errors(layer, h)
    require(max(stats.values()) < 1.e-7, "reconstructed balance")
    return h, out, stats


def check(levels, init, freq, tol, cycles=1):
    h, out, stats = launch(levels, init, tol, cycles)
    layer = levels.layer
    first, last = map(lambda x: np.array(x["state"]), (init, out))
    size = layer.r.size
    expected = np.exp(-1j*freq*T*cycles)*levels.amplitudes(first[:layer.size])
    observed = levels.amplitudes(last[:layer.size])
    dist = last-first
    # Rigid orientation is cyclic. The material can rotate each trip.
    angle = layer.size+3*layer.n
    dist[angle] = 0.
    return dict(cells=init["model"]["cells"], cycles=cycles,
                column_error=number(np.linalg.norm(observed-expected)),
                max_state_error=number(max(abs(dist[2*size:-5]))),
                trace_error=number(np.max(abs(np.array(out["trace"])-init["trace"]))),
                energy=number(h["total"][0]), mean_source=number(h["current"][:-1].mean()),
                min_contrast=number(min(h["contrast"])), max_contrast=number(max(h["contrast"])),
                contact=number(h["cut"][-1]), shear=number(h["shear"][-1]),
                checks={k: number(v) for k, v in stats.items()})


def tilt(levels, init, magnitude):
    """Change one nonrigid velocity at fixed inventories. Match energy with a charged rotation."""
    layer = levels.layer
    raw = np.array(init["state"])
    r, skin, w = layer.r, layer.skin, Waves(layer)
    n = layer.n
    start = layer.size
    index = start+3*n+len(skin.k2)
    v = raw[index:index+len(skin.k2)]
    d = w.scale*raw[index+len(v):index+len(v)+4]
    stress = Stresses(layer, subtract_reference=False)
    left, right = raw[start:start+n], raw[start+n:start+2*n]

    def shift(x, vel):
        return layer.shifted(layer.sources(x)[2], left, right, vel)

    def cost(x, vel):
        a, b = shift(x, vel)
        load = stress.evaluate(x, d)[0]
        return (layer.bare(x)+d@load+layer.mass*(vel@vel)/2
                +((a*a+b*b)@(1/layer.loop.a))/2)

    x = raw[:start]
    a, b = shift(x, v)
    dx = layer.rate(x, layer.sources(x), (a-b)/layer.unit)+stress.evaluate(x, d)[1]
    c = x[:r.size]
    require(np.linalg.norm(x[r.size:2*r.size]) < 1.e-12, "real section")
    hc = -dx[r.size:2*r.size]
    grad = hc-c*(c@hc)/(c@c)
    speed = np.linalg.norm(grad)
    direction = grad*(np.linalg.norm(c)/speed)
    base = cost(x, v)
    new_v = v.copy()
    new_v[1] += magnitude

    def rotate(theta):
        return np.r_[np.cos(theta)*c+np.sin(theta)*direction, x[r.size:]]

    def diff(theta):
        return cost(rotate(theta), new_v)-base
    theta = brentq(diff, -.01, .01, xtol=2.e-16)
    changed = raw.copy()
    changed[:start] = rotate(theta)
    changed[index:index+len(v)] = new_v
    mismatch = skin.u@(new_v-v)
    rate = .375*(mismatch@layer.loop.q@mismatch)/T
    require(abs(diff(theta)) < 1.e-12 and speed > 1 and rate > 0, "equal energy disturbance")
    return dict(init, state=changed.tolist()), dict(speed=number(speed), theta=number(theta),
                                                   cost_change=number(diff(theta)),
                                                   initial_rate=number(rate))


def disturb(levels, init, amplitude):
    x, result = tilt(levels, init, amplitude)
    h, _, errors_ = launch(levels, x, 2.e-12)
    result.update(amplitude=amplitude, energy=number(h["total"][0]), contact=number(h["cut"][-1]),
                  shear=number(h["shear"][-1]), contrast=number(min(h["contrast"])),
                  work_error=number(errors_["budget"]), angular=number(errors_["angular"]))
    require(result["contact"] > 100*result["work_error"], "mixing resolved after disturbance")
    return result


def audit(electron, candidates):
    results = {}
    for n in (16, 20, 22):
        levels = Levels(environment(electron, 5, 7 if n == 16 else 9, 10))
        branch = candidates[str(n)]
        coeff = branch["coefficients"]
        fit = Fit(levels, n=n, K=coeff["k"])
        require(coeff["levels"] == array(levels.e), "same free basis")
        solution = ([(coeff["nu"]-6.5)*1000], np.array(coeff["column"]),
                    np.array(coeff["potential"]), np.array(coeff["speed"]))
        runs = []
        for cells in ((192, 384, 768) if n == 16 else (384,)):
            state, freq, extra = prepare(levels, fit, solution, cells)
            runs.append(check(levels, state, freq, 2.e-12))
            if cells == 384 and n == 16:
                disturbances = [disturb(levels, state, a) for a in (.01, .005, -.005)]
        last = runs[-1]
        require(abs(last["energy"]-branch["live"]) < 2.e-7 and last["column_error"] < 1.e-9 and last["max_state_error"] < 1.e-8
                and last["min_contrast"] > 0 and last["contact"]+last["shear"] < 1.e-16,
                "independent moving return")
        results[str(n)] = dict(degree=levels.layer.degree, frequency=number(freq),
                               extra_sky_energy=number(extra), checks=runs)
    return dict(branches=results, equal_energy=disturbances, basin_proved=False,
                numerical_candidates=True)
