"""Lapse and optical scale linked to the charged sector and conserved ray moments."""
import numpy as np
from scipy.linalg import block_diag, eig

from . import selection_modes as sm
from .selection_rays import intensity
from .gap_metric import require


def vertices(mode, response, profile):
    """First source variations for a real radial coefficient of exp(4i phi1)."""
    a, m = mode.a, mode.m
    y, w = a.y, a.w*profile
    x, z = np.sqrt(y), np.sqrt(1-y)
    f = response[0]
    k = len(mode.L)
    t, dt = sm.toroidal(y, m, k)
    _, dg = sm.radial(y, m, 0, k)
    tor = z[:, None]*t
    pr = m*z[:, None]*t/x[:, None]/mode.omega[:k]
    ph = -2*x[:, None]*((1-y)[:, None]*dt-t)/mode.omega[:k]
    # Coupling to the scalar Coulomb constraint.
    longitudinal = -dg.T@(2*x*z*w*f["electric"])/mode.L
    h, g = (np.array(mode.vertices)@w).T
    h += mode.R.T@longitudinal
    # Curl exchanges the two transverse polarizations.
    mag = mode.omega*np.r_[ph.T@(w*f["b1"]), tor.T@(w*f["b2"])]/a.lam
    current = np.r_[tor.T@(w*z*f["current2"]), ph.T@(w*x*f["current1"])]
    displacement = np.r_[np.zeros(k), -pr.T@(w*f["electric"])/a.lam]
    return h, g, mag-current, displacement



def kernels(flux, bath, count, order=40):
    """Matrix of retarded ray residues in the orthonormal m=4 scalar harmonics."""
    x, w = np.polynomial.legendre.leggauss(order)
    p, q = np.meshgrid(x, x, indexing="ij")
    a, b = (p+q)/2, (p-q)/2
    weight = np.outer(w, w)/4
    f, dl, dr = intensity(flux, bath, a, b)
    size = 4*count+12
    t = np.exp(2j*np.pi*np.arange(size)/size)
    u, v = np.sqrt((1+p)*(1+q))/2, np.sqrt((1-p)*(1-q))/2
    z = (u[..., None]*t+v[..., None]*t.conj()).reshape(-1, size)
    polynomials = sm.basis(abs(z.ravel())**2, 4, 0, count)[0]
    waves = z[..., None]**4*polynomials.reshape(z.shape+(count,))
    coeff = np.fft.fft(waves, axis=1)/size
    require(np.max(abs(coeff.imag)) < 1.e-10, "real orbit convention")
    for k in range(-2*count-2, 2*count+3, 2):
        factors = weight*(k*(4*f+a*dl+b*dr)-4*dl)
        v = coeff[:, k, :].real
        yield k, v.T@(factors.reshape(-1, 1)*v)


def ray_blocks(flux, bath, count, order=40):
    frequencies, couplings, signs = [], [], []
    for k, block in kernels(flux, bath, count, order):
        vals, vecs = np.linalg.eigh(block)
        for val, col in zip(vals, vecs.T):
            if abs(val) > 1.e-8:
                frequencies.append(k)
                couplings.append(np.sqrt(abs(val))*col)
                signs.append(np.sign(val))
    return np.array(frequencies), np.array(couplings), np.array(signs)


def coupled(mode, response, count=1, order=40):
    """Symmetric pencil for the scalar metric projection with lapse constraint."""
    a = mode.a
    require(mode.m == 4, "fourfold scalar projection")
    gamma, y = a.lam/3, a.y
    _, state, _, flux, _ = response
    u, du, lap, delta = state
    s = 1+gamma*u
    ell = 1.5+gamma*delta
    rays, coupling, sign = ray_blocks(flux, 1.5/gamma, count, order)
    f, df = sm.radial(y, 4, 0, count)
    def integral(x, g):
        return x.T@((a.w*g)[:, None]*x)
    def grad(g):
        return integral(df, g*4*y*(1-y))+integral(f, 16*g/y)
    mixed = (integral(f, 4*gamma*lap)+2*grad(s))/gamma
    mixed += 4*df.T@((a.w*4*y*(1-y)*du)[:, None]*f)
    stiff = (6*grad(1.)+integral(f, 6-12*ell*s*s))/gamma
    mass = 6/gamma
    h, g, b, d = [np.array(x).T for x in zip(*(vertices(mode, response, row) for row in f.T))]
    n, k = len(mode.D), b.shape[0]
    p = n+2*k
    metric = block_diag(np.diag(mode.sign),
                        np.block([[np.zeros((k, k)), np.eye(k)/a.lam],
                                  [np.eye(k)/a.lam, np.zeros((k, k))]]),
                        np.diag(sign), -mass*np.eye(3*count))
    r = p+len(sign)
    op = np.zeros_like(metric)
    metric[r:, r:] = 0.
    sc, speed, lapse = (slice(r+i*count, r+(i+1)*count) for i in range(3))
    metric[sc, speed] = metric[speed, sc] = -mass*np.eye(count)
    op[:p, :p] = metric[:p, :p]@mode.matrix()
    op[p:r, p:r] = np.diag(sign*rays)
    op[sc, sc], op[speed, speed] = -stiff, -mass*np.eye(count)
    op[:n, sc] = g
    op[sc, :n] = g.T
    op[:r+count, lapse] = np.vstack((h, b, d, coupling, -mixed))
    op[lapse, :r+count] = op[:r+count, lapse].T
    # Equalize scales by congruence without changing the spectrum.
    scale = np.r_[np.ones(n), np.full(2*k, np.sqrt(a.lam)), np.ones(len(sign)),
                  np.full(3*count, 1/np.sqrt(mass))]
    scale2 = np.outer(scale, scale)
    return op*scale2, metric*scale2, scale


def branch(mode, response, count, order=40):
    op, metric, scales = coupled(mode, response, count, order)
    roots, vectors = eig(op, metric)
    idx = np.flatnonzero((abs(roots-4) < .001) & (roots.imag > 1.e-6))
    require(len(idx) == 1, "single local growing branch")
    pole = roots[idx[0]]
    v = vectors[:, idx[0]]
    # A bordered correction resolves cancellation between opposite angular contributions.
    defect = op-pole*metric
    extended = np.block([[defect, -(metric@v)[:, None]], [v.conj()[None, :], np.zeros((1, 1))]])
    step = np.linalg.solve(extended, np.r_[-defect@v, 0.])
    require(abs(step[-1]) < 1.e-9, "pole refinement")
    pole += step[-1]
    v = v+step[:-1]
    n, k = len(mode.D), len(mode.omega)
    v /= np.linalg.norm(v[:n])
    cut = n+2*k
    residual = np.linalg.norm(op@v-pole*metric@v)
    sections = (slice(n), slice(n, cut), slice(cut, -3*count), slice(-3*count, None))
    angular = [4*np.vdot(v[t], metric[t, t]@v[t]).real for t in sections]
    bracket = op[-count:, :-count]@np.linalg.solve(metric[:-count, :-count],
                                                  op[:-count, -count:])
    require(max(abs(op-op.T).flat) < 1.e-10 and np.max(abs(bracket)) < 1.e-9 and
            residual < 1.e-9 and abs(sum(angular)) < 1.e-8 and
            abs(np.vdot(v, op@v)) < 1.e-8, "angular balance and constrained eigenvalue")
    a = mode.a
    y = a.y
    pert = v*scales
    electric = response[0]["electric"]
    basis = sm.toroidal(y, 4, len(mode.L))[0]
    curl = -4*np.sqrt((1-y)/y)*electric*(basis@pert[n+k:n+k+len(mode.L)])
    signed_changes = [round(float(x), 8) for x in angular]
    return dict(radial_profiles=count, matter_order=mode.sectors[0][0].size-1, wave_order=k//2,
                real_frequency=round(pole.real, 10), growth_rate=round(pole.imag, 10),
                doubling_time=round(np.log(2)/pole.imag, 2),
                first_angular=signed_changes, second_angular=0,
                lapse_norm=round(np.linalg.norm(pert[-count:]), 12),
                scale_norm=round(np.linalg.norm(pert[-3*count:-2*count]), 12),
                density_coefficient=round(np.linalg.norm(mode.R@v[:n]), 6),
                electric_curl_coefficient_peak=round(np.max(abs(curl)), 12),
                charge_change_first_order=0.)


def audit(a, response, modes):
    mode = sm.Spectrum(a, response, 4, 15, 38)
    scan = [branch(mode, response, k) for k in (1, 2, 4, 6, 8)]
    fine = branch(sm.Spectrum(a, response, 4, 19, 45), response, 10, 44)
    selected = scan[-1]
    rate = selected["growth_rate"]
    damp = 1-rate/modes["fourfold_frequency"][1]
    require(.08 < damp < .10 and abs(fine["growth_rate"]-rate) < 1.e-9 and
            selected["first_angular"][0] < 0 < selected["first_angular"][2],
            "positive growth with transfer")
    return dict(status="linear stationary-background perturbations with dynamical scalar gravity",
                assumptions=["one fourfold harmonic family, radial scalar metric profiles",
                             "lapse constraint, conformal scale, all Fourier channels of passing rays",
                             "no shift, vector or independent tensor metric equations in this projection",
                             "quadratic exchange per squared positive Fourier amplitude at unit matter norm"],
                angular_order=["signed columns", "Maxwell", "parent rays", "metric"],
                fraction_growth_removed=round(damp, 6), scan=scan, selected=selected,
                refinement=fine, canonical_residual_below=1.e-8, full_gravity_solved=False,
                recovery_derived=False, physical_prediction=False, empirical_reference=None, relative_error=None)
