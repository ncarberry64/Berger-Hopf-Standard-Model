"""Conditional one-passage redistribution in the conserved optical ray labels."""
import numpy as np
from scipy.optimize import root
from scipy.special import eval_jacobi

from .directional_vertices import coefficients, shape
from .gap_metric import require
from .transfer_rays import population, stationary


def angular(p, m, count):
    """Complementary angular symbols on an unperturbed complete path."""
    a = ((p+m)/2)[..., None]
    b = ((p-m)/2)[..., None]
    x = np.maximum(0., (1-p*p)*(1-m*m))
    angles = np.pi*np.arange(2*count+2)/(2*count+2)
    t = (p*m)[..., None]+np.sqrt(x)[..., None]*np.cos(2*angles)
    return np.stack([np.sqrt(j+1)*(a*eval_jacobi(j, 0, 1, t)+b*eval_jacobi(j, 0, 1, -t))
                     for j in range(1, count+1)], axis=-1)


def rectangle(lower, upper, order):
    """Integrate over positive L1, folding the other half by joint reversal."""
    nodes, w = np.polynomial.legendre.leggauss(order)
    u = ((upper+lower+(upper-lower)*nodes)/2)[:, None]
    v = (1-u)*nodes
    weight = np.outer(w, w)*(1-u)*(upper-lower)/2
    return u, v, weight


def moments(flux, bounds, count=0, order=36):
    u, v, weight = rectangle(*bounds, order)
    delta = 2*(u*flux.odd(u*u)-v*flux.odd(v*v))
    weighted = weight*delta
    rigid = np.array([(weighted*u).sum(), (weighted*v).sum()])
    if not count:
        return rigid
    symbol = angular(u+v, u-v, count).mean(axis=-2)
    return np.r_[rigid, np.einsum("ij,ijl->l", weighted, symbol)]


def band(flux):
    """A nontrivial root of just the two global angular constraints."""
    match = root(lambda t: moments(flux, t), [.18, .71], tol=1e-12)
    lo, hi = match.x
    require(0 < lo < .4 < .6 < hi < 1 and max(abs(moments(flux, match.x))) < 1.e-11,
            "balanced incidence band")
    # Boundary derivatives use the local incident density rather than the root solver.
    node, w = np.polynomial.legendre.leggauss(48)
    columns = []
    for u, sign in [(lo, -1), (hi, 1)]:
        v = (1-u)*node
        change = 2*(u*flux.odd(u*u)-v*flux.odd(v*v))
        columns.append(sign*(1-u)*np.array([u*(w@change), w@(v*change)]))
    jac = np.column_stack(columns)
    require(abs(np.linalg.det(jac)) > 1, "transverse root")
    return match.x, jac


def modes(flux, gamma, count, order):
    """Keep the entire odd angular and tensor response through the selected degree."""
    x, w = np.polynomial.legendre.leggauss(order)
    p, m = np.meshgrid(x, x)
    labels = [(j, shear) for j in range(1, count+1, 2) for shear in [False, True]]
    norms = []
    for j, shear in labels:
        g = shape(j, shear, (1+x)/2)[0]
        norms.append(np.sqrt(w@((g*g).sum(axis=0)+g[3]**2)/2))
    odd = angular(p, m, count)
    shifts = np.fft.rfft(odd, axis=2).real[:, :, 1:count+1]/odd.shape[2]
    strains = coefficients(p, m, labels, norms, rotations=0)[:, :, :count, 1:]
    symbols = np.concatenate((shifts, strains), axis=-1)
    _, z = population(flux, gamma, p, m)
    weights = (np.outer(w, w)/4*z).ravel()
    factors, freq = [], []
    for j in range(count):
        k = 2*(j+1)
        t = symbols[:, :, j].reshape(len(weights), -1)
        gram = 2*k*k*(t.T*weights)@t
        eig, v = np.linalg.eigh(gram)
        require(eig[0] > -1.e-7, "passing mode inertia")
        keep = eig > 1.e-7
        factors.append(v[:, keep]*np.sqrt(eig[keep]))
        freq.extend([k]*sum(keep))
    c = np.hstack(factors)
    r, strain = c[:count], c[count:]
    a = np.diag([gamma/(2*j*(j+2)) for j in range(1, count+1)])
    stiffness = np.diag([4*(j+1)*(j+2)+.8 for j, _ in labels])
    h = np.block([[np.diag(np.square(freq))+r.T@a@r, np.sqrt(gamma)*strain.T],
                  [np.sqrt(gamma)*strain, stiffness]])
    observed = a@np.c_[r, np.zeros((count, len(labels)))]
    return a, h, observed


def passage(flux, bounds, count, order=44):
    """Fourier series of dJ/dt from one outward crossing at y=|L1| per orbit."""
    x, w = np.polynomial.legendre.leggauss(order)
    lo, hi = bounds
    u = ((hi+lo+(hi-lo)*x)/2)[:, None]
    v = (1-u)*np.sin(np.pi*x/2)
    change = 2*(u*flux.odd(u*u)-v*flux.odd(v*v))
    wt = change*np.outer(w, w)*(hi-lo)/2*(1-u)*np.cos(np.pi*x/2)*np.pi/2
    mid = u*u-v*v
    cx = 2*u-1-mid
    sx = 2*np.sqrt(u)*(1-u)*np.cos(np.pi*x/2)
    t = np.pi*np.arange(2*count+1)/(2*count+1)
    y = mid[..., None]+cx[..., None]*np.cos(2*t)+sx[..., None]*np.sin(2*t)
    rates = []
    for j in range(1, count+1):
        r = np.sqrt(j+1)*(u[..., None]*eval_jacobi(j, 0, 1, y)
                           +v[..., None]*eval_jacobi(j, 0, 1, -y))
        rates.append(np.einsum("uv,uvt->t", wt, r)/np.pi)
    return np.fft.fft(np.array(rates), axis=1)/len(t)


def expose(h, observed, rates):
    """Residual normal mode phasors after the finite passage, including the shift response."""
    freq, rotation = np.linalg.eigh(h)
    nu = np.sqrt(freq)
    k = np.fft.fftfreq(rates.shape[1])*rates.shape[1]
    tick = np.pi*(nu[:, None]+2*k)/2
    kernel = np.pi*np.sinc(tick/np.pi)*np.exp(1j*tick)
    phasors = np.sum((rotation.T@observed.T@rates)*kernel, axis=1)/nu
    return nu, rotation, phasors


def visits(freq, phasors, weights):
    weights = np.asarray(weights)
    return phasors*(np.exp(1j*np.pi*np.outer(freq, np.arange(len(weights))))@weights)


def floor(nu, z, eq, variation):
    """Abel summation over visits. variation includes both zero extensions."""
    divisor = abs(np.sin(nu*np.pi/2))
    factor = np.minimum(1., variation/np.maximum(divisor, 1.e-15))
    return eq-abs(z)@factor


def signal(nu, phasors, eq, times):
    return eq+np.real(np.exp(-1j*np.outer(times, nu))@phasors)


def evaluate(model, b, rates):
    """Compare end states with the same redirected fraction in one or several visits."""
    a, h, observed = model
    read = np.zeros(len(b))
    read[:3] = [-8*np.sqrt(2)/15, 8*np.sqrt(3)/35, 16/35]
    require(np.linalg.eigvalsh(h)[0] > 3.9, "positive geometry and response energy")
    compression = observed@np.linalg.solve(h, observed.T)
    eq = read@(a-compression)@b
    optimum = b@(a-compression)@b/2
    sensitivity = read@compression@read
    require(np.max(abs(np.pi*rates[:, 0]-b)) < 1.e-10, "complete incidence sweep")
    nu, rotation, z = expose(h, observed, rates)
    d = (read@observed@rotation)*z/nu
    single = signal(nu, d, eq, np.pi*np.array([1.5, 1.75]))
    train = visits(nu, z, np.ones(7)/7)
    seven = visits(nu, d, np.ones(7)/7)
    broad = floor(nu, d, eq, 1/7)
    require(single[0] > 0 > single[1] and broad > 6.e-7, "change of sign and retention")
    # Remove a common delay first. Each remaining phase error is at most nu*|delay|.
    speed = np.pi*(abs(d)@nu)
    long_train = floor(nu, d, eq, 1/12)
    require(broad > .004*speed and long_train > .028*speed and eq-abs(seven).sum() > .012*speed,
            "timing margins as fractions of a radial return")
    data = dict(variation_delay_limit=broad/speed, slow_delay_limit=long_train/speed,
                equal_delay_limit=(eq-abs(seven).sum())/speed, safe_added_energy=broad**2/(2*sensitivity),
                mean_squared_speed_floor=105*broad**2/128, equilibrium=eq, frozen_readout=read@a@b, minimum_preparation=optimum,
                safe_relative_energy=eq**2/(2*sensitivity),
                single_work=optimum+np.vdot(z, z).real/2,
                single_at_3pi_over_2=single[0], single_at_7pi_over_4=single[1],
                seven_work=optimum+np.vdot(train, train).real/2,
                seven_floor=eq-abs(seven).sum(), variation_floor=broad)
    # The same elapsed time starts at the last crossing for each displayed trace.
    times = np.linspace(0., 4*np.pi, 193)
    return data, dict(after_over_pi=np.round(times/np.pi, 8).tolist(),
                      single=np.round(signal(nu, d, eq, times+np.pi)*1.e6, 6).tolist(),
                      seven=np.round(signal(nu, seven, eq, times+7*np.pi)*1.e6, 6).tolist())


def audit(electron, max_order=9, *, prepared=None):
    flux, gamma = stationary(electron) if prepared is None else prepared
    pair, jac = band(flux)
    j = moments(flux, pair, max_order)
    require(np.max(abs(j-moments(flux, pair, max_order, 52))) < 1.e-10,
            "refine angular routing")
    trials = []
    for count in range(3, max_order+1, 2):
        b = j[2:count+2]
        data, trace = evaluate(modes(flux, gamma, count, 36), b, passage(flux, pair, count))
        alt, _ = evaluate(modes(flux, gamma, count, 48), b, passage(flux, pair, count, 56))
        require(max(abs(data[k]-alt[k]) for k in data) < 1.e-12, "response order check")
        trials.append(dict(degree=count, **{k: float(f"{v:.8g}") for k, v in data.items()}))
    return dict(interval=np.round(pair, 12).tolist(), fraction=round(float(np.diff(pair)[0]*
                (2-sum(pair))), 10), jacobian=np.round(jac, 8).tolist(),
                rigid_residual_below=1.e-11, angular=np.round(j[2:], 10).tolist(),
                trials=trials, exposure="outward crossing at y = abs(L1)",
                other_plane_reverses_sign=True, autonomous_preparation_derived=False,
                trace_micro_units=trace, energies_are_quadratic_coefficients=True,
                physical_prediction=False)
