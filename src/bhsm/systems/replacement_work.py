"""Work of a growing disturbance on all first-order metric components."""
from copy import copy
from types import SimpleNamespace as NS

import numpy as np

from . import deformation_fields as df, deformation_matter as dm, deformation_gravity as gravity
from . import deformation_spin as spin, deformation_maxwell as maxwell, coupled_sky as sky
from . import timing_feedback


def reconstruct(run, tests):
    """Unscaled field coefficients, including the two electric constraints."""
    d, bg, m, ix = run.response.d, run.bg, run.response.p.mode, tests.ix
    x = d.scale*run.w
    y = x[:d.n]
    f = np.zeros(ix.size, complex)
    f[ix.u][1:] = x[d.s:d.q.start]
    f[ix.h], f[ix.b], f[ix.q] = x[d.r:d.r+d.m], x[d.r+d.m:], x[d.q]
    f[ix.A], f[ix.P] = x[d.n:d.n+d.k], x[d.n+d.k:d.c]
    f[ix.L] = bg.lam*(m.R@y)/np.sqrt(m.L)
    w = run.fields[df.A]
    e = w.D+w.h[:, None]*bg.D+df.kin.mv(w.q, bg.D)-np.cross(bg.B, w.b)
    f[ix.V] = -np.einsum("yki,yi,y->k", tests.gradV[:, ix.V].conj(), e, bg.w)/m.L
    return f, y


def optical_rows(run, ix, f):
    """Reuse transported brightness from the pencil, reintegrate the direct metric derivative."""
    d, r = run.response.d, run.response
    count, pairs = r.orders[3], d.pairs
    x, y, a, b, w, intensity, _, _ = sky.rays._grid(r.state, run.bg.gamma, d.j+16)
    lapse = slice(0, d.m)
    shear = slice(d.m, d.m+2*pairs)
    dim = shear.stop+2*count
    direct = np.zeros((dim, dim))
    steps = max(d.m, count, pairs+1)+2
    for t in (np.arange(steps)+.5)*np.pi/(2*steps):
        cols, tv = sky._sample(t, x, y, a, b, d.j, count, pairs)
        sky._add_direct(direct, cols, tv, w*intensity/steps, lapse, shear)
    direct[lapse, shear] = direct[shear, lapse].T
    order = np.r_[ix.h.start:ix.h.stop, ix.q.start:ix.q.stop, ix.b.start:ix.b.stop]
    v = (d.scale*run.w)[d.c:d.s]
    response = d.columns.T@v
    pressure = direct@f[order]
    out = np.zeros(ix.m, complex)
    out[order] = response+pressure
    ref = np.vdot(v, d.h[d.c:d.s, d.c:d.s].diagonal()*v).real
    storage = ref+np.vdot(f[order], 2*response+pressure).real
    return out, storage, ref


def at_frequency(wave, z):
    fixed = copy(wave)
    fixed.z = z
    return fixed


def fields(run):
    """Rebuild independent sector gradients at the same events."""
    bg, r, z = run.bg, run.response, run.z
    tests = df.fundamental(bg, r, z)
    ix = tests.ix
    f, y = reconstruct(run, tests)
    wave = run.fields[df.A]
    tr = dm.transitions(bg, df.A, z, 0, r.p.mode)
    c = dm.vertex(bg, tests, tr)
    spin_op = spin.static(bg, tests)
    spin_zero = spin.static(bg, at_frequency(tests, 0.))
    diag0 = tr.diag+z*r.p.mode.sign
    charged = spin_op@f+c.conj().T@y
    em = maxwell.residual(bg, [wave], tests)
    field0 = maxwell.residual(bg, [at_frequency(wave, 0.)], tests)
    es = np.vdot(f, spin_zero@f).real+2*np.vdot(y, c@f).real+np.vdot(y, diag0*y).real
    em_energy = np.vdot(f, field0).real
    optical, ray_energy, ref = optical_rows(run, ix, f)
    metric = df.select(tests, slice(ix.m))

    def geometric(t):
        return gravity.residual(bg, [at_frequency(wave, t)], metric)
    k, pos, neg, g = [geometric(t) for t in (0., 1., -1., z)]
    gyro, mass = (pos-neg)/2, k-(pos+neg)/2
    b = f[:ix.m]
    potential = np.vdot(b, k)
    kinetic = abs(z)**2*np.vdot(b, mass)
    scale_kinetic = abs(z)**2*np.vdot(b[ix.u], mass[ix.u])
    tensor_kinetic = abs(z)**2*np.vdot(b[ix.q], mass[ix.q])
    stores = dict(charged=es, maxwell=em_energy, optical=ray_energy,
                  geometry=(potential+kinetic).real)
    forces = dict(charged=-charged[:ix.m], maxwell=-em[:ix.m], optical=-optical)
    checks = dict(gravity_polynomial=max(abs(g-k-z*gyro+z**2*mass)),
                  gravity_real=max(abs(t.imag) for t in (kinetic, potential, np.vdot(b, gyro))),
                  spin=max(abs(tr.diag*y+c@f)), maxwell=max(abs((charged+em)[ix.m:])),
                  metric=max(abs(g-sum(forces.values()))),
                  scale_dipole=abs(timing_feedback.dipole(r, run.w, z)),
                  spin_rotation=abs((np.vdot(f, (spin_op-spin_zero)@f)/z).imag),
                  no_metric_gyro_work=abs(np.real(1j*z.conjugate()*np.vdot(b, z*gyro))),
                  linear=max(abs(r.d.h@run.w-z*(r.d.g@run.w))),
                  constraints=max(abs(r.constraints@run.w[:r.d.r])))
    return NS(f=f, b=b, y=y, ix=ix, z=z, g=g, forces=forces, stores=stores, ref=ref,
              current=np.vdot(f[ix.m:], charged[ix.m:]), checks=checks, k=k, mass=mass,
              gravity=dict(potential=potential.real, kinetic=kinetic.real,
                           scale_kinetic=scale_kinetic.real, tensor_kinetic=tensor_kinetic.real))


def projection(z, value):
    """Twice the complex metric contraction for a positive mode with its real partner."""
    return dict(in_phase=2*value.real, quadrature=2*value.imag,
                power=2*(1j*z.conjugate()*value).real)


def assess(s):
    g, z, b, ix = s.g, s.z, s.b, s.ix
    rate = 2*z.imag
    projections = {}
    spatial = np.r_[ix.u.start:ix.u.stop, ix.q.start:ix.q.stop]
    for name, part in dict(all=slice(None), spatial=spatial, scale=ix.u, lapse=ix.h,
                           shift=ix.b, shear=ix.q).items():
        projections[name] = {k: projection(z, np.vdot(b[part], row[part]))
                             for k, row in dict(**s.forces, required=g).items()}
    total = projections["all"]
    powers = {k:v["power"] for k,v in total.items()}
    into_spin = projection(z, s.current)["power"]
    checks = dict(s.checks, total_energy=abs(sum(s.stores.values())),
                  power=abs(sum(powers[k] for k in s.forces)-powers["required"]),
                  optical_work=abs(powers["optical"]+rate*s.stores["optical"]),
                  charged_work=abs(powers["charged"]-into_spin+rate*s.stores["charged"]),
                  maxwell_work=abs(powers["maxwell"]+into_spin+rate*s.stores["maxwell"]),
                  gravity_work=abs(powers["required"]-rate*s.stores["geometry"]))
    return dict(projections=projections, energy=s.stores, gravity=s.gravity, reference=s.ref,
                electromagnetic_to_charged=into_spin, checks=checks,
                per_cycle={k:p*np.expm1(rate*2*np.pi)/rate for k,p in powers.items()})


def hermitian(matrix):
    return (matrix+matrix.conj().T)/2


def pair(a):
    return np.stack((a.real, a.imag), axis=-1)


def interval(lam, time):
    """Analytic integral of the beat and growth factor, including the coincident limit."""
    out = np.full(lam.shape, time, dtype=complex)
    np.divide(np.expm1(time*lam), lam, out=out, where=lam != 0)
    return out


def mixtures(states):
    """All complex mixtures on one spatial axis. Include every interference term."""
    from scipy.linalg import eigvalsh
    z = np.asarray([s.z for s in states])
    lam = 1j*(z.conj()[:, None]-z[None, :])

    def columns(get):
        return np.column_stack([get(s) for s in states])

    b = columns(lambda s: s.b)
    k = b.conj().T@columns(lambda s: s.k)
    mass = b.conj().T@columns(lambda s: s.mass)
    energy = k+np.outer(z.conj(), z)*mass
    scales = np.sqrt(energy.diagonal().real)
    basis = np.outer(scales, scales)
    conjugate_speed = (-1j*b*z).conj().T
    work = {name:2*hermitian(conjugate_speed@columns(lambda s:s.forces[name]))
            for name in states[0].forces}
    net = sum(work.values())
    dynamic = 2*hermitian(conjugate_speed@columns(lambda s:s.g))
    metric = hermitian(energy)/basis
    checks = dict(hermitian=np.max(abs(energy-energy.conj().T)),
                  sector_sum=np.max(abs(net-dynamic)), derivative=np.max(abs(net-lam*energy)))
    records = []
    for turns in (0, 1, 2, 5, 10, 50, 100):
        t = turns*2*np.pi
        obj = net if turns == 0 else net*interval(lam, t)
        analytic = lam if turns == 0 else np.expm1(lam*t)
        scaled = hermitian(obj)/basis
        row = dict(turns=turns, scaled_bounds=eigvalsh(scaled),
                   storage_gap=np.max(abs(obj-analytic*energy)))
        if eigvalsh(metric)[0] > 0:
            row["relative_bounds"] = eigvalsh(scaled, metric)
        records.append(row)
    return dict(checks=checks, energy=pair(energy), metric_spectrum=eigvalsh(metric),
                sector_powers={name:pair(w) for name,w in work.items()},
                net=pair(net), intervals=records)


def shape_columns(run):
    """Positive norms of the relative spatial shear and the signed charge harmonic."""
    from . import deformation_marker as marker
    wave, bg = run.fields[df.A], run.bg
    _, rho = marker._data(run, {}, None)
    # Proper background weighting for shear. Signed charge per proper spatial volume.
    weight = np.sqrt(bg.w*bg.S**3)
    charge = (rho[1][df.A]-3*wave.u/bg.S*rho[0][df.O])/bg.S**3
    return dict(shear=(weight[:, None, None]*wave.q).ravel(), charge=weight*charge)


def positive_norms(states, shapes):
    """Extremal fractional changes for arbitrary initial phases and magnitudes."""
    from scipy.linalg import eigvalsh
    z = np.asarray([s.z for s in states])
    lam = 1j*(z.conj()[:, None]-z[None, :])
    out = {}
    for key in shapes[0]:
        v = np.column_stack([s[key] for s in shapes])
        gram = 2*v.conj().T@v
        scale = np.sqrt(gram.diagonal().real)
        normalized = gram/np.outer(scale, scale)
        average = normalized*interval(lam, 2*np.pi)/(2*np.pi)
        rows = []
        for turns in (1, 2, 5, 10, 50, 100):
            growth = np.expm1(lam*(turns*2*np.pi))
            rows.append(dict(turns=turns,
                             endpoint=eigvalsh(hermitian(normalized*growth), normalized),
                             averaged=eigvalsh(hermitian(average*growth), average)))
        out[key] = dict(gram=pair(gram), spectrum=eigvalsh(normalized), intervals=rows)
    return out
