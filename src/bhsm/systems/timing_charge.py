"""Canonical occupation and Maxwell terms along the saved two-axis charged direction."""
import numpy as np

from bhsm.systems import selection_modes as sm
from bhsm.systems.gap_metric import require


def packets(response, column, phase=1j):
    """Signed background and four neighboring angular sectors per column.

    The stored negative-side amplitudes are conjugates of the physical ones.
    Exchanging axes maps one column into the other up to a common sign.
    """
    mode = response.p.mode
    spin = column[:response.d.n]
    spin = spin / np.linalg.norm(spin)
    bg = np.asarray(sm.rows(mode.a, response.state[-1]))
    pairs = [{(0, 0): bg}, {(0, 0): np.asarray(sm.vacancy(bg))}]
    for t, (sector, vecs) in enumerate(mode.sectors):
        side = (-1)**t
        coeff = spin[mode.cuts[t]:mode.cuts[t+1]]
        a = np.asarray(sector.rows(vecs@(coeff if side == 1 else coeff.conj())))
        pairs[t//2][(side, 0)] = a
        # U^2 = -1 on a second exchange of the mass legs.
        other = np.asarray(sm.vacancy(a.conj()))
        pairs[1-t//2][(0, side)] = (-1)**(t//2)*phase**side*other
    return pairs


def sources(a, pairs):
    """Fourier densities and orthonormal currents of orders zero, one and two."""
    x, b = np.sqrt(a.y), np.sqrt(1-a.y)
    out = {}
    for sign, group in zip((1, -1), pairs, strict=True):
        for (i, j), left in group.items():
            for (k, l), right in group.items():
                m, n = k-i, l-j
                if (m, n) < (0, 0):
                    continue
                order = int(bool(i or j))+int(bool(k or l))
                key = m, n, order
                vals = np.asarray(sm.products(x, b, left.conj(), right), complex)
                vals[1] *= 1j
                out[key] = out.get(key, 0)+sign*vals
    out[(0, 0, 2)] -= out.pop((0, 0, 0))
    return out


def vectors(y, m, n, count):
    """Normalized scalar and transverse vector harmonics, including mixed angles."""
    g, dy = sm.radial(y, m, n, count)
    x, b = np.sqrt(y)[:, None], np.sqrt(1-y)[:, None]
    k = abs(m)+abs(n)+2*np.arange(count)
    L, M = k*(k+2), m+n
    base = np.stack((0*g, x*g, b*g))
    grad = np.stack((2*x*b*dy, 1j*m*g/x, 1j*n*g/b))
    curl = 2*base+np.stack((b*grad[1]-x*grad[2], -b*grad[0], x*grad[0]))
    rest = L*base+1j*M*grad
    fields, frequencies = [], []
    for om in (k+2, -k):
        keep = abs(om) > abs(M)
        norm = np.sqrt(2*(k[keep]+1)*abs(om[keep])*(om[keep]**2-M**2))
        fields.append((om*curl+rest)[:, :, keep]/norm)
        frequencies.extend(om[keep])
    return g[:, L > 0], L[L > 0], np.concatenate(fields, axis=2), np.array(frequencies)


def project(a, key, source, count):
    """Gauss and wave numerators before field inversion."""
    m, n, _ = key
    g, L, basis, om = vectors(a.y, m, n, count)
    rho = g.T@(a.w*source[0])
    current = np.einsum("i,aib,ai->b", a.w, basis.conj(), source[1:])
    return rho, L, current, om


def depletion(response, column):
    """Cubic RHS from normalization in the retained fundamental interactions.

    Return the phi source of (z3 G - H) x3, in the pencil's scaled coordinates.
    Normalize the largest charged component to 1. The psi vector is the
    exchanged complex conjugate. Keep the original environment Hessian.
    """
    d, mode = response.d, response.p.mode
    n = d.n
    v = column/column[np.argmax(abs(column[:n]))]
    u, y = v[:n], v[n:]
    probability = np.vdot(u, u).real
    gauss = mode.a.lam*(mode.R.T@((mode.R@u)/mode.L))
    vertex = d.h[:n, n:]
    drive = vertex@y
    diagonal = np.vdot(u, gauss+drive).real
    charge = -probability*(gauss+.5*drive)-diagonal*u
    return np.r_[charge, -.5*probability*(vertex.T@u)]


def induced(a, rhs, z, count):
    """Charge-sourced second harmonics and mean on the reference optical slice."""
    out = {}
    for key, source in rhs.items():
        m, n, order = key
        if order != 2:
            continue
        rho, L, current, om = project(a, key, source, count)
        g, _, basis, _ = vectors(a.y, m, n, count)
        freq = (m-n)*z.real+2j*z.imag
        potential = g@(a.lam*rho/L)
        vector = basis@(-a.lam*current/(om**2-freq**2))
        out[m, n] = np.vstack((potential, vector))
        out[-m, -n] = out[m, n].conj()
    return out


def apply_field(a, field, rows):
    """Apply V minus the current coupling to the two spin rows."""
    scalar, radial, first, second = field
    x, b = np.sqrt(a.y), np.sqrt(1-a.y)
    diagonal = (x*first+b*second)[:, None]*[1., -1.]
    cross = (-b*first+x*second)[:, None]*[1., -1.]
    off = 1j*radial[:, None]*[1., -1.]
    u, d = rows
    return np.stack(((scalar[:, None]+diagonal)*u+(cross-off)*d,
                     (cross+off)*u+(scalar[:, None]-diagonal)*d))


def second(response, column, z):
    """Cubic RHS in the charged rows from the new Maxwell harmonics only.

    Same normalization as depletion. The even harmonics have twice the
    first growth rate. Suppress changes of optical propagation by geometry.
    """
    d, mode = response.d, response.p.mode
    a = mode.a
    v = column/column[np.argmax(abs(column[:d.n]))]
    norm = np.linalg.norm(v[:d.n])
    groups = packets(response, v, phase=1.)
    fields = induced(a, sources(a, groups), z, len(mode.L))
    answer = np.zeros_like(v)
    for t, (sector, vecs) in enumerate(mode.sectors):
        group = groups[t//2]
        side = (-1)**t
        bg = group[0, 0]
        diagonal = np.sum(bg.conj()*apply_field(a, fields[0, 0], bg)*a.w[None, :, None]).real
        # Measure all sidebands relative to their own background phase.
        action = -diagonal*group[side, 0]
        for (i, j), rows in group.items():
            if i or j:
                action += apply_field(a, fields[side-i, -j], rows)
        u = sector.u.T@(a.w[:, None]*action[0])
        b = sector.d.T@(a.w[:, None]*action[1])
        result = vecs.T@np.vstack((u, b)).T.reshape(-1)
        answer[mode.cuts[t]:mode.cuts[t+1]] = (-1)**(t//2)*(result if side == 1 else result.conj())
    return norm**3*answer


def kernels(a, data, omega):
    """Scalar and transverse action pairings for a given optical frequency."""
    rho, L, current, om = data
    return a.lam*np.array([np.sum(abs(rho)**2/L),
                            -np.sum(abs(current)**2/(om**2-omega**2))])


def cubic(a, projected, z):
    """Coefficient of the projected first charged force at equal axis amplitudes."""
    w, g = z.real, z.imag
    def pair(m, n, order, growth):
        return kernels(a, projected[m, n, order], (m-n)*w+1j*growth*g)

    first = pair(1, 0, 1, 1)
    # The first wave evaluates the normalized current on its output side.
    # Its source depletion also induces a field at three times the growth rate.
    return dict(occupation=-first.real-.5*(first+pair(1, 0, 1, 3)),
                mean=.5*pair(0, 0, 2, 2),
                double=2*pair(2, 0, 2, 2),
                sum=pair(1, 1, 2, 2),
                difference=pair(1, -1, 2, 2))


def reference(response, column, z):
    """The original first-axis Maxwell matrix in the two vector polarizations."""
    mode = response.p.mode
    spin = column[:response.d.n]
    spin = spin/np.linalg.norm(spin)
    source = mode.R@spin, mode.L, mode.B@spin, mode.omega
    return kernels(mode.a, source, z)


def audit(response, row, z, column):
    """Isolate charged Maxwell terms in an equal-axis growth history."""
    mode = response.p.mode
    a = mode.a
    groups = packets(response, column)
    spin = column[:response.d.n]
    eta = (mode.sign@abs(spin)**2)/np.linalg.norm(spin)**2
    fraction = np.max(abs(spin)**2)/np.linalg.norm(spin)**2
    norm = [sum(np.sum(a.w*np.sum(abs(v)**2, axis=(0, 2)))
                for key, v in group.items() if key != (0, 0)) for group in groups]
    require(abs(eta) > .5 and abs(fraction-row["leading"]["strongest_charged_fraction"]) < 1.e-8,
            "saved charged motion and its signed angular form")
    require(max(abs(np.array(norm)-1)) < 1.e-10, "equal depletion of the two columns")

    rhs = sources(a, groups)
    def project_all(order):
        return {key: project(a, key, source, order) for key, source in rhs.items()}

    count = row["orders"][2]
    projected = project_all(count)
    full = cubic(a, projected, z)
    fixed = cubic(a, projected, z.real)
    coarse = cubic(a, project_all(count-10), z)
    tail = max(np.max(abs(full[k]-coarse[k])) for k in full)
    compare = np.max(abs(kernels(a, projected[1, 0, 1], z)-reference(response, column, z)))
    exchange = max(np.max(abs(kernels(a, projected[m, 0, m], m*z)
                              -kernels(a, projected[0, m, m], m*z))) for m in (1, 2))
    zero = abs(a.w@rhs[0, 0, 2][0])
    require(max(tail, compare, exchange, zero) < 1.e-11, "projection, exchange and charge")
    rate = sum(full.values()).sum()/eta
    fixed_rate = sum(fixed.values()).sum().real/eta
    _, _, current, om = projected[1, -1, 2]
    near = abs(current[om == -2][0])

    def pair(x):
        return [x.real, x.imag]

    return dict(status="Conditional electric and transverse current contribution on the optical background",
                assumptions=["unit charged norm per axis before multiplying by a common amplitude",
                             "exact occupation normalization and saved first sidebands only",
                             "no homogeneous Maxwell wave, no induced metric or extra spinor modes"],
                signed_norm=eta, largest_fraction=fraction, count=count, coarser_count=count-10,
                checks=dict(tail=tail, first=compare, exchange=exchange, mean_charge=zero),
                fixed_rate=fixed_rate, rate=pair(rate), rate_per_largest=pair(rate/fraction),
                partial_force={key: [pair(x) for x in part] for key, part in full.items()},
                mixed_current=near, mixed_detuning=2*z.real+2,
                mixed_wave_amplitude=a.lam*near/abs(4-(2*z)**2),
                full_nonlinear_response=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
