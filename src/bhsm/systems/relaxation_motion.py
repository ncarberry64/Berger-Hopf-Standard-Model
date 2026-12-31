"""Live material and axial geometry with charged columns, Gauss response and two wave sectors."""
import numpy as np
from scipy.sparse import block_diag, vstack

from . import localization_motion as lm, mixed_induction as mi, return_contact as rc
from . import relaxation_transverse as rt
from .relaxation_frame import Frame
from .gap_metric import require


def operators(limit):
    """Derivatives of the angular Hamiltonian in the two principal speeds and connection."""
    parts = [[], [], []]
    for n in range(limit+1):
        d = n+1
        m = np.arange(d)-n/2
        up = np.diag(np.sqrt((n/2-m[:-1])*(n/2+m[:-1]+1)), -1)
        terms = [np.kron(up+up.T, mi.Q[0])+np.kron((up-up.T)/1j, mi.Q[1]),
                 np.kron(np.diag(2*m), mi.Q[2]), np.kron(np.eye(d), mi.T)]
        for p, term in zip(parts, terms):
            p.extend([term]*d)
    return vstack([block_diag(p) for p in parts], format="csr")


def add(a, b, dt):
    return tuple(x+dt*y for x, y in zip(a, b))


class Response:
    """One rotating Hamiltonian with canonical surface variables."""
    def __init__(self, chart, limit, steps, levels=6, support="relative", frame=6):
        self.chart = chart
        self.support = support
        model = chart.model
        self.sol = sol = model.sol
        self.dt = np.pi/steps
        self.omega = sol.contact.omega
        self.grid = lm.Transform(limit, np.zeros((2*limit+1,)*2))
        self.index = model.table(lm.modes(2*limit))
        self.flow = lm.Transport(sol, self.grid, self.dt)
        self.waves = rt.Waves(sol, limit, levels)
        self.ops = operators(limit)
        self.frame = Frame(sol, limit, frame)
        self.pick = [0, 0, 1]
        self.base = model.zero
        self.A0 = model.y0*np.array([self.base[8], 0., 0.])

        self.bath = None
        self.pressure = 0.
        require(support in ("relative", "unloaded", "held"), "parent support")
        if support == "relative":
            force = self.rhs(self.initial("uniform"))[1][2:4]
            self.pressure = -force[0]/chart.at([0., 0.])[1, 13]

    def initial(self, launch, center=(0., 0.)):
        model = self.chart.model
        state = lm.initial(self.sol, self.grid.labels, launch == "apart")
        if launch == "uniform":
            state[1:] = 0.
            state /= np.tile(np.linalg.norm(state.reshape(-1, 2), axis=0), 4)
        mech = np.r_[center, 0., 0., model.y0, 0., 0., 0., model.p0, 0.]
        return state, mech, *self.waves.zero()

    def linear(self, z):
        state, m, q, p = z
        return self.flow.linear(state), m, *self.waves.linear(q, p, self.dt/2)

    def state_terms(self, state):
        x = state.reshape(-1, 2)
        actions = (self.ops@x).reshape(3, -1, 2)
        moments = np.einsum("ij,kij,j->k", x.conj(), actions, [1, -1]).real
        Q = np.einsum("kab,ibj->kiaj", mi.Q, x.reshape(-1, 4, 2)).reshape(actions.shape)
        current = np.einsum("ij,kij,j->k", x.conj(), Q, [1, -1]).real
        return moments, current, actions, Q

    def rhs(self, z, measure=False):
        state, m, q, p = z
        coord, mom, y, v = m[:2], m[2:4], m[4:7], m[7:]
        a, da, db = self.chart.at(coord)
        vdot = a[4:6][self.pick]*v
        ky = a[6:8][self.pick]*y
        g = a[8:10][self.pick]
        A = g*y
        moments, current, actions, Q = self.state_terms(state)
        psi, charge, c, _ = self.grid.fields(state)
        kernel = a[18:][self.index]
        kernel[0] = 0.
        potential = kernel[:, None]*c
        phi = self.grid.synthesize(potential, True).real
        amp = np.bincount(self.index[1:], weights=abs(c[1:, 0])**2, minlength=len(a)-18)
        shift, work, reaction = self.frame.shift(state, a[14:18])
        weights = np.r_[1., 1., mom**2/2, np.bincount(self.pick, weights=v*v)/2,
                        np.bincount(self.pick, weights=y*y)/2,
                        np.bincount(self.pick, weights=y*current), moments, -self.pressure, reaction, amp/2]
        forces = -np.stack((da, db))*weights
        if self.bath is not None:
            forces[0, 13] = self.bath.force(coord[0])
        torque = self.omega*mi.TURN
        dmech = np.r_[a[2:4]*mom, forces.sum(axis=1), vdot-torque@y,
                      -ky-g*current-torque@v]
        if self.support == "held":
            dmech[:4] = 0.
        drive = self.waves.drive(self.grid, psi)
        delta = a[10:13]-self.base[10:13]
        if measure:
            return self.measure(z, a, weights, charge, drive, forces, delta, A, current, moments, work)
        angular = np.einsum("k,kij->ij", delta, actions)+np.einsum("k,kij->ij", A-self.A0, Q)
        interaction = rt.apply(self.waves.potential(self.grid, q), psi)-phi*psi
        return (-1j*(angular.reshape(state.shape)+shift+self.grid.analyze(interaction)), dmech,
                np.zeros_like(q), drive)

    def measure(self, z, a, weights, charge, drive, forces, delta, A, current, moments, work):
        state, m, q, p = z
        y, v = m[4:7], m[7:]
        wave, j_wave = self.waves.energy(q, p)
        interaction = -np.vdot(drive, q).real
        x = state.reshape(-1, 2)
        hv = self.flow.linear(state, energy=True).reshape(-1, 2)
        e = np.einsum("ij,ij,j", x.conj(), hv, [1, -1]).real
        e += delta@moments + (A-self.A0)@current
        tv = self.grid.w[:, 0]@abs(charge).mean(axis=(1, 2))/2
        n, i, j = self.grid.labels.T
        spinor = state.reshape(-1, 4, 2)
        spin = np.einsum("iaj,ab,ibj->j", spinor.conj(), mi.S[2], spinor).real/2
        orbital = (j-i)@np.sum(abs(spinor)**2, axis=1)
        j_common = v@mi.TURN@y
        net = (spin+orbital)@np.array([1., -1.])+j_common+j_wave
        parts = a*weights
        electro = sum(parts[18:])
        common = sum(parts[4:8])
        surface = sum(parts[:4])-self.pressure*(a[13]-self.base[13])
        if self.bath is not None:
            surface -= self.bath.poly(m[0])
        energy = surface+work+electro+common-self.omega*(j_common+j_wave)+wave+interaction+e
        return np.r_[tv, spin[0], orbital[0], spin[1], orbital[1], j_common, j_wave, net,
                     m[:2], forces.sum(axis=1), forces[:, 8:13].sum(axis=1)+forces[:, 14:].sum(axis=1),
                     electro, wave, common, interaction, surface, energy,
                     np.max(abs(x.conj().T@x-np.eye(2))), np.linalg.norm(A),
                     work, parts[2], parts[3], parts[1], *m[2:4]]

    def step(self, z):
        """Classical fourth-order RK in the free angular and transverse interaction picture."""
        h = self.dt
        mid = self.linear(z)
        end = self.linear(mid)
        k1 = self.linear(self.rhs(z))
        k2 = self.rhs(add(mid, k1, h/2))
        k3 = self.rhs(add(mid, k2, h/2))
        k4 = self.rhs(add(end, self.linear(k3), h))
        weighted = self.linear(add(add(k1, k2, 2.), k3, 2.))
        return add(end, add(weighted, k4, 1.), h/6)


READINGS = ("contrast", "added_spin", "added_orbit", "removed_spin", "removed_orbit",
            "common_angular", "transverse_angular", "net_angular", "width", "shear",
            "width_force", "shear_force", "charge_width_force", "charge_shear_force",
            "electric", "transverse", "common", "interaction", "parent", "energy",
            "norm_error", "connection", "frame", "width_kinetic", "shear_kinetic",
            "curvature", "width_momentum", "shear_momentum")


def history(flow, start, launch="apart", stop=2, dense=False):
    state = flow.initial(launch, start)
    step = int(round(np.pi/flow.dt))
    data = []
    midpoint = None
    for i in range(int(stop*step)+1):
        if i % (step//32) == 0:
            data.append(flow.rhs(state, True))
        if dense and i == step//2:
            grid = lm.Transform(flow.grid.labels[-1, 0], np.zeros(
                (2*flow.grid.labels[-1, 0]+1,)*2), refine=2)
            charge = grid.fields(state[0])[1]
            midpoint = grid.w[:, 0]@abs(charge).mean(axis=(1, 2))/2
        if i < stop*step:
            state = flow.step(state)
    values = np.array(data)
    by = dict(zip(READINGS, values.T))
    out = dict(limit=int(flow.grid.labels[-1, 0]), steps_per_pi=step, frame_modes=flow.frame.count,
               stop_over_pi=stop, contrast_peak=round(max(by["contrast"]), 8),
               midpoint=round(by["contrast"][16], 8), last=round(by["contrast"][-1], 8),
               added_midpoint=round(by["added_spin"][16]+by["added_orbit"][16], 9),
               max_net_angular=round(max(abs(by["net_angular"])), 11),
               max_norm_error=round(max(by["norm_error"]), 12),
               energy_range=round(np.ptp(by["energy"]), 11),
               starting_frame=round(by["frame"][0], 9),
               initial_forces=values[0, 10:12].round(9).tolist(),
               max_shape_change=np.max(abs(values[:, 8:10]-start), axis=0).round(10).tolist())
    if midpoint is not None:
        out["dense_midpoint"] = round(midpoint, 8)
    return by, out


def audit(localization, sol):
    from . import relaxation_material as material, relaxation_pressure as pressure
    model = material.Material(sol, 8)
    chart = material.Chart(model)
    flow = Response(chart, 6, 128, support="unloaded")
    loaded, env, center, extra = pressure.audit(localization, flow)
    flow.bath = env
    base, a = history(flow, center, dense=True)
    pulse, b = history(flow, (center[0]+extra, center[1]))
    shared, c = history(flow, center, "together", 1)
    rows = dict(apart=a, disturbed=b, together=c)
    for name, limit, steps, frames in [("short_step", 6, 256, 6), ("more_frame", 6, 128, 10),
                                       ("more_angular", 8, 128, 6)]:
        other = Response(chart, limit, steps, support="unloaded", frame=frames)
        other.bath = env
        _, rows[name] = history(other, center, stop=.5)
    control = Response(chart, 6, 128)
    _, rows["uniform_pressure"] = history(control, (0., 0.), stop=.5)
    control.bath, control.pressure = env, 0.
    control.frame = Frame(sol, 6, 0)
    _, rows["without_shift"] = history(control, center, stop=.5)
    delta = pulse["width"]-base["width"]
    dp = pulse["width_momentum"]-base["width_momentum"]
    fraction = delta/extra
    recoil = fraction**2+dp**2*loaded["inverse_width_mass"]/(loaded["width_stiffness"]*extra**2)
    same = np.array([row["midpoint"] for key, row in rows.items() if key != "together"])
    require(max(row["max_norm_error"] for row in rows.values()) < 2.e-6 and
            max(row["energy_range"] for row in rows.values()) < 1.e-5 and
            max(row["max_net_angular"] for row in rows.values()) < 1.e-5, "moving invariants "+str(rows))
    require(min(same) > .40 and max(same) < .50 and c["contrast_peak"] < .05
            and abs(a["midpoint"]-rows["short_step"]["midpoint"]) < 1.e-4 and
            min(fraction) < -.95 and min(recoil) > .9, "refocusing and returned disturbance "+str([same, min(fraction),min(recoil)]))
    series = {key: value.round(10).tolist() for key, value in base.items()}
    return loaded, dict(status="forward conditional wave and material response",
                        assumptions=["saved weight and radius, one width and one axial strain",
                                     "inverse pressure profile held in space throughout each history",
                                     "paired spinors, updated Gauss field and point-fixing axial shift",
                                     "projected common field and nonuniform tangential waves",
                                     "nonuniform magnetic modes retain reference depth coefficients",
                                     "no fitted damping or advanced response"],
                        runs=rows, time_over_pi=(np.arange(len(delta))/32).tolist(),
                        separated=series, together_contrast=shared["contrast"].round(9).tolist(),
                        displacement_fraction=fraction.round(8).tolist(),
                        quadratic_return=recoil.round(8).tolist(),
                        return_range=[round(min(recoil), 8), round(max(recoil), 8)],
                        ambient_pressure_derived=False, spin_and_charge_inputs=True,
                        permanent_localization=False, empirical_reference=None, relative_error=None,
                        physical_prediction=False)
