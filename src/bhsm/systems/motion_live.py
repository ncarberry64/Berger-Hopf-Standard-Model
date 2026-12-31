"""Continue the trip-432 state while measuring relative motion and signed currents."""
import numpy as np
from scipy.integrate import simpson

from . import exchange_levels as el
from .cycle_drag import harmonic
from .gap_metric import require
from .organize_flow import Response, array, environment, number
from .recirc_loop import T

GAPS = (14, 16, 18)


class Observer(el.Trace):
    """No returned quantity enters the equations of motion."""

    def __init__(self, levels):
        super().__init__(levels)
        self.samples = []

    def __call__(self, x, source, a, b, d, pressure, dx):
        super().__call__(x, source, a, b, d, pressure, dx)
        l = self.levels
        c = self.data[-1][0]
        dc = l.amplitudes(dx)
        speed = np.linalg.norm(dc-c*(np.vdot(c, dc)/np.vdot(c, c)))
        _, _, p, v = l.layer.r.unpack(x)
        radius = np.sqrt((l.layer.r.omega2@p**2+v@v)/l.layer.r.a.lam)
        field = (a+b)/l.layer.loop.scale
        em = (l.high.cross@p)@source[0]
        k, j = l.first, l.partners
        action = l.latest@c
        product = 2j*(action[:, k, None].conj()*c[j]-c[k].conj()*action[:, j])
        self.samples.append((speed, field, radius, em, product))

    def result(self):
        data, flow = super().result()
        l = self.levels
        c = np.array([part[0] for part in self.data])
        speed, field, radius, em, drive = map(np.asarray, zip(*self.samples))
        positive = l.e > 0
        pos_weight = (abs(c[:, positive])**2).sum(axis=1)
        ground = abs(c[:, l.first])**2
        signed = flow[:, positive][:, :, ~positive].sum(axis=(1, 2))
        k, j = l.first, l.partners
        z = 2*c[:, k, None].conj()*c[:, j]
        phase = np.exp(-1j*np.outer(np.linspace(0., T, len(c)), GAPS))
        changes = T*simpson(drive*phase[:, None, :], dx=1/(len(c)-1), axis=0)
        derivative_error = max(abs(changes.sum(axis=0)-z[-1]+z[0]))
        require(derivative_error < 1.e-5, "coherence evolution")
        matter = l.extended.sources(c)[0]
        high = np.column_stack((matter+em, em))
        retained = np.array([part[1] for part in self.data])
        require(np.max(abs(high[:, :7]-retained)) < 1.e-10, "same retained angular readings")
        read = (field-l.offset)@l.layer.loop.read
        def band(signal):
            return array([min(signal), harmonic(signal, 0).real, max(signal)])
        data.update(sign_band=band(pos_weight), sign_transfer=array(signed),
                    ground_band=band(ground), speed=band(speed), radius=band(radius),
                    geometric_mean=array(harmonic(field-l.offset, 0).real),
                    geometric_signal=band(read), field_min=number(min(np.linalg.norm(field-l.offset, axis=1))),
                    angular_extended=[el.real_imag(harmonic(high, n)) for n in GAPS],
                    coherence=el.real_imag(simpson(z*phase, dx=1/(len(c)-1), axis=0)),
                    drift=[el.real_imag(v) for v in changes],
                    coherence_error=number(derivative_error))
        return data, flow


class Levels(el.Levels):
    def __init__(self, electron):
        super().__init__(environment(electron, 5, 7, 10))
        self.high = environment(electron, 5, 9, 10)
        self.extended = el.Levels(self.high)
        self.partners = self.first-np.arange(1, 4)
        self.offset = Response(self.layer).offset/self.layer.loop.scale
        require(np.all(self.delta[self.first, self.partners] == GAPS)
                and np.max(abs(self.p-self.extended.p)) < 1.e-12, "matched radial basis")

    def channels(self, *args):
        self.latest = super().channels(*args)
        return self.latest


def block(reader, levels, state, count, tol=3.e-10, tick=None):
    rows = []
    total = np.zeros((len(el.CHANNELS), levels.size, levels.size))
    for _ in range(count):
        trace = Observer(levels)
        row, state = reader.flight(state, tol, detail=True, observe=trace)
        data, full = trace.result()
        total += full
        row.update(data)
        rows.append(row)
        if tick is not None:
            tick(row)
    return rows, state, total


def run(electron, record, tick=None, count=432):
    levels = Levels(electron)
    layer = levels.layer
    reader = el.Reader(layer)
    start = record["restart"]
    require(start["turns"] == 432 and count >= 4, "saved motion origin")
    first, mid, flow = block(reader, levels, start, count-3, tick=tick)
    last, final, more = block(reader, levels, mid, 3, tick=tick)
    fine, _, _ = block(reader, levels, el.refine(mid), 3, tol=3.e-11)
    fields = ("source_two", "contact", "shear", "contrast", "mean_load", "energy_by_channel",
              "ground_by_channel", "spectrum", "resonant", "amplitudes", "sign_transfer",
              "sign_band", "ground_band", "speed", "geometric_mean", "angular_extended",
              "drift", "coherence", "radius")

    def change(a, b, name):
        if name == "resonant":
            return max(np.max(abs(np.array(x)-y)) for x, y in zip(a[name], b[name]))
        return np.max(abs(np.array(a[name])-b[name]))

    diff = {k: number(max(change(a, b, k) for a, b in zip(last, fine))) for k in fields}
    return dict(periods=first+last, first=433, last=final["turns"], restart=final,
                levels=array(levels.e), channels=list(el.CHANNELS), late_refinement=diff,
                integrated=[array(mat[levels.i, levels.j]) for mat in flow+more],
                initial_amplitudes=el.real_imag(levels.amplitudes(el.loaded(layer, start))))
