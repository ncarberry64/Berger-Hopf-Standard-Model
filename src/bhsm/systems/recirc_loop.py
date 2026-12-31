"""Closed angular response. Retain flight age, partial reflection and support recoil."""
from dataclasses import dataclass
from math import pi

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import make_interp_spline
from scipy.special import eval_jacobi

from .gap_metric import require

T = 2*pi


@dataclass
class Loop:
    q: np.ndarray      # Gram of functions at the face
    bulk: np.ndarray   # Gram averaged over flight age
    rot: np.ndarray    # generator of age translations
    k: np.ndarray      # angular harmonics in the face basis
    a: np.ndarray      # shift per normalized moment
    read: np.ndarray
    scale: float

    def rotation(self, t):
        """Translate the basis. Each nonconstant block has frequency 2m."""
        f = np.abs(self.rot).sum(axis=0)
        return np.diag(np.cos(f*t))+self.rot*np.sinc(f*t/pi)*t


def model(flux, gamma, degree=3, order=24, *, rigid_only=False):
    """Compress the full sky by integrating products of finite Fourier coefficients."""
    require(3 <= degree <= 9 and order >= 2*degree+6, "angular resolution")
    x, weight = np.polynomial.legendre.leggauss(order)
    # At rest T times the crossing measure is uniform in sqrt(y), s^2, azimuth.
    # Fold the two signs of s. Every column is odd in u and even in v.
    y = ((1+x[:, None, None])/2)**2
    s2 = (1+x[None, :, None])/2
    az = pi*(np.arange(2*order)+.5)/order
    u = np.sqrt(y*s2)
    v = np.sqrt((1-y)*(1-s2))*np.cos(az)
    rad = np.sqrt(1-s2)*np.sin(az)
    weights = np.outer(weight, weight)[:, :, None]/(8*order)
    scale = np.sqrt(6/gamma)
    base = u*u-v*v
    co, si = 2*y-1-base, 2*np.sqrt(y*(1-y))*rad
    # Keep the legacy column slot empty when no fitted incident sky is supplied.
    rows = [u, np.zeros_like(u) if rigid_only else -u*flux.odd(u*u)/scale]
    size = 2+degree*(degree+2)
    k = np.zeros((size, degree))
    rot = np.zeros((size, size))
    nodes = 2*pi*np.arange(2*degree+1)/(2*degree+1)
    z = [base+co*np.cos(t)+si*np.sin(t) for t in nodes]
    for j in range(1, degree+1):
        values = np.array([np.sqrt(2*(j+1))*u*eval_jacobi(j, 0, 1, h) for h in z])
        spec = np.fft.rfft(values, axis=0)/len(nodes)
        k[len(rows), j-1] = 1
        rows.append(spec[0].real)
        for m in range(1, j+1):
            i = len(rows)
            k[i, j-1] = 1
            rot[i+1, i], rot[i, i+1] = 2*m, -2*m
            rows.extend([2*spec[m].real, -2*spec[m].imag])
    table = np.stack([np.broadcast_to(col, base.shape).ravel() for col in rows])
    q = (table*np.broadcast_to(weights, base.shape).ravel())@table.T
    j = np.arange(1, degree+1)
    a = 3/(j*(j+2))
    read = np.zeros(degree)
    read[:3] = [-8/15, 8*np.sqrt(1.5)/35, 16/(35*np.sqrt(2))]
    loop = Loop(q, np.zeros_like(q), rot, k, a, read, scale)
    for t in nodes:
        p = loop.rotation(t/2)
        loop.bulk += (p.T@q@p)/len(nodes)
    require(np.max(abs(k.T@loop.bulk@k-np.eye(degree)/3)) < 1.e-11, "sky norm")
    require(max(abs(loop.bulk[0]@k)) < 1.e-11, "no rigid projection")
    require(abs(q[0, 0]-1/6) < 1.e-11 and (rigid_only or abs(q[0, 1]*scale+5) < 1.e-9),
            "initial angular budget")
    return loop


def steady(loop, inertia_ratio=1., compensation=1.):
    """Fraction of the original opposing nonrigid current held in the source."""
    require(0 < inertia_ratio < np.inf and 0 <= compensation <= 1, "inertia and compensation")
    k, g, a = loop.k, loop.bulk, loop.a
    inertia = inertia_ratio*g[0, 0]
    speed = g[0, 1]/(inertia+g[0, 0])
    field = -compensation*(k.T@g[:, 1])/(1/a+1/3)
    equilibrium = -k@field
    equilibrium[0] = speed
    return inertia, speed, equilibrium, loop.read@field/loop.scale


def target(loop, inertia_ratio=1.):
    """Equilibrium at the original angular budget and cheapest reversal of D."""
    inertia, speed, equilibrium, signal = steady(loop, inertia_ratio)
    k, g, a = loop.k, loop.bulk, loop.a
    dual = k@(a*loop.read/(1+a/3))/loop.scale
    compliance = loop.read@(a*(k.T@g@dual))/loop.scale
    reverse = -2*signal*dual/compliance
    return inertia, speed, equilibrium, signal, reverse, signal**2/(2*compliance)


def storage(loop, p, speed, inertia):
    """Quadratic perturbation cost for a translated polynomial sky and scalar speed."""
    moment = loop.k.T@loop.bulk@p
    return (p@loop.bulk@p+moment@(loop.a*moment)+inertia*speed**2)/2


def evolve(loop, eps=.25, inertia_ratio=1., reverse=False, cycles=6, cells=160):
    """Method of steps on exact flight intervals. No escape or imposed incident history."""
    require(0 <= eps <= 1 and cycles >= 1 and cells >= 16, "split and flight grid")
    q, g, r, k = loop.q, loop.bulk, loop.rot, loop.k
    n = len(q)
    inertia, speed, eq, signal, kick, barrier = target(loop, inertia_ratio)
    u, sky = np.eye(n)[:2]
    start = eq+kick if reverse else sky
    initial = speed if reverse else 0.
    cost = storage(loop, start-eq, initial-speed, inertia)
    grid = np.linspace(0, T, cells+1)
    response = (k*loop.a)@k.T
    # M, flight convolution b, speed, cumulative mixing cost and support work.
    state = np.r_[g@(start-sky), np.zeros(n), initial, 0., 0.]
    previous = None
    slices = []
    for turn in range(cycles):
        def incidence(t, z):
            field = response@z[:n]
            if previous is None:
                last, old = loop.rotation(-t)@start, 0.
            else:
                lag = previous(t)
                last, old = lag[:n], lag[n:]
            incoming = last-z[n:2*n]
            gap = incoming+field-u*z[-3]
            return field, old, incoming, gap

        def rhs(t, z):
            field, old, _, gap = incidence(t, z)
            force = q@gap
            transfer = 2*eps/T*force
            dz = np.empty_like(z)
            dz[:n] = -r@(z[:n]+g@field)-transfer
            dz[n:2*n] = r@(field-old-z[n:2*n])
            dz[-3:] = (transfer[0]/inertia, (1-eps)*gap@transfer, z[-3]*transfer[0])
            return dz

        sol = solve_ivp(rhs, (0., T), state, t_eval=grid, method="DOP853",
                        rtol=2.e-11, atol=2.e-13)
        require(sol.success, "closed return integration")
        traces = []
        for t, z in zip(grid, sol.y.T):
            field, _, incoming, gap = incidence(t, z)
            traces.append(np.r_[incoming-2*eps*gap, field])
        previous = make_interp_spline(grid, traces, k=5)
        slices.append(sol.y[:, :-1])
        state = sol.y[:, -1]
    history = np.column_stack([*slices, state])
    moments = history[:n]
    rate, mixed, work = history[-3:]
    angular = moments[0]+inertia*rate
    require(max(abs(angular)) < 1.e-10, "closed angular balance")
    require(max(abs(work-inertia*(rate**2-initial**2)/2)) < 1.e-10, "support work")
    reading = (loop.read*loop.a)@k.T@moments/loop.scale
    return dict(turns=np.arange(len(rate))/cells, speed=rate/speed, signal=reading/signal,
                work=work, budget=(cost-mixed)/barrier, cost=cost, barrier=barrier,
                final=previous, final_moment=state[:n], final_speed=rate[-1])


def reconstruct(loop, run, inertia_ratio=1.):
    """Rebuild the entire final population backwards in age using only the last pass."""
    n = len(loop.q)
    inertia, speed, eq, _, _, _ = target(loop, inertia_ratio)
    sky = np.eye(n)[1]
    zero = np.zeros(2*n+1)

    def flight(age, state):
        p = loop.rotation(age)
        lag = run["final"](T-age)
        now = lag[:n]-state[:n]
        dev = now-p@eq
        dz = np.empty_like(state)
        dz[:n] = loop.rot@(state[:n]+lag[n:])
        dz[n:2*n] = p.T@(loop.q@(now-sky))/T
        dz[-1] = dev@loop.q@dev/(2*T)
        return dz

    sol = solve_ivp(flight, (0., T), zero, method="DOP853", rtol=1.e-11, atol=1.e-13)
    require(sol.success, "age reconstruction")
    end = sol.y[:, -1]
    moment = end[n:2*n]
    field = loop.k.T@(moment-loop.bulk@(eq-sky))
    cost = end[-1]+(field@(loop.a*field)+inertia*(run["final_speed"]-speed)**2)/2
    return max(abs(moment-run["final_moment"])), abs(cost/run["barrier"]-run["budget"][-1])


def audit(flux, gamma, eta):
    """Small-skew closed comparison and independent reconstruction of its final state."""
    traces = {}
    for reverse, name in [(False, "launch"), (True, "reversal")]:
        low = evolve(model(flux, gamma), reverse=reverse, cells=160, cycles=8)
        loop = model(flux, gamma, 9)
        coarse = evolve(loop, reverse=reverse, cells=160, cycles=8)
        run = evolve(loop, reverse=reverse, cells=320, cycles=8)
        for key in ["signal", "speed", "work", "budget"]:
            require(max(abs(low[key]-coarse[key])) < 2.e-4, "angular refinement")
            require(max(abs(coarse[key]-run[key][::2])) < 2.e-7, "history refinement")
        m, b = reconstruct(loop, run)
        require(m < 1.e-8 and b < 1.e-7, "full age budget")
        require(min(run["budget"]) > 0 and max(np.diff(run["budget"])) < 1.e-9, "passivity")
        safe = np.where(run["budget"] < .98)[0][0]
        require(min(run["signal"][safe:]) > 0, "restored sign")
        traces[name] = dict(
            safe_by_turns=float(run["turns"][safe]),
            initial_cost=round(float(run["cost"]), 11),
            **{key: np.round(run[key][::8], 9).tolist()
               for key in ["signal", "speed", "work", "budget"]})
    inertia, speed, eq, signal, _, barrier = target(loop)
    rays = loop.scale*(loop.bulk@eq)[0]
    return dict(
        degree=9, fraction=.25, launch_at_rest=True, inertia_ratio=1,
        speed=round(float(speed/loop.scale), 13), signal=round(float(signal), 13),
        signal_without_opposing_current=float(steady(loop, compensation=0.)[-1])+0.,
        ray_momentum=round(float(rays), 10), support_momentum=round(float(inertia*speed*loop.scale), 10),
        support_work=round(float(inertia*speed**2/2), 12),
        pressure_component_floor=round(float(105*eta*signal**2/128), 15),
        sign_barrier=round(float(barrier), 11), turns=run["turns"][::8].round(5).tolist(),
        **traces, degree_3_to_9_change_below=.0002, history_160_to_320_change_below=2.e-7,
        final_moment_residual_below=1.e-8, final_budget_in_barriers_residual_below=1.e-7,
        angular_and_support_work_residual_below=1.e-10,
        coefficients="linear in sky asymmetry, quadratic for work, cost and pressure",
        fresh_incidence=False, physical_inertia_selected=False, seed_dynamics_included=False)
