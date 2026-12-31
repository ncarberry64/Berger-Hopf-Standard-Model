"""Axial angular transport with a free local mismatch on the stationary carrier."""
from dataclasses import replace

import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.linalg import block_diag

from . import mixed_induction as mi, renewal_stress as rs
from . import return_contact as rc, renewal_profile as pr
from .gap_metric import require


CUT = np.pi/8


def cross(a, b):
    return a[:, 0]*b[:, 1]-a[:, 1]*b[:, 0]


class Evolution:
    """Field and contact Hamiltonian on a fixed axisymmetric material and metric."""

    def __init__(self, sol):
        self.sol = sol
        pat = sol.contact
        c = self.c = pat.caps
        h, self.k, self.read = pat.samples()
        self.zeta, self.rate = pat.ratio, pat.omega
        self.start = pat.pose
        s, p = np.cos(c.x), c.weight/sol.dx
        self.layer = pat.layer
        self.h = h
        self.M, self.K = [], []
        for axis in (0, 2):
            a = h[:, axis]**2
            self.M.append((c.basis*(c.weight*a))@c.basis.T)
            self.K.append(((c.slope*(c.weight/a))@c.slope.T
                           +4*(c.basis*(c.weight*a/s**2))@c.basis.T)/self.zeta**2)
        self.inertia = 2*np.pi**2*pat.r*self.zeta**2
        weight = p*s**4*h[:, 2]**2
        integral = pr.tails(c.x, len(c.x)//2, power=3*pr.K+2)*p
        self.shift = np.sqrt(8*sol.dx/(self.inertia*weight))[:, None]*integral
        self.inside = -CubicSpline(c.x, integral)(CUT)
        self.inside += c.weight
        self.mass = self.inside@self.layer
        self.B = c.basis.T
        self.W = sol.dx*sol.material.P
        self.frame_B = (2*self.W[:, None]*h/(self.zeta*s[:, None])).T@self.B
        self.frame_E = -(self.W[:, None]*h).T@self.B

    def load(self, state):
        q, y, v, z, u, *_ = rc.unpack(state)
        return (self.layer*(mi.expect(q, mi.S[2])/2)
                +cross(self.B@y, self.B@v)+cross(self.B@z, self.B@u))

    def frame(self, state):
        _, y, v, *_ = rc.unpack(state)
        return np.stack([np.diag(self.frame_B@y), np.diag(self.frame_E@v)])

    def energy(self, state):
        h0 = rs.pressure(replace(self.sol.contact, pose=state))[0]
        value = self.shift@self.load(state)
        return h0+.5*(value@value)

    def gradient(self, y, v, a, j, rot):
        dy = np.empty_like(y)
        dv = np.empty_like(y)
        dy[:, :2] = self.M[0]@v[:, :2]
        dv[:, :2] = -self.K[0]@y[:, :2]
        dy[:, 2] = self.M[1]@v[:, 2]
        dv[:, 2] = -self.K[1]@y[:, 2]
        dy += (rot@y)@mi.TURN.T
        dv += (rot@v)@mi.TURN.T+a*j
        return dy, dv

    def derivative(self, t, state):
        c = self.c
        q, y, v, z, u, scalar, speed = rc.unpack(state)
        G, H = self.read
        a, b = (y*G).sum(axis=0), (z*H).sum(axis=0)
        rho, ell = scalar/rc.SCALE, mi.expect(q, mi.T)/2
        L = self.load(state)
        grad = self.shift.T@(self.shift@L)
        ham = (rc.hamiltonian(c, ell, rho, a, b)+(self.k-mi.K)*mi.T
               +(self.layer@grad-self.rate)*mi.S[2]/2)
        rot = (c.basis*grad)@self.B-self.rate*np.eye(len(y))
        dy, dv = self.gradient(y, v, G, -mi.expect(q, mi.Q), rot)
        jn = mi.expect(q, rc.NEUTRAL)-c.inertia*(1+rho)**2*b/4
        dz, du = self.gradient(z, u, H, jn, rot)
        return rc.pack(-1j*(ham@q-q@ham), dy, dv, dz, du, speed,
                       rc.SCALE*rc.acceleration(c, q, ell, rho, b))

    def velocity_problem(self):
        """Maximize the axial generator inside CUT with zero net change."""
        q, y, _, z, *_ = rc.unpack(self.start)
        columns = np.hstack([(self.B@a[:, 0])[:, None]*self.B for a in (y, z)])
        cut = self.inside@columns
        net = self.c.weight@columns
        op = self.shift@columns
        metric = block_diag(*([self.M[0]]*2))+op.T@op
        f, g = np.linalg.solve(metric, np.stack([cut, net]).T).T
        projected = f-g*(net@f)/(net@g)
        return projected, cut, net, metric

    def launch(self, excess, sign, kind):
        state = self.start.copy()
        _, y, v, _, u, *_ = rc.unpack(state)
        if kind == "parallel":
            packet = self.c.basis@(self.c.weight*np.cos(self.c.x)**32/self.h[:, 0]**2
                                   *(self.B@y[:, 0]))
            v[:, 0] += sign*packet*np.sqrt(2*excess/(packet@self.M[0]@packet))
        else:
            direction, _, net, metric = self.velocity_problem()
            if kind == "smooth":
                a = self.c.weight*np.cos(self.c.x)**32
                direction = np.r_[self.c.basis@(a*(self.B@y[:, 0])), np.zeros(len(y))]
                direction[:len(y)] -= y[:, 0]*(net@direction)/(net[:len(y)]@y[:, 0])
            elif kind != "optimal":
                raise ValueError("unknown launch")
            delta = sign*direction*np.sqrt(2*excess/(direction@metric@direction))
            v[:, 1] += delta[:len(y)]
            u[:, 1] += delta[len(y):]
        return state

def speed_bounds(ev, maximum):
    """Analytic interpolation bound for the two averaged columns in rotating axes."""
    dual = lambda a, m: np.sqrt(a@np.linalg.solve(m, a))
    G, H = ev.read
    ga = max(dual(G[:, i], ev.K[i//2]) for i in range(3))
    gb = max(dual(H[:, i], ev.K[i//2]) for i in range(3))
    c = ev.c
    # Bootstrap below positive field norm 5 and scalar modulus between 0 and 2.
    bound = 2*(ev.k+2*c.mu)+5*(2*ga+.75*gb)
    ceiling = maximum+bound
    radius = np.sqrt(2*ceiling)
    require(radius < 5 and c.inertia*c.stiffness/4 > ceiling, "energy trapping region")

    def rows(i):
        m, d = ev.M[i//2], ev.K[i//2]
        u, v = ev.frame_B[i], ev.frame_E[i]
        return [dual(m@u, m), dual(d@v, d), abs(v@G[:, i]), dual(u,d), dual(v,m)]

    b, e, force, ub, ue = np.max([rows(i) for i in range(3)], axis=0)
    def phase(a, mat):
        L = np.linalg.cholesky(mat)
        table = ev.shift@((ev.B@a)[:, None]*ev.B)
        return np.linalg.norm(np.linalg.solve(L, table.T), 2)
    tb = phase(ev.frame_B[0], ev.K[0])
    te = phase(ev.frame_E[0], ev.M[0])
    speed_b = radius*(b+abs(ev.rate)*ub)+ceiling*tb
    speed_e = radius*(e+abs(ev.rate)*ue)+ceiling*te+2*force
    return radius, np.hypot(speed_b, speed_e)

def trajectory(ev, excess, sign, kind, steps=768, accuracy=1.):
    """Four turns in the rotating axes. Do not reset any field or occupation."""
    start = ev.launch(excess, sign, kind)
    times = np.linspace(0., 8*np.pi/abs(ev.rate), steps+1)
    orbit = solve_ivp(ev.derivative, (0, times[-1]), start, t_eval=times,
                      rtol=2.e-9*accuracy, atol=1.e-11*accuracy, method="DOP853")
    require(orbit.success, "coupled relative evolution")
    ref = ev.frame(ev.start)
    gram = ref@ref.T
    results = []
    for state in orbit.y.T:
        pair = ev.frame(state)
        q = rc.unpack(state)[0]
        load = ev.load(state)
        costs = ev.shift@load
        value = ev.energy(state)
        results.append([value, ev.c.weight@load, np.trace(q).real,
                        np.linalg.norm(q@q@q-q), np.linalg.norm(pair-ref),
                        np.linalg.norm(pair@pair.T-gram), ev.inside@load,
                        .5*(costs@costs)/excess, np.linalg.svd(pair, compute_uv=False)[-1],
                        np.linalg.norm(pair[1]), mi.expect(q, mi.S[2])/2])
    rows = np.array(results).T
    energy, L, charge, spectrum, distance, err, cut, share, rank, electric, sz = rows
    require(abs(energy[0]-ev.energy(ev.start)-excess) < 1.e-11 and
            np.ptp(energy) < 3.e-10 and max(abs(L)) < 2.e-9 and
            max(abs(charge)) < 1.e-11 and max(spectrum) < 2.e-9, "conserved quantities")
    return times, rows


def describe(ev, times, rows, speed):
    energy, _, _, _, dist, err, cut, share, rank, electric, sz = rows
    gap = speed*times[1]/2
    deviation = max(dist)+gap
    singular = np.linalg.svd(ev.frame(ev.start), compute_uv=False)[-1]
    require(deviation < singular and max(abs(cut)) < .02, "persistent projected orientation")
    require(share.max() > .001 and min(cut) < 0 < max(cut), "alternating differential")
    return dict(worst_energy_drift=float("%.3g" % np.ptp(energy)),
                sampled_minimum_frame_singular=round(min(rank), 8),
                maximum_frame_distance=round(max(dist), 8),
                continuous_margin_before_integration_error=round(singular-deviation, 8),
                sampled_minimum_electric_norm=round(min(electric), 8),
                signed_rotation_range=np.round([min(sz), max(sz)], 9).tolist(),
                net_inner_angular_range=np.round([min(cut), max(cut)], 9).tolist(),
                maximum_shift_fraction=round(max(share), 9),
                minimum_relative_shape_error=round(min(err)/err[0], 8),
                final_relative_shape_error=round(err[-1]/err[0], 8),
                samples=dict(cut=cut[::4].round(9).tolist(),
                             error=(err[::4]/err[0]).round(8).tolist(),
                             shift=share[::4].round(9).tolist()))


def reverse(state):
    """Proper half turn about the first axis, including the internal action."""
    q, *parts, scalar, speed = rc.unpack(state)
    return rc.pack(mi.S[0]@q@mi.S[0], *(a*np.array([1., -1., -1.]) for a in parts),
                   scalar, speed)


def verify_reversal(ev, state):
    flipped = reverse(state)
    mirror = Evolution(ev.sol)
    mirror.rate = -ev.rate
    require(abs(ev.energy(state)-mirror.energy(flipped)) < 1.e-10 and
            max(abs(ev.load(state)+mirror.load(flipped))) < 1.e-10 and
            max(abs(reverse(ev.derivative(0., state))-mirror.derivative(0., flipped))) < 1.e-7,
            "reversed rotation, same twist and charge")


def audit(renewal, sol, base):
    from .differential_lag import branch
    from .differential_spin import frame
    energy = max(d["energy"] for d in renewal["results"]["profile"]["impulses"])
    records = {}
    runs = {}
    for eps in (0., .01, -.01):
        example = base if not eps else branch(base, eps)
        ev = Evolution(example)
        require(np.max(abs(frame(example, ev.start).T-ev.frame(ev.start))) < 1.e-10,
                "same frame")
        _, speed = speed_bounds(ev, 5.1)
        require(speed < 37. and ev.energy(ev.start)+energy < 5.1, "interpolation constants")
        for kind, sign in [("smooth", 1), ("parallel", 1), ("smooth", -1), ("parallel", -1)]:
            key = str(eps)+"_"+kind+("_plus" if sign == 1 else "_minus")
            verify_reversal(ev, ev.launch(energy, sign, kind))
            times, rows = trajectory(ev, energy, sign, kind)
            readings = describe(ev, times, rows, 37.)
            readings["initial_background_cut"] = round(ev.inside@ev.load(ev.start), 10)
            readings["mean_inner_generator"] = round(float(np.trapezoid(rows[6], times)/times[-1]), 9)
            if eps and sign == 1:
                runs[key] = rows
            if eps != .01 or sign != 1:
                del readings["samples"]
            records[key] = readings
    errors = []
    for eps in (-.01, .01):
        refined = Evolution(branch(sol, eps, 28))
        for kind in ("parallel", "smooth"):
            ref = runs[str(eps)+"_"+kind+"_plus"]
            _, fine = trajectory(refined, energy, 1, kind, 1536, .1)
            errors.append([np.max(abs(ref[6]-fine[6, ::2])),
                           np.max(abs(ref[5]/ref[5, 0]-fine[5, ::2]/fine[5, 0]))])
    delta = np.max(errors, axis=0)
    require(delta[0] < 1.e-7 and delta[1] < 1.e-5, "refined transport")
    return dict(status="conditional nonlinear evolution on three held supports",
                assumptions=["axial shift from the weighted constraint", "fixed material in each run",
                             "larger saved impulse", "two wave directions and live signed state and scalar",
                             "time interpolation assumes reliable numerical nodes"],
                turns=np.linspace(0., 4., 193).tolist(), histories=records, excess=energy,
                refined_cut_difference=float("%.4g" % delta[0]),
                refined_shape_ratio_difference=float("%.4g" % delta[1]),
                samples_per_turn=192, rotating_frame_speed_below=37.,
                opposite_generator_same_charge=True, electric_unit_generated=False,
                empirical_reference=None, relative_error=None, physical_prediction=False,
                recovery_established=False)
