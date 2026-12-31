"""Independent longitudinal momentum projections on the restored angular harmonics."""
from itertools import combinations_with_replacement
import numpy as np

from . import deformation_fields as df, deformation_gravity as gravity
from . import deformation_matter as matter, deformation_maxwell as maxwell
from . import deformation_optical as optics, deformation_spin as spin
from . import selection_modes as sm


def longitudinal(bg, case, count):
    """Unit reference gradients, including the mean-sector nonconstant profiles."""
    ix = case.test.ix
    if len(case.test.lap) < count:
        raise ValueError("insufficient nonconstant scalar profiles")
    part = slice(ix.V.start, ix.V.start+count)
    tests = df.select(case.test, part)
    tests.b = tests.gradV/np.sqrt(case.test.lap[:count])[None, :, None]
    tests.br = df.derivative(bg, case.key, tests.b)
    tests.V = np.zeros_like(tests.V)
    tests.gradV = np.zeros_like(tests.gradV)
    return tests


def optical(run, case, count):
    """Pair the second-order brightness with the test gradient along the orbit."""
    grid, key = run.grid, case.key
    start = int(key == df.O)
    norm = np.sqrt(case.test.lap[:count])
    m, n = key
    signal, values = [], []
    cached = hasattr(case, "induced")
    ix = case.test.ix
    wave = case.wave[ix.h.start:ix.m]
    for t in grid.times:
        z, w, _ = grid.orbit(t)
        phase = (z/abs(z))**m*(w/abs(w))**n
        profile = sm.radial((abs(z)**2).ravel(), m, n, start+count)[0][:, start:]
        values.append(phase[..., None]*(profile/norm).reshape(z.shape+(count,)))
        if not cached:
            raw = optics._columns(grid, case.basis, t)[0]
            signal.append((raw@wave).reshape(z.shape))
    induced = case.induced if cached else grid.invert(grid.direct(grid.jet(np.stack(signal), key), key), key, case.z)
    case.induced = induced
    gradients = np.fft.ifft(1j*grid.k[..., None]*np.fft.fft(np.stack(values), axis=0), axis=0)
    b2 = run.cache["second"][key]
    def project(three):
        return -np.einsum("tijk,tij,ij->k", gradients.conj(), three, grid.weights)/grid.steps
    return project(b2), project(induced)


def evaluate(run, case, count=4):
    """Contributions from unconstrained test rows at the solved and driving frequencies."""
    bg, key = run.bg, case.key
    tests = longitudinal(bg, case, count)
    adjoint = df.select(tests, slice(None), reverse=True, test=True)
    field = case.field
    g = gravity.residual(bg, [field], tests)
    e = maxwell.residual(bg, [field], tests)
    m = matter.integrate(bg, spin.op(bg, [adjoint, field]), spin.stationary(bg))
    m += matter.vertex(bg, tests, case.trans).conj().T@case.matter
    for i, j in combinations_with_replacement(run.fields, 2):
        if df.add(i, j) == key:
            waves = [run.fields[i], run.fields[j]]
            g += gravity.residual(bg, waves, tests)
            e += maxwell.residual(bg, waves, tests)
            m += matter.source(bg, waves, tests, case.trans)[0]
    load, induced = optical(run, case, count)
    return np.stack((g, e, m, load, induced))


def audit(run, sol, count=4):
    """Reconstruct gradient shift rows outside the transverse solve."""
    keys = list(sol)
    data = np.stack([evaluate(run, sol[key], count) for key in keys])
    residuals = data.sum(axis=1)
    absolute = np.max(abs(residuals), axis=1)
    scales = np.max(abs(data), axis=(1, 2))
    return dict(keys=keys, count=count,
                terms=["gravity", "Maxwell", "charged", "driven paths", "induced paths"],
                maximum=np.max(absolute), worst_by_sector=absolute, scales=scales,
                norm_by_term=np.linalg.norm(data, axis=2),
                residuals=np.stack((residuals.real, residuals.imag), axis=-1))
