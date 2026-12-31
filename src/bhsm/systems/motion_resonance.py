"""Mixed-sign periodic columns with angular transport, Maxwell fields and raw stress."""
import numpy as np
from scipy.optimize import root

from . import cycle_shear, cycle_source
from .exchange_levels import Levels
from .gap_metric import require
from .organize_flow import Response, array, environment, number
from .preparation_force import Stresses
from .preparation_waves import Waves
from .recurrence_pressure import MEAN


def angular(layer, frequency):
    """Two response matrices. At zero frequency add the inventory separately."""
    if frequency == 0:
        return layer.l1, layer.susceptibility
    h = cycle_source.harmonic(layer.skin, frequency, layer.mass)
    return tuple(np.pad(np.linalg.inv(m), (0, layer.degree-h.rank))
                 for m in (h.active, h.transparent))


def compliance(layer, frequency):
    """High frequency diagonal and shear stiffness agree after the rays are eliminated."""
    require(frequency == 0 or frequency > 4, "away from tensor lines")
    stiffness = MEAN if not frequency else np.repeat(np.diag(cycle_shear.transfer(frequency)), 2)
    return -6/layer.loop.scale**2/stiffness


def linear_shift(levels, n, weight):
    """Secular shifts of the two parent levels on the free comparison."""
    layer = levels.layer
    r, p = layer.r, weight
    i = levels.first
    j = i-(n-12)//2
    require(levels.e[i]-levels.e[j] == n, "chosen gap")

    def moments(op):
        return p*op[:, i, i]+(1-p)*op[:, j, j], op[:, i, j]

    q, m, s, d = levels.v, levels.magnetic, levels.spin, levels.direct
    rho, current, spin, stress = map(moments, (q, m, s, d))
    a, b = np.array(layer.steady_fields(2*spin[0]))/layer.unit
    x, y = (z@(2*spin[1])/layer.unit**2 for z in angular(layer, n))
    gauss = 2*r.a.lam/r.gauss
    den = r.omega2-n*n
    require(np.max(abs(current[1][den == 0])) < 1.e-10, "bare transverse cancellation")
    static = [gauss*rho[0], -r.a.lam*current[0]/r.omega2, a, -b,
              2*compliance(layer, 0)*stress[0]]
    wave = [gauss*rho[1], -r.a.lam*current[1]/np.where(den == 0, np.inf, den), x, y,
            2*compliance(layer, n)*stress[1]]

    def contributions(u, v, coefficients):
        return np.array([op[:, u, v]@w for op, w in zip((q, m, s, s, d), coefficients)])

    mix = contributions(i, j, wave)
    return contributions(i, i, static)+(1-p)*mix, contributions(j, j, static)+p*mix


def phase(levels, n, weight):
    """Solve the affine relative-frequency condition before the nonlinear fit."""
    def mismatch(p):
        a, b = linear_shift(levels, n, p)
        return a-b

    low, high = [mismatch(p).sum() for p in (0., 1.)]
    shift = mismatch(weight)
    require(abs(shift.sum()-(1-weight)*low-weight*high) < 1.e-12, "affine frequency drift")
    return dict(degree=levels.layer.degree, frequency=n, endpoints=array([low, high]),
                difference=number(shift.sum()), contributions=array(shift),
                positive=number(low/(low-high)) if low*high < 0 else None,
                requires_extra_angular_rows=n <= 2*levels.layer.degree)


class Fit:
    """One chosen beat. Solve all temporal modes with the real time-reversal symmetry."""

    def __init__(self, l, n=16, K=4, N=None):
        self.l, self.n, self.K = l, n, K
        self.N = N = N or 8*K+1
        require(K >= 3 and N % 2 and N >= 8*K+1, "temporal mode resolution")
        self.s = Stresses(l.layer, subtract_reference=False)
        self.k = np.arange(-K, K+1)
        self.w = n*np.arange(K+1)[:, None]
        dc = l.e[None, :]-self.k[:, None]*n-6.5
        dp = l.layer.r.omega2[None, :]-self.w**2
        self.rc, self.rp = np.where(dc == 0), np.where(dp == 0)
        self.nc = len(self.rc[0])
        self.Dc, self.Dp = np.where(dc == 0, np.inf, dc), np.where(dp == 0, np.inf, dp)
        t = np.arange(N)*2*np.pi/N
        self.C = np.exp(-1j*np.outer(t, self.k))
        self.P = np.cos(np.outer(t, np.arange(K+1)))*np.r_[1, 2*np.ones(K)]
        self.V = -2*np.sin(np.outer(t, np.arange(K+1)))
        self.shift = np.array([sum(angular(l.layer, n*i))/l.layer.unit**2
                               for i in range(N//2+1)])
        self.deform = np.array([compliance(l.layer, n*i) for i in range(N//2+1)])
        self.offset = np.subtract(*l.layer.steady_fields(np.zeros(l.layer.degree)))/l.layer.unit

    def states(self, c, p, v):
        """Strip only the common phase, without rotating the environmental variables."""
        x = (self.C@c)@self.l.p.T
        return np.column_stack((x.real, x.imag, self.P@p, self.V@v))

    def response(self, x):
        """Use the steady inventory and active angular rows. Test missing rows separately."""
        src = [self.l.layer.sources(u) for u in x]
        moment = np.array([z[2] for z in src])
        pressure = np.array([self.s.evaluate(u, np.zeros(4))[0] for u in x])
        coeff = np.einsum("tij,tj->ti", self.shift, np.fft.rfft(moment, axis=0))
        sigma = np.fft.irfft(coeff, axis=0, n=self.N)+self.offset
        d = np.fft.irfft(self.deform*np.fft.rfft(pressure, axis=0), axis=0, n=self.N)
        return src, moment, pressure, sigma, d

    def forces(self, c, p, v):
        """Interaction coefficients after subtracting exactly soluble free terms."""
        l, layer = self.l, self.l.layer
        r = layer.r
        x = self.states(c, p, v)
        src, _, _, sigma, strain = self.response(x)
        dx = np.array([layer.rate(u, s, a)+self.s.evaluate(u, b)[1]
                       for u, s, a, b in zip(x, src, sigma, strain)])
        re, im, dp, dv = np.split(dx, [r.size, 2*r.size, 2*r.size+r.a.field_order], axis=1)
        dc = (-im+1j*re)@l.p-(self.C@c)*l.e
        g = dp-self.V@v
        f = dv+(self.P@p)*r.omega2
        return (np.fft.ifft(dc, axis=0).real[self.k], np.fft.ifft(f, axis=0).real[:self.K+1],
                -np.fft.ifft(g, axis=0).imag[:self.K+1])

    def evaluate(self, t, iterations=8, full=False):
        """Eliminate nonresonant amplitudes. No evolution in physical time."""
        c, p = np.zeros_like(self.Dc), np.zeros_like(self.Dp)
        c[self.rc], p[self.rp] = t[1:self.nc+1], t[self.nc+1:]*1.e-4
        v = p*self.w
        for _ in range(iterations):
            dc, f, g = self.forces(c, p, v)
            cn = (t[0]*1.e-3*c-dc)/self.Dc
            cn[self.rc] = c[self.rc]
            pn = (f-self.w*g)/self.Dp
            pn[self.rp] = p[self.rp]
            c, p, v = cn, pn, self.w*pn-g
        residual = np.r_[np.linalg.norm(c)-1, (dc-c*t[0]*1.e-3)[self.rc]*1.e3,
                         (f-self.w*g)[self.rp]*1.e5]
        return (residual, c, p, v) if full else residual

    def solve(self):
        """Use the first-order compatibility root without holding either weight fixed."""
        p = phase(self.l, self.n, .5)["positive"]
        require(p is not None, "two-level phase seed")
        initial = np.zeros_like(self.Dc)
        initial[self.K-1, self.l.first-(self.n-12)//2] = np.sqrt(1-p)
        initial[self.K, self.l.first] = np.sqrt(p)
        guess = np.r_[1.e3*linear_shift(self.l, self.n, p)[0].sum(),
                      initial[self.rc], np.zeros(len(self.rp[0]))]
        sol = root(self.evaluate, guess, tol=1.e-10)
        residual, c, p, v = self.evaluate(sol.x, 12, True)
        require(max(abs(residual)) < 1.e-9, "coupled spectral solve")
        return sol.x, c, p, v


def _sky(symbol, w, n, q, trace=None):
    """Regular age harmonics and the optional translating wave that fixes a cut value."""
    sky = {m: -m*(vertex@w)/(n+m) for m, vertex in symbol.items()}
    if trace is not None:
        sky[-n] = trace-sum(sky.values())
    energy = sum(np.vdot(h, q@h).real for h in sky.values())
    moment = sum(vertex.conj().T@q@sky[m] for m, vertex in symbol.items())
    return energy, moment


def _angular_energy(layer, key, drive, n):
    """Energy of both angular directions, including layer velocity and displacement."""
    m, skin = layer.loop, layer.skin
    a, b = (matrix@drive for matrix in angular(layer, n))
    b = -b
    v = skin.k2*(skin.c@a)/(n*n-skin.k2)
    x = (v+skin.c@a)/n
    e, first = _sky(key, a, n, m.q, skin.u@v)
    f, second = _sky(key, b, n, m.q)
    err = max(np.linalg.norm(a/m.a-drive-first-layer.mass*skin.c.T@v),
              np.linalg.norm(b/m.a+drive-second))
    return e+f+(a*a+b*b)@(1/m.a)+layer.mass*(v@v+x@(skin.k2*x)), err


def _tensor_energy(waves, key, load, shape, n):
    """Full shear cut condition and the diagonal solution with no free ray wave."""
    a = shape/waves.scale
    cut = np.zeros(waves.n, dtype=complex)
    for m, vertex in key.items():
        cut -= n*(vertex@a)/(n+m)
    cut[waves.split == 0] = 0.
    energy, moment = _sky(key, a, n, waves.q)
    energy += np.vdot(cut, waves.q@cut).real
    err = np.linalg.norm((waves.freq2-n*n)*a+waves.scale*load+moment)
    return energy+a@((waves.freq2+n*n)*a+2*(waves.scale*load+moment.real)), err


def balance(fit, states, moment, pressure, strain):
    """Time-mean live energy from all the reconstructed ray harmonics."""
    layer = fit.l.layer
    w, response = Waves(layer), Response(layer)
    def coefficients(y):
        return np.fft.rfft(y, axis=0).real/fit.N
    drive, load, d = map(coefficients, (moment/layer.unit, pressure, strain))
    a, b = response.shifts(drive[0])
    offset = layer.mass*layer.skin.c[0]*layer.inventory/(layer.mass+1/6)
    bare = np.mean([layer.bare(u) for u in states])
    steady = response.base+.5*((drive[0]+offset)@a-drive[0]@b+load[0]@d[0])
    key = cycle_source.symbol_modes(layer.loop)
    tensor = _tensor_modes(w)
    energy = error = 0.
    for i in range(1, 4*fit.K+1):
        e, u = _angular_energy(layer, key, drive[i], i*fit.n)
        f, v = _tensor_energy(w, tensor, load[i], d[i], i*fit.n)
        energy += e+f
        error = max(error, u, v)
    return dict(live=number(bare+steady+energy), bare=number(bare),
                static_part=number(steady), moving_part=number(energy),
                response_error=number(error))


def _tensor_modes(waves):
    """Age Fourier expansion of the four tensor symbols."""
    phases = 2*np.pi*np.arange(9)/9
    modes = np.fft.fft([waves.rotation(x)@waves.k for x in phases], axis=0)/9
    return {m: modes[m] for m in (-4, -2, 0, 2, 4)}


def verify(fit, result):
    """Reconstruct all harmonics, including the nonlinear tails outside the solved modes."""
    t, c, p, v = result
    phase_rate = 6.5+.001*t[0]
    l, n, k = fit.l, fit.n, fit.K
    grid = Fit(l, n, k, 14*k+1)
    layer = l.layer
    x = grid.states(c, p, v)
    src, moment, pressure, sigma, strain = grid.response(x)
    dx = np.array([layer.rate(u, z, a)+grid.s.evaluate(u, d)[1]
                   for u, z, a, d in zip(x, src, sigma, strain)])
    derivative = -1j*grid.C@((phase_rate+n*grid.k[:, None])*c)@l.p.T
    residual = dx-np.column_stack((derivative.real, derivative.imag,
                                    grid.V@(grid.w*p), -grid.P@(grid.w*v)))
    def envelope(y):
        z = np.fft.fft(y, axis=0)/grid.N
        return np.sum(abs(z), axis=0)
    error = np.max(envelope(residual))
    raw = grid.C@c@l.p.T
    contrast = 1-2*np.einsum("ti,ij,tj->t", raw.conj(), layer.r.mass, raw).real
    floor = 2*np.mean(contrast)-envelope(contrast)
    norm_error = envelope(np.sum(abs(raw)**2, axis=1)-1.)
    positive = np.sum(abs((grid.C@c)[:, l.e > 0])**2, axis=1)
    mean = moment.mean(axis=0)
    geom = (layer.l1-layer.susceptibility)@mean/layer.unit/layer.loop.scale
    j1 = np.fft.rfft(moment, axis=0)[1].real/grid.N
    h = cycle_source.harmonic(layer.skin, n)
    missing = h.residual(j1)[h.rank:]
    data = dict(degree=layer.degree, frequency=n, phase_rate=number(phase_rate),
                positive=number(np.mean(positive)), positive_variation=number(np.ptp(positive)),
                mean_angular=array(mean), geometric=array(geom), contrast_floor=number(floor),
                angular_line=number(np.linalg.norm(j1)),
                projected_only=bool(len(missing)), missing_angular_rows=array(missing),
                current_residual=number(error), norm_residual=number(norm_error),
                resonant_potential=array(p[grid.rp]), strain_peak=number(np.max(abs(strain))))
    if not len(missing):
        data.update(balance(grid, x, moment, pressure, strain))
    return data


def candidate(levels, n, K=4, *, save=False):
    """Separate projected solutions from candidates that pass all angular rows."""
    fit = Fit(levels, n, K)
    solution = fit.solve()
    data = verify(fit, solution)
    require(data["current_residual"] < 1.e-10 and data["norm_residual"] < 1.e-11
            and data["contrast_floor"] > .1, "retained and omitted temporal frequencies")
    if data["missing_angular_rows"]:
        require(np.linalg.norm(data["missing_angular_rows"]) > 3.e-4,
                "unmet angular equations at higher degree")
    else:
        require(data["response_error"] < 1.e-10, "ray response consistency")
        if save:
            t, c, p, v = solution
            data["coefficients"] = dict(k=K, nu=6.5+.001*t[0], levels=array(levels.e),
                                        column=c.tolist(), potential=p.tolist(), speed=v.tolist())
    return data


def audit(electron, record):
    """Compare integer gaps, fit periodic solutions and vary temporal and spatial cutoffs."""
    levels = {degree: Levels(environment(electron, 5, degree, 10)) for degree in (7, 8, 9)}
    restart = record["restart"]
    require(restart["turns"] == 432 and record["levels"] == array(levels[7].e), "level origin")
    column = levels[7].amplitudes(np.array(restart["state"][:levels[7].layer.size]))
    weight = np.linalg.norm(column[levels[7].e > 0])**2
    comparison = [phase(levels[d], n, weight) for d in (7, 9) for n in range(14, 25, 2)]
    solutions = {str(n): candidate(levels[7 if n == 16 else 9], n, save=True)
                 for n in (16, 20, 22)}
    higher = [candidate(levels[d], 16) for d in (8, 9)]
    order = candidate(Levels(environment(electron, 5, 7, 12)), 16)
    temporal = candidate(levels[7], 16, 3)
    main = solutions["16"]
    for trial in (order, temporal):
        for key in ("live", "positive", "phase_rate", "contrast_floor"):
            require(abs(trial[key]-main[key]) < 1.e-7, "spectral comparison")
    return dict(status="conditional finite spectral candidates",
                assumptions=["real coefficients in one rotating frame and an integer beat",
                             "matched inventories, zero extra transparent waves",
                             "four raw pressures, linear parent response, both mass blocks"],
                input_positive=number(weight), first_order=comparison, candidates=solutions,
                angular_rejections=higher, radial_twelve=order, temporal_three=temporal,
                energy_drop_to_sixteen=number(record["periods"][-1]["live"]-main["live"]),
                exact_orbit_proved=False, attraction_proved=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
