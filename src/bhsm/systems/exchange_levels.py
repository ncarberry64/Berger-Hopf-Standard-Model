"""Observe populations and coherent source terms on the continuing trajectory."""
import numpy as np
from scipy.integrate import simpson
from scipy.linalg import block_diag

from .cycle_drag import harmonic
from .directional_vertices import Strain, frames
from .gap_metric import require
from .organize_flow import array, environment, number
from .recirc_loop import T
from .recurrence_live import Reader, column, coordinates, loaded, refine

CHANNELS = ("mass", "electric", "transverse", "contact", "transparent", "diagonal", "shear")
FREQUENCIES = tuple(range(2, 15, 2))


def real_imag(z):
    return [array(z.real), array(z.imag)]


class Levels:
    """Same free reference basis in both mass rows, with opposite energy signs."""

    def __init__(self, layer):
        self.layer = layer
        r = layer.r
        e, p, band = coordinates(layer)
        self.e = np.r_[e, -e].round(1)
        self.first = band[3]
        self.p = u = block_diag(p, p)
        self.size = len(u)
        self.mass = u.T@r.base@u-np.diag(self.e)
        self.v = u.T@r.v@u
        self.magnetic = u.T@r.p@u
        self.spin = u.T@layer.spin@u
        strains = [Strain(r, field) for field in frames(r.a, 2)[2]]
        self.direct = u.T@np.array([s.t for s in strains])@u
        self.mixed = u.T@np.array([s.mag for s in strains])@u
        self.scalar = np.array([s.G for s in strains])
        self.shear = self.direct[[1, 3]]
        self.i, self.j = np.triu_indices(self.size, 1)
        self.delta = self.e[:, None]-self.e

    def amplitudes(self, state):
        return self.p.T@column(self.layer, state)[0]

    def channels(self, source, potential, a, b, d):
        """Interaction matrices in the free basis."""
        r = self.layer.r
        rho = source[0]
        def contract(w, op):
            return (w@op.reshape(len(w), -1)).reshape(self.size, self.size)
        def angular(shift):
            cross = np.einsum("j,jkl->kl", shift, self.layer.cross)
            return contract(shift, self.spin)+contract(cross@potential, self.v)
        def tensor(start):
            w = d[start::2]
            mixed = np.einsum("l,lkab,k->ab", w, self.mixed[start::2], potential)
            g = np.einsum("l,lkj->kj", w, self.scalar[start::2])
            return contract(w, self.direct[start::2])+mixed+contract(g@rho, self.v)
        return np.stack((self.mass, contract(r.a.lam*rho/r.gauss, self.v),
                         contract(potential, self.magnetic),
                         angular(a/self.layer.unit), angular(-b/self.layer.unit),
                         tensor(0), tensor(1)))

    def sources(self, c):
        outer = np.real(c[:, :, None].conj()*c[:, None, :]).reshape(len(c), -1)
        return (2*outer@self.spin.reshape(len(self.spin), -1).T,
                2*outer@self.shear.reshape(2, -1).T)

    def moment(self, c, n):
        i, j = np.where(self.delta == n)
        return 2*c[i].conj()*c[j]



class Trace:
    """Measure the same field and angular sources used by the evolution."""

    def __init__(self, levels):
        self.levels = levels
        self.data = []
        self.error = 0.

    def __call__(self, x, source, a, b, d, pressure, dx):
        levels = self.levels
        c = levels.amplitudes(x)
        p = levels.layer.r.unpack(x)[2]
        op = levels.channels(source, p, a, b, d)
        rate = -1j*(levels.e*c+op.sum(axis=0)@c)
        self.error = max(self.error, np.max(abs(rate-levels.amplitudes(dx))))
        i, j = levels.i, levels.j
        transfer = op[:, i, j]*(2*(c[i].conj()*c[j]).imag)
        self.data.append((c, source[2], pressure[1::2], transfer))

    def result(self):
        levels = self.levels
        c, ang, shear, pairs = map(np.asarray, zip(*self.data))
        require(self.error < 1.e-9, "decomposed Hamiltonian")
        flow = simpson(pairs, axis=0, dx=T/(len(c)-1))
        i, j = levels.i, levels.j
        full = np.zeros((len(flow), levels.size, levels.size))
        full[:, i, j] = flow
        full[:, j, i] = -flow
        dp = full.sum(axis=2)
        check = np.max(abs(dp.sum(axis=0)-abs(c[-1])**2+abs(c[0])**2))
        require(check < 1.e-5, "integrated population currents")
        matter, stress = levels.sources(c)
        stuff = np.column_stack((ang, shear, ang-matter, shear-stress))
        spectrum = [real_imag(harmonic(stuff, k)) for k in FREQUENCIES]
        resonant = [real_imag(harmonic(levels.moment(c.T, k).T, k)) for k in FREQUENCIES]
        u = levels.first
        data = dict(spectrum=spectrum, resonant=resonant, amplitudes=real_imag(c[-1]),
                    energy_by_channel=array(2*dp@levels.e), ground_by_channel=array(dp[:, u]),
                    to_ground=array(full[:, u].sum(axis=0)), ground=number(abs(c[-1, u])**2),
                    free_energy=number(2*abs(c[-1])**2@levels.e), population_residual=number(check),
                    operator_residual=number(self.error))
        return data, full


def block(reader, levels, state, count, tol=3.e-10, tick=None):
    rows = []
    total = np.zeros((len(CHANNELS), levels.size, levels.size))
    for _ in range(count):
        trace = Trace(levels)
        row, state = reader.flight(state, tol, detail=True, observe=trace)
        data, full = trace.result()
        total += full
        row.update(data)
        rows.append(row)
        if tick is not None:
            tick(row)
    return rows, state, total


def run(electron, record, tick=None, count=144):
    layer = environment(electron, 5, 7, 10)
    levels = Levels(layer)
    reader = Reader(layer)
    start = record["late"]["restart"]
    require(start["turns"] == 288 and count >= 4, "saved exchange origin")
    first, mid, flow = block(reader, levels, start, count-3, tick=tick)
    last, final, more = block(reader, levels, mid, 3, tick=tick)
    fine, _, _ = block(reader, levels, refine(mid), 3, tol=3.e-11)
    fields = ("source_two", "contact", "shear", "contrast", "mean_load", "energy_by_channel",
              "ground_by_channel", "spectrum", "resonant", "amplitudes")

    def change(a, b, name):
        if name == "resonant":
            return max(np.max(abs(np.array(x)-y)) for x, y in zip(a[name], b[name]))
        return np.max(abs(np.array(a[name])-b[name]))

    diff = {k: number(max(change(a, b, k) for a, b in zip(last, fine))) for k in fields}
    return dict(periods=first+last, first=289, last=final["turns"], restart=final,
                levels=array(levels.e), channels=list(CHANNELS), late_refinement=diff,
                integrated=[array(mat[levels.i, levels.j]) for mat in flow+more],
                initial_amplitudes=real_imag(levels.amplitudes(loaded(layer, start))))
