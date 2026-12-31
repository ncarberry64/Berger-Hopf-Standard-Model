"""Continue the matched release with charge, angular, Maxwell and stress measurements."""
import numpy as np
from scipy.interpolate import make_interp_spline

from . import recurrence_pressure as tensor_balance
from .recurrence_maxwell import correctors
from .cycle_beat import beat, matched
from .cycle_drag import harmonic
from .gap_metric import require
from .organize_flow import array, environment, number
from .preparation_force import Stresses
from .preparation_history import errors, history
from .recirc_loop import T


def loaded(layer, restart):
    """Restore the charged and Maxwell state, including the preceding contact history."""
    require(restart["model"]["winding"] == layer.r.a.n, "matched winding")
    return np.array(restart["state"][:layer.size])


def refine(restart):
    """Bisect the knots of the same outgoing spline without changing any physical state."""
    n = restart["model"]["cells"]
    f = make_interp_spline(np.linspace(0., T, n+1), restart["trace"], k=5)
    return dict(restart, model=dict(restart["model"], cells=2*n),
                trace=f(np.linspace(0., T, 2*n+1)).tolist())


def coordinates(layer):
    """First free block in energy order, with the original seven occupied entries."""
    r = layer.r
    base = beat(layer)[0]
    n = r.a.m
    energies, modes = np.linalg.eigh(base[:n, :n])
    band = np.where((energies < 0) & (energies > -12) |
                    (energies > 0) & (energies < 13))[0]
    require(len(band) == 7 and r.a.n == 5, "winding-five release band")
    return energies, modes, band


def column(layer, state):
    x, y, p, v = layer.r.unpack(state)
    return x+1j*y, v+1j*np.sqrt(layer.r.omega2)*p


class Reader:
    """Observe one complete flight. No information feeds back from these diagnostics."""

    def __init__(self, layer):
        self.layer = layer
        self.stress = Stresses(layer, subtract_reference=False)
        self.level, self.basis, self.band = coordinates(layer)
        self.initial = matched(layer)
        self.driven = correctors(layer.r)[0]
        self.bare, self.matrix, self.spread = beat(layer)

    def flight(self, restart, tol=3.e-10, *, detail=False, observe=None):
        layer = self.layer
        r, m = layer.r, layer.loop
        cells = restart["model"]["cells"]
        rows = []
        first_column, initial_em = column(layer, loaded(layer, restart))

        def measure(x, source, a, b, strain, gap, shear):
            re, im, p, speed = r.unpack(x)
            c = re+1j*im
            pressure, ds = self.stress.evaluate(x, strain)
            shift = (a-b)/layer.unit
            dx = layer.rate(x, source, shift)+ds
            if observe is not None:
                observe(x, source, a, b, strain, pressure, dx)
            delta = dx[:r.size]+1j*dx[r.size:2*r.size]+1j*self.bare@c
            rate = np.linalg.norm(delta-c*np.vdot(c, delta)/np.vdot(c, c))
            em = (layer.cross[0]@p)@source[0]
            _, _, dp, dv = r.unpack(ds)
            bare = r.a.lam*source[1][0]
            angular = -.5*r.a.lam*source[0]@(shift@layer.cross[:, :, 0])
            tensor = dv[0]+2j*dp[0]
            rows.append((source[0], source[2], a+b, pressure, em, rate, bare, angular, tensor))

        new = {}
        h = history(layer, cycles=1, cells=cells, tol=tol, free_launch=self.initial,
                    measure=measure, resume=restart, save=new)
        check = errors(layer, h)
        require(max(check.values()) < 5.e-7, "continued trajectory balance")
        rho, ang, field, pressure, em, rate, bare, angular, tensor = map(np.asarray, zip(*rows))
        final_column, final_em = column(layer, loaded(layer, new))
        level = self.basis.T@final_column[:r.a.m]
        probability = abs(level)**2
        occupied = probability[self.band]
        tail = probability.sum()-occupied.sum()
        other = np.vdot(final_column[r.a.m:], final_column[r.a.m:]).real
        mu = rho[:, 0]/(2*np.sqrt(3))
        charge = h["contrast"]
        window = np.linspace(0., 1., cells+1)
        j2 = harmonic(ang)
        origin = 2*np.vdot(first_column, self.matrix@first_column)
        weight = 2*harmonic((1-window)*rate, 0).real
        correction = harmonic(abs(em), 0).real
        allowance = T*self.spread*weight+correction
        require(abs(j2[0]-origin) < allowance+1.e-6, "continued beat bound")
        mean_b = harmonic(ang, 0).real/layer.unit
        geometry = (layer.l1-layer.susceptibility)@mean_b/m.scale
        before, after = [np.asarray(data["state"]) for data in (restart, new)]
        loss = after[-5:-3]-before[-5:-3]
        supply = sum(before[-2:]-after[-2:])
        mean_pressure = harmonic(pressure, 0).real
        stiffness = tensor_balance.MEAN
        mean_d = harmonic(np.asarray(new["trace"])[:, -4:], 0).real
        imbalance = stiffness*mean_d+np.sqrt(6)*mean_pressure/m.scale
        vel_change = after[-33:-29]-before[-33:-29]
        u0, v0 = tensor_balance.endpoint(before)
        u1, v1 = tensor_balance.endpoint(after)
        diag = tensor_balance.repeat_cost(u0, v0, u1, v1)
        residual = tensor_balance.mean_endpoint(v0, v1)
        check["pressure"] = max(abs(imbalance[::2]-residual))
        require(check["pressure"] < 1.e-4, "diagonal impulse")
        p2, p4 = [harmonic(pressure[:, 1::2], k) for k in (2, 4)]
        shear2 = p2[1]+np.sqrt(14)/504*p2[0]
        shear4 = p4[1]-np.sqrt(14)/756*p4[0]
        forces = T*harmonic(np.column_stack([bare, angular, tensor]))
        dz = final_em-initial_em
        corrected = dz[0]+1j*r.a.lam*(
            np.vdot(final_column, self.driven@final_column)
            - np.vdot(first_column, self.driven@first_column))
        check["maxwell"] = abs(sum(forces)-dz[0])
        require(check["maxwell"] < 2.e-6, "electromagnetic resonance balance")
        ray = np.vdot(first_column, final_column)
        phase = ray/abs(ray) if abs(ray) else 1.
        total_charge_moment = np.linalg.norm(rho, axis=1)
        row = dict(turn=new["turns"], contrast=array([min(charge), harmonic(charge, 0).real,
                                                      max(charge), charge[-1]]),
                   centroid=array([min(mu), harmonic(mu, 0).real, max(mu)]),
                   centroid_two=number(abs(harmonic(mu))),
                   charge_rms_min=number(min(total_charge_moment)),
                   source_two=number(abs(j2[0])), free_two=number(abs(origin)),
                   all_second=number(np.linalg.norm(j2)), mean_source=array(mean_b*layer.unit),
                   geometric_size=number(np.linalg.norm(geometry)),
                   actual_mean_size=number(np.linalg.norm(harmonic(field, 0))/m.scale),
                   weighted_rate=number(weight), em_correction=number(correction),
                   lower=number(max(0., abs(origin)-allowance)),
                   shear_two=number(abs(shear2)), shear_four=number(abs(shear4)),
                   mean_load=array(mean_pressure), mean_d=array(mean_d),
                   static_residual=array(imbalance), dynamic_mean=array(vel_change/T),
                   peak_strain=number(max(h["strain"])), peak_flex=number(max(h["flex"])),
                   corrected_em=number(abs(corrected)), diagonal_distance=number(diag),
                   em_change=number(np.linalg.norm(dz)), first_em_change=number(abs(dz[0])),
                   em_channels=array(abs(forces)), ray_change=number(np.linalg.norm(
                       phase*first_column-final_column)), occupations=array(occupied),
                   first_tail=number(tail), other_block=number(other),
                   positive=number(sum(probability[self.level > 0])),
                   contact=number(loss[0]), shear=number(loss[1]),
                   total_loss=number(sum(after[-5:-3])), net_to_parent=number(supply),
                   net_stored=number(supply-sum(loss)), live=number(h["total"][-1]-sum(after[-5:-3])),
                   checks={k: number(v) for k, v in check.items()})
        if detail:
            # Independent of charge sign. Integrate over pairs of grid intervals.
            integrals = (T/(3*cells))*(rate[:-1:2]+4*rate[1::2]+rate[2::2])
            row.update(rate_integral=number(sum(integrals)),
                       max_two_step_defect=number(max(integrals)),
                       cadence_four=array(abs(harmonic(ang, 4))),
                       angular_rms=number(np.sqrt(harmonic(np.sum(ang**2, axis=1), 0).real)))
        return row, new


def advance(layer, initial, count, *, tol=3.e-10, detail=False):
    reader = Reader(layer)
    rows = []
    current = initial
    for _ in range(count):
        row, current = reader.flight(current, tol, detail=detail)
        rows.append(row)
    return rows, current


def early(electron, record):
    layer = environment(electron, 5, 7, 10)
    start = record["results"]["beat"]["restart"]
    require(start["turns"] == 36, "return 36 origin")
    first, mid = advance(layer, start, 105)
    last, final = advance(layer, mid, 3)
    fine, _ = advance(layer, refine(mid), 3, tol=3.e-11)
    changes = {key: number(max(np.max(abs(np.asarray(a[key])-b[key])) for a, b in zip(last, fine)))
               for key in ("contrast", "centroid", "source_two", "mean_load", "contact", "shear",
                           "em_change", "static_residual", "occupations", "ray_change")}
    return dict(first=37, last=final["turns"], periods=first+last, late_refinement=changes,
                restart=final, initial_turn=start["turns"])


def late(electron, mid):
    layer = environment(electron, 5, 7, 10)
    require(mid["turns"] == 144, "matched continuation")
    rows, tip = advance(layer, mid, 141, detail=True)
    end, final = advance(layer, tip, 3, detail=True)
    fine, _ = advance(layer, refine(tip), 3, tol=3.e-11, detail=True)
    changes = {key: number(max(np.max(abs(np.asarray(a[key])-b[key])) for a,b in zip(end, fine)))
               for key in ("contrast", "centroid", "source_two", "mean_load", "contact", "shear",
                           "em_change", "static_residual", "occupations", "ray_change", "rate_integral")}
    return dict(first=145, last=288, periods=rows+end, late_refinement=changes,
                restart=final, initial_turn=144)
