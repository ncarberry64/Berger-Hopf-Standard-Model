"""A release with initially matched contact, retaining all data required for restart."""
import numpy as np

from .cycle_drag import harmonic, sharp, transfer
from .gap_metric import require
from .organize_flow import environment, number
from .preparation_force import Stresses
from .preparation_history import errors, history
from .recirc_loop import T


def matched(layer):
    """Same rigid angular budget. The layer and its incoming rays initially agree."""
    x, _, right, _ = layer.initial("neutral")
    speed = layer.inventory/(1/6+layer.mass)
    return x, speed*layer.u, right, speed*layer.e0


def beat(layer):
    """Resolve the free massless energy differences at +2, without spectral fitting."""
    r = layer.r
    base = r.base.copy()
    half = r.a.m
    base[:half, half:] = base[half:, :half] = 0.
    energies, basis = np.linalg.eigh(base)
    require(np.max(abs(energies-(np.floor(energies)+.5))) < 1.e-9, "massless levels")
    labels = np.floor(energies)
    s = layer.spin[0]
    resonant = (labels[:, None]-labels == 2)*(basis.T@s@basis)
    return base, basis@resonant@basis.T, np.ptp(np.linalg.eigvalsh(s))


def packet(layer, state):
    r = layer.r
    x, y, _, _ = r.unpack(state)
    c = x+1j*y
    _, resonant, spread = beat(layer)
    value = 2*c.conj()@resonant@c
    return dict(free_coefficient=number(value.real), spread=number(spread),
                critical_rate=number(abs(value)/(T*spread)))


def evolve(layer, periods, cells, tol, *, resume=None, save=None):
    """Record the charged beat, actual interaction work and return errors."""
    initial = matched(layer)
    r = layer.r
    stress = Stresses(layer, subtract_reference=False)
    base, matrix, spread = beat(layer)
    rows = []

    def measure(x, source, a, b, strain, gap, shear):
        re, im, p, _ = r.unpack(x)
        c = re+1j*im
        pressure, ds = stress.evaluate(x, strain)
        dx = layer.rate(x, source, (a-b)/layer.unit)+ds
        delta = (dx[:r.size]+1j*dx[r.size:2*r.size])+1j*base@c
        rate = np.linalg.norm(delta-c*(c.conj()@delta)/(c.conj()@c))
        em = (layer.cross[0]@p)@source[0]
        rows.append((source[2], pressure[1::2], rate, em, 2*c.conj()@matrix@c, c,
                     a, b, np.linalg.norm(strain)))

    h = history(layer, cycles=periods, cells=cells, tol=tol, free_launch=initial,
                measure=measure, resume=resume, save=save)
    checks = errors(layer, h)
    require(max(checks.values()) < 2.e-7, "matched release balance")
    ang, pressure, rate, em, coh, columns, first, second, strain = map(np.asarray, zip(*rows))
    cost = transfer(layer)["cost"]
    coefficient = sharp(cost)[0]
    records = []
    t = np.arange(cells+1)/cells
    exchange = h["pressure_work"]+h["angular_work"]
    loss = h["cut"]+h["shear"]
    for k in range(periods):
        i, j = k*cells, (k+1)*cells
        sl = slice(i, j+1)
        z = harmonic(ang[sl])
        # Deviations from the two necessary relations for raw shear pressure.
        u, v = harmonic(pressure[sl], 2), harmonic(pressure[sl], 4)
        defect2 = u[1]+np.sqrt(14)/504*u[0]
        defect4 = v[1]-np.sqrt(14)/756*v[0]
        forward = np.diff(exchange[sl])
        given = -np.minimum(forward, 0.).sum()
        received = np.maximum(forward, 0.).sum()
        weighted = 2*harmonic((1-t)*rate[sl], 0).real
        em_size = harmonic(abs(em[sl]), 0).real
        allowance = T*spread*weighted+em_size
        require(abs(z[0]-coh[i]) < allowance+1.e-6, "beat perturbation comparison")
        dd = columns[i]-columns[j]
        phase = columns[i].conj()@columns[j]
        if abs(phase):
            dd = columns[i]*phase/abs(phase)-columns[j]
        records.append(dict(
            turn=int(h["turns"][j]), source=number(abs(z[0])), real=number(z[0].real),
            imag=number(z[0].imag), free=number(abs(coh[i])),
            weighted_rate=number(weighted), field_correction=number(em_size),
            beat_lower_estimate=number(max(0., abs(coh[i])-allowance)),
            shear_two=number(abs(defect2)), shear_four=number(abs(defect4)),
            first=number(np.linalg.norm(harmonic(first[sl]))/layer.loop.scale),
            second=number(np.linalg.norm(harmonic(second[sl]))/layer.loop.scale),
            charged_ray_change=number(np.linalg.norm(dd)),
            contact_loss=number(h["cut"][j]-h["cut"][i]),
            shear_loss=number(h["shear"][j]-h["shear"][i]),
            cost_if_repeated=number((z.conj()@cost@z).real),
            minimum_if_repeated=number(coefficient*abs(z[0])**2),
            net_to_parent=number(given-received), given=number(given), received=number(received),
            net_storage=number(given-received-loss[j]+loss[i]),
            cumulative_loss=number(loss[j]), cumulative_to_parent=number(exchange[0]-exchange[j])))
    return dict(periods=records, cells=cells, energy=number(h["total"][0]),
                initial_mismatch=0. if resume is None else None,
                max_strain=number(max(strain)), peak_flex=number(max(h["flex"])),
                checks={k: number(v) for k, v in checks.items()})


def audit(electron):
    seeds = {}
    for n in (1, 3, 5, 7):
        layer = environment(electron, n, 7, 10)
        seeds[str(n)] = packet(layer, matched(layer)[0])
    restart = {}
    long = evolve(environment(electron, 5, 7, 10), 36, 192, 3.e-10, save=restart)
    fine = evolve(environment(electron, 5, 9, 12), 4, 384, 3.e-11)
    compare = {key: number(max(abs(a[key]-b[key]) for a, b in
                               zip(long["periods"], fine["periods"])))
               for key in ("source", "shear_two", "shear_four", "net_to_parent", "contact_loss")}
    return dict(seeds=seeds, matched=long, refined=fine, changes=compare, restart=restart)
