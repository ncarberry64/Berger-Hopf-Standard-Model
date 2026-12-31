"""First angular perturbation of the smooth charged equilibrium and passing streams."""
import numpy as np
from scipy.linalg import block_diag, eig

from . import encapsulation_contact as ec
from .gap_metric import require


def residues(flux, gamma, number, order):
    """Keep the dipole lapse constraint as well as all higher scalar rows."""
    previous = ec.passing(flux, gamma, number, order)
    nodes, w = np.polynomial.legendre.leggauss(order)
    p, q = np.meshgrid(nodes, nodes, indexing="ij")
    drive, slope = ec.ray_data(flux, gamma, (p+q)/2, (p-q)/2)
    a, b = np.sqrt((1+p)*(1+q))/2, np.sqrt((1-p)*(1-q))/2
    cf = ec.spectrum(a+b, 1j*(a-b), number)
    weights = np.outer(w, w)/4
    result = {}
    for k, block in previous.items():
        full = np.pad(block, ((1, 0), (1, 0)))
        if abs(k) == 1:
            dipole = np.sqrt(2)*(a if k == 1 else b)
            tmp = weights*(k*drive-slope)*dipole
            full[0] = full[:, 0] = np.r_[(tmp*dipole).sum(), np.einsum("ij,ijk->k", tmp, cf[k].real)]
        result[k] = full/gamma
    return result


def dipole(parent, state):
    """Augment the scalar matrices and return the omitted spatial dipole equation."""
    n, a, gamma = parent.number, parent.mode.a, parent.gamma
    y = a.y
    f, df = ec.sm.radial(y, 1, 0, n+1)
    u, du, lap, delta = state[1]
    s = 1+gamma*u

    def matrix(x, g):
        return x.T@((a.w*g)[:, None]*x)

    def grad(g):
        return matrix(df, g*4*y*(1-y))+matrix(f, g/y)

    mixed = matrix(f, 4*gamma*lap)+2*grad(s)
    mixed += 4*df.T@((a.w*4*y*(1-y)*gamma*du)[:, None]*f)
    stiff = 6*grad(1.)+matrix(f, 6-12*(1.5+gamma*delta)*s*s)
    require(np.max(abs(mixed[1:, 1:]-parent.mixed)) < 1.e-10 and
            np.max(abs(stiff[1:, 1:]-parent.stiff)) < 1.e-10, "same scalar geometry")
    h, g, b, d = ec.vertices(parent.mode, state, f[:, 0])
    extra = np.r_[h, b, d]
    omitted = (np.r_[g, np.zeros(len(extra)-len(g))], stiff[0, 1:], mixed[0])
    return extra, mixed[1:], omitted


def pencil(parent, state, order):
    """Linearize the passing stream poles and assemble the reciprocal equations."""
    rows, freq, signs = [], [], []
    j = parent.number
    for k, block in residues(state[3], parent.gamma, j, order).items():
        vals, vecs = np.linalg.eigh(block)
        for val, v in zip(vals, vecs.T):
            if abs(val) > 1.e-9:
                rows.append(v*np.sqrt(abs(val)))
                signs.append(np.sign(val))
                freq.append(k)
    first = parent.mode
    n, k = len(first.D), len(first.omega)
    lam = first.a.lam
    mass = 6/parent.gamma
    metric = block_diag(np.diag(first.sign), np.block([[np.zeros((k, k)), np.eye(k)/lam],
                                                       [np.eye(k)/lam, np.zeros((k, k))]]),
                        np.diag(signs), np.zeros((3*j+1, 3*j+1)))
    op = np.zeros_like(metric)
    p, r = n+2*k, n+2*k+len(rows)
    sc, speed, lapse = slice(r, r+j), slice(r+j, r+2*j), slice(r+2*j, None)
    extra, mixed, omitted = dipole(parent, state)
    metric[sc, speed] = metric[speed, sc] = -mass*np.eye(j)
    op[:p, :p] = metric[:p, :p]@parent.A
    op[p:r, p:r] = np.diag(np.multiply(signs, freq))
    op[sc, sc] = -parent.stiff/parent.gamma
    op[speed, speed] = -mass*np.eye(j)
    op[sc, lapse] = -mixed/parent.gamma
    op[lapse, sc] = op[sc, lapse].T
    op[:p, sc] = parent.V[:, :j]
    op[sc, :p] = op[:p, sc].T
    op[:r, lapse] = np.vstack((np.column_stack((extra, parent.V[:, j:])), rows))
    op[lapse, :r] = op[:r, lapse].T
    scale = np.r_[np.ones(n), np.full(2*k, np.sqrt(lam)), np.ones(len(rows)),
                  np.full(3*j+1, 1/np.sqrt(mass))]
    norm = np.outer(scale, scale)
    return op*norm, metric*norm, scale, omitted


def solve(parent, state, order, gradient):
    """Follow the first charged resonance, normalized to unit spin perturbation."""
    op, metric, scale, omitted = pencil(parent, state, order)
    roots, vectors = eig(op, metric)
    local = np.flatnonzero((abs(roots-1.) < .003) & (roots.imag > 1.e-6))
    require(len(local) == 1, "single growing pole near the first angular frequency")
    pole = roots[local[0]]
    vec = vectors[:, local[0]]
    defect = op-pole*metric
    border = np.block([[defect, -(metric@vec)[:, None]], [vec.conj()[None, :], np.zeros((1, 1))]])
    step = np.linalg.solve(border, np.r_[-defect@vec, 0.])
    vec = vec+step[:-1]
    pole += step[-1]
    mode, j = parent.mode, parent.number
    n, k = len(mode.D), len(mode.omega)
    p = n+2*k
    vec /= np.linalg.norm(vec[:n])
    residual = np.linalg.norm(op@vec-pole*(metric@vec))
    sections = (slice(n), slice(n, p), slice(p, -3*j-1), slice(-3*j-1, None))
    angular = np.array([np.vdot(vec[t], metric[t, t]@vec[t]).real for t in sections])
    energy = np.vdot(vec, op@vec).real
    b = op[-j-1:, :-j-1]
    bracket = b@np.linalg.solve(metric[:-j-1, :-j-1], b.T)
    actual = vec*scale
    rho = mode.R@actual[:n]
    center = ec.sm.radial(np.array([.5]), 1, 0, len(rho))[0][0]@rho
    shift = center/gradient
    u, h = actual[-3*j-1:-2*j-1], actual[-j-1:]
    local_scale = parent.face@u/parent.scale
    relative = shift+local_scale
    vertex, stiff, mixed = omitted
    missing = abs(parent.gamma*vertex@actual[:p]-stiff@u-mixed@h)
    err = dict(scale_dipole=missing, equation=residual, correction=abs(step[-1]),
               bracket=np.max(abs(bracket)), asymmetry=np.max(abs(op-op.T)),
               angular=abs(sum(angular)), energy=abs(energy))
    require(max(err.values()) < 1.e-8, "stationary perturbation consistency")
    return dict(profiles=j, frequency=float(pole.real), growth_rate=float(pole.imag),
                doubling_time=float(np.log(2.)/pole.imag), charge_norm=float(np.linalg.norm(rho)),
                charge_zero_amplitude=float(abs(shift)), local_scale_amplitude=float(abs(local_scale)),
                circumference_amplitude=float(abs(relative)), lapse_norm=float(np.linalg.norm(h)),
                angular=angular.tolist(), errors={key: float(x) for key, x in err.items()})


def audit(electron, circulation, selection):
    """Use the archived stationary branch and fixed-geometry rate for comparison."""
    a, state = ec.build(electron, circulation)
    rho = np.polynomial.Legendre.fit(a.y, state[0]["charge"], a.n+2*a.order, domain=[0., 1.])
    gradient = rho.deriv()(.5)
    contrast = rho.integ()(1.)-rho.integ()(.5)
    require(abs(rho(.5)) < 1.e-10 and gradient > 0 and
            abs(contrast-circulation["results"]["streams"]["contrast"]) < 1.e-9,
            "same stationary charge zero")
    scan = selection["results"]["modes"]["scan"]
    fixed, = [row["growth_rate"] for row in scan if row["azimuthal_number"] == 1]
    series = [solve(ec.Parent(a, state, j, 15, 38), state, 40, gradient) for j in (1, 2, 4, 6, 8)]
    check = solve(ec.Parent(a, state, 10, 19, 45), state, 44, gradient)
    row = series[-1]
    require(abs(row["growth_rate"]-check["growth_rate"]) < 1.e-9 and
            abs(row["circumference_amplitude"]-check["circumference_amplitude"]) < 1.e-7,
            "refinement of the charged zero and growth")
    return dict(status="conditional growing first angular mode on a smooth stationary branch",
                assumptions=["no separate material surface at the charge zero",
                             "first angular variation and reflected counterpart by symmetry",
                             "both signed columns, Maxwell polarizations and passing stationary streams",
                             "dipole lapse included, spatial scale dipole fixed and its equation checked",
                             "scalar metric only, no independent shift or tensor variation",
                             "positive Fourier amplitudes per unit spinor sideband norm"],
                orders=["spin", "Maxwell per polarization", "quadrature per conserved label"],
                primary=[15, 38, 40], refined=[19, 45, 44],
                scan=series, selected=row, refinement=check, fixed_growth=fixed,
                growth_change_fraction=row["growth_rate"]/fixed-1,
                angular_order=["signed columns", "Maxwell", "parent rays", "metric"],
                contrast=float(contrast), charge_y_derivative=float(gradient),
                full_gravity_solved=False, full_instability_proved=False, encapsulation_proved=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
