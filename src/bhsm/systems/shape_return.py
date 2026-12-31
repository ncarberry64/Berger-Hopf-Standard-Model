"""Return of coherent one-axis fields on the same optical slice.

All angles, both charged sidebands and all supplied radial coefficients are
retained. The only spatial symmetry used for comparison is a common rotation
about the active axis. This tests necessary conditions for recurrence.
"""
from types import SimpleNamespace as NS

import numpy as np

from . import deformation_gravity as gravity, triad as tr


def _transpose(x):
    return x.swapaxes(-1, -2)


def _normal_rate(g, s, lapse, lam, frame):
    """Half the Lie derivative of the spatial metric along the unit normal.

    The rate of exp(Q) in the symmetric orthonormal frame has divided
    differences sinh(x)/x, with x half an eigenvalue difference. Include
    advection and the derivative of the shift before changing the clock.
    """
    ds = g["st"] - np.einsum("...i,...i->...", g["b"], g["ds"])
    dq = g["qt"] - np.einsum("...i,...ijk->...jk", g["b"], g["dq"])
    x = (lam[..., :, None] - lam[..., None, :])/2
    factor = np.divide(np.sinh(x), x, out=np.ones_like(x), where=x != 0)
    rate = factor*(_transpose(frame) @ dq @ frame)
    # db has derivative direction first. In the eigenframe the two factors
    # of the coframe around db contribute exp((lambda_j-lambda_i)/2).
    drag = np.exp(-x)*(_transpose(frame) @ g["db"] @ frame)
    metric = frame @ (rate - drag - _transpose(drag)) @ _transpose(frame)
    metric += (2*ds/s)[..., None, None]*np.eye(3)
    return metric/(2*s*lapse)[..., None, None]


def _projector(psi):
    """Keep every local spin bilinear, independent of either column's phase."""
    p = psi.reshape(*psi.shape[:-2], 4)
    return p[..., :, None]*p[..., None, :].conj()


def _norm(x):
    return float(np.sqrt((abs(x)**2).sum()))


class Compare:
    """Reconstruct and compare full spatial fields from unscaled (w, Dw, y).

    Dw = i d_t w. A nonzero spatial harmonic includes both charged sidebands.
    The real zero harmonic appears once. The odd angular grid resolves the
    finite products through fifth order for m <= 3 at the default size.
    The nonpolynomial coframe and density conversion use angular quadrature.
    """

    def __init__(self, r, angles=33):
        if angles % 2 != 1 or angles < 13:
            raise ValueError("use an odd angular grid of at least 13 samples")
        self.r = r
        self.bg = r.bg
        self.angles = angles
        self.phi = np.arange(angles)*2*np.pi/angles
        self.frequency = np.fft.fftfreq(angles, 1/angles)
        self.sectors = {}

    def sector(self, m):
        if m not in self.sectors:
            if m not in (0, 1, 2, 3):
                raise ValueError("expected nonnegative harmonics through three")
            if m == 1:
                test = self.r.first
                trans = tr.dm.transitions(self.bg, (1, 0), 0., 0, self.r.response.p.mode)
            else:
                basis = tr.db.basis((m, 0), self.r.orders[0])
                test = tr.df.even_fields(self.bg, basis, 0.)
                trans = tr.dm.transitions(self.bg, (m, 0), 0., self.r.orders[1])
            self.sectors[m] = test, trans
        return self.sectors[m]

    def _reconstruct(self, state):
        g = {}
        psi = [np.broadcast_to(p.rows, (self.angles, *p.rows.shape)).astype(complex)
               for p in self.bg.ket]
        for m, (wave, velocity, matter) in state.items():
            test, trans = self.sector(m)
            field = tr.df.synthesize(test, wave)
            tr.dm.attach(field, trans, matter)
            parts = gravity._jets(self.bg.y, field, field.key, 0.)
            for name, key in (("u", "st"), ("q", "qt")):
                sl = getattr(test.ix, name)
                parts[key] = -1j*np.einsum("ij...,j->i...", getattr(test, name)[:, sl],
                                           velocity[sl])
            parts.update(D=field.D, B=field.B)
            phase = np.exp(1j*m*self.phi)
            for key, x in parts.items():
                y = np.multiply.outer(phase, x).real
                if key not in g:
                    g[key] = np.zeros_like(y)
                g[key] += (2 if m else 1)*y
            for j, column in enumerate(psi):
                # attach has already conjugated the coefficients of the
                # negative sideband. At m=0 the two copies describe one ket.
                ket, bra = field.ket[j].rows, field.bra[j].rows
                if m:
                    column += np.multiply.outer(phase, ket) + np.multiply.outer(phase.conj(), bra)
                else:
                    column += .5*(ket + bra)
        g["ds"][..., 0] += self.bg.Sr
        return g, psi

    def prepare(self, state):
        """Cache the Fourier coefficients of proper-volume weighted signals."""
        bg = self.bg
        g, psi = self._reconstruct(state)
        s, lapse = bg.S + g["s"], 1 + g["f"]
        if not (np.all(s > 0) and np.all(lapse > 0)):
            raise ValueError("nonpositive scale or optical lapse on the comparison grid")
        lam, frame = np.linalg.eigh(g["q"])
        coframe = (frame*np.exp(.5*lam)[..., None, :]) @ _transpose(frame)
        obs = dict(scale=g["s"], shear=g["q"],
                   rate=_normal_rate(g, s, lapse, lam, frame))
        for key, label in (("D", "electric"), ("B", "magnetic")):
            ref = getattr(bg, key)
            physical = np.einsum("...ij,...j->...i", coframe, ref + g[key])/s[..., None]**2
            obs[label] = physical - ref/bg.S[:, None]**2

        numbers = []
        for j, label in enumerate(("spin_plus", "spin_minus")):
            pop = (abs(psi[j])**2).sum((-1, -2))
            numbers.append(float(bg.w @ pop.mean(axis=0)))
            obs[label] = (_projector(psi[j])/s[..., None, None]**3
                          - _projector(bg.ket[j].rows)/bg.S[:, None, None]**3)
        obs["charge"] = np.trace(obs["spin_plus"] - obs["spin_minus"], axis1=-2, axis2=-1).real

        # Matching the fourth-order contrasts, each snapshot carries its own
        # proper volume. The reference unit sphere has normalized volume one.
        weight = np.sqrt(bg.w*s**3)[..., None]
        signals = {}
        for name, x in obs.items():
            a = x.reshape(*s.shape, -1)*weight
            signals[name] = np.fft.fft(a, axis=0, norm="forward").reshape(self.angles, -1)
        return NS(signals=signals, volume=float(bg.w @ (s**3).mean(axis=0)),
                  numbers=numbers, charge=numbers[0]-numbers[1],
                  min_scale=float(s.min()), min_lapse=float(lapse.min()))

    def _rotation(self, a, b):
        """Align the charge dipole. Resolve missing dipoles from other profiles."""
        for k in (1, 2, 3):
            for name in sorted(a, key=lambda key: key != "charge"):
                cross = np.vdot(a[name][k], b[name][k])
                if abs(cross) <= 1.e-14*_norm(a[name])*_norm(b[name]):
                    continue
                angles = (2*np.pi*np.arange(k) - np.angle(cross))/k
                if k == 1:
                    return float(angles[0])
                # For a pure higher harmonic all these rotations agree on
                # this reference. Use one common choice for all other fields.
                def error(angle):
                    phase = np.exp(1j*angle*self.frequency)[:, None]
                    return sum(_norm(a[key] - phase*b[key])**2 for key in a)
                return float(min(angles, key=error))
        return 0.

    def measure(self, start, current):
        """Return absolute L2 norms, aligned distances and rotation lower bounds.

        A common translation multiplies each Fourier row by a unit phase.
        The reverse triangle inequality component by component gives a
        lower bound for every such translation of the resolved profiles.
        Either input can be a cached result from prepare.
        """
        if not hasattr(start, "signals"):
            start = self.prepare(start)
        if not hasattr(current, "signals"):
            current = self.prepare(current)
        a, b = start.signals, current.signals
        angle = self._rotation(a, b)
        phase = np.exp(1j*angle*self.frequency)[:, None]
        norms, residuals, lower = {}, {}, {}
        for name in a:
            norms[name] = _norm(b[name])
            residuals[name] = _norm(a[name] - phase*b[name])
            lower[name] = _norm(abs(a[name]) - abs(b[name]))
        for values in (norms, residuals, lower):
            values["em"] = float(np.hypot(values["electric"], values["magnetic"]))
        return dict(volume=current.volume, numbers=current.numbers, charge=current.charge,
                    min_scale=current.min_scale, min_lapse=current.min_lapse,
                    rotation=angle, norms=norms, residuals=residuals, lower=lower)
