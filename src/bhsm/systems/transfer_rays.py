"""Memory in the complementary angular shift, passing rays and two odd strains."""
import numpy as np

from .circulation_moving import Linked
from .circulation_streams import response
from .directional_vertices import shape
from .gap_metric import require
from .selection_rays import intensity


def stationary(electron):
    """Reconstruct just the unsaved angular intensity, as in radial_induction.Induction."""
    source = Linked(electron, 5, order=12, grid=144)
    gamma = source.lam/3
    return response(source, gamma)[3], gamma


def symbols(p, m):
    """Frequency-two coefficients of the complementary shift and both j=1 strains."""
    s = np.sqrt((1-p*p)*(1-m*m))
    return s[..., None]*np.stack([3*np.sqrt(2)*m/4,
                                  -(2-5*(p*p+m*m))/(2*np.sqrt(20/3)),
                                  -(p*p-m*m)/(2*np.sqrt(4/15))], axis=-1)


def population(flux, gamma, p, m):
    u, v = (p+m)/2, (p-m)/2
    f, du, dv = intensity(flux, 1.5/gamma, u, v)
    return f, 4*f+u*du+v*dv


def bias(u, v):
    """Independent unit change in the conserved angular label distribution."""
    return np.sqrt(2)*(u*(15*u*u-6)+v*(15*v*v-6))


def block(flux, gamma, order):
    x, w = np.polynomial.legendre.leggauss(order)
    for cross, norm2 in [(False, 20/3), (True, 4/15)]:
        g = shape(1, cross, (1+x)/2)[0]
        require(abs(w@((g*g).sum(axis=0)+g[3]**2)/2-norm2) < 1.e-11, "strain norm")
    p, m = np.meshgrid(x, x)
    wt = np.outer(w, w)/4
    f, z = population(flux, gamma, p, m)
    v = symbols(p, m).reshape(-1, 3)
    gram = 8*(v.T*(z*wt).ravel())@v
    # Independently integrate the angular derivatives by parts for the shift.
    integrand = m*m*(p*p*(1-m*m)+m*m*(1-p*p))
    require(abs(gram[0, 0]-18*np.sum(wt*f*integrand)) < 1.e-8, "shift weight")
    even = (z+z[::-1])/2
    control = 8*(v.T*(even*wt).ravel())@v
    require(np.max(abs(control[0, 1:])) < 1.e-10, "no conversion on symmetric flow")
    return gram


def system(gram, gamma):
    """Coordinates are the three ray oscillators and normalized diagonal and shear strain."""
    require(np.linalg.eigvalsh(gram)[0] > 0, "positive joint ray work")
    c = np.linalg.cholesky(gram)
    r, t = c[0], c[1:]
    a = gamma/6
    h = np.block([[4*np.eye(3)+a*np.outer(r, r), np.sqrt(gamma)*t.T],
                  [np.sqrt(gamma)*t, 24.8*np.eye(2)]])
    read = np.r_[a*r, 0., 0.]
    return c, h, read


def amplitudes(h, read):
    """Release a purely geometric displacement with quadratic energy one half."""
    eig, q = np.linalg.eigh(h)
    require(eig[0] > 0 and min(np.diff(eig)) > 1.e-4, "positive distinct frequencies")
    return np.sqrt(eig), (read@q)*q[3]/np.sqrt(24.8)


def window_lower(frequencies, amplitudes, duration):
    """RMS lower bound uniform in all five initial phases and sampling origins."""
    l = .5*(1-abs(np.sinc(duration*frequencies/np.pi)))
    i, j = np.argsort(abs(amplitudes))[-2:]
    a, b = amplitudes[i], amplitudes[j]
    cross = .5*sum(abs(np.sinc(duration*(frequencies[i]+s*frequencies[j])/(2*np.pi)))
                   for s in (1, -1))
    pair = np.sqrt(max(0., l[i]*a*a+l[j]*b*b-2*abs(a*b)*cross))
    tail = sum(abs(v)*np.sqrt(1-l[k]) for k, v in enumerate(amplitudes) if k not in (i, j))
    return max(0., pair-tail)


def margin(flux, gamma, c, cap, n=448):
    """Uniform angular positivity for the linearized intensity including a unit label bias."""
    # Quadratic intensity and squared response are cosine polynomials in both variables.
    degree = max(2*flux.even.degree(), 2*flux.odd.degree()+1, 2*flux.cross.degree()+2)
    bound = 2*degree+6
    x = np.cos(np.pi*np.arange(n+1)/n)
    lower, upper = np.inf, 0.
    inverse = np.linalg.inv(c)
    require(1.5/gamma-flux.bath > 9*np.sqrt(2), "positive biased reference")
    for start in range(0, n+1, 16):
        p, m = np.meshgrid(x, x[start:start+16])
        f, z = population(flux, gamma, p, m)
        dual = symbols(p, m)@inverse.T
        criterion = (f-9*np.sqrt(2))**2-32*cap*z*z*(dual**2).sum(axis=2)
        lower = min(lower, np.min(criterion))
        upper = max(upper, np.max(abs(criterion)))
    loss = (bound*np.pi/(2*n))**2
    require(loss < 1, "angular resolution")
    return lower-loss*upper/(1-loss)


def brief(x):
    return float(f"{x:.9g}")


def audit(electron, eta, *, prepared=None):
    flux, gamma = stationary(electron) if prepared is None else prepared
    gram = block(flux, gamma, 36)
    require(np.max(abs(gram-block(flux, gamma, 56))) < 1.e-8, "ray response refinement")
    c, h, read = system(gram, gamma)
    coupling = np.sqrt(gamma/24.8)*np.linalg.norm(c[1:], 2)/2
    require(coupling < 1 and .5/(1-coupling) < .58, "geometry and ray energy")
    lower = margin(flux, gamma, c, .58)
    require(lower > 1.e5, "intensity including independent label perturbation")
    nu, amp = amplitudes(h, read)
    curvature = -gamma/6*np.sqrt(gamma/24.8)*gram[0, 1]
    require(abs(np.sum(amp)) < 1.e-14 and abs(nu**2@amp+curvature) < 1.e-13,
            "zero initial shift, geometric launch")
    rms = window_lower(nu, amp, np.pi)
    require(rms > 2.5e-6, "renewal on every unperturbed return window")
    release = dict(initial_energy=.5, initial_shift=0, initial_rate=0,
                   curvature=brief(curvature), frequencies=list(map(brief, nu)),
                   cosines=list(map(brief, amp)), mean_shift=0,
                   rms_shift=brief(np.linalg.norm(amp)/np.sqrt(2)),
                   mean_pressure=brief(eta*(amp@amp)/3),
                   window_length="pi", window_rms_above=2.5e-6,
                   window_pressure_above=brief(eta*2/3*(2.5e-6)**2),
                   mean_pressure_selected=False)
    a = gamma/6
    chi = read@np.linalg.solve(h, read)
    threshold = (a-chi)**2/(2*chi)
    require(0 < 2*chi < a and threshold+(a-chi)/2 < .5, "bias protection domain")
    # Unit label bias, zero initial ray response and no strain. The opposite bias reverses it.
    stored = dict(compliance=brief(chi), initial_shift=brief(a),
                  equilibrium_shift=brief(a-chi),
                  relative_energy_from_rest=brief(chi/2),
                  sign_threshold=brief(threshold), minimum_shift_from_rest=brief(a-2*chi),
                  minimum_pressure_from_rest=brief(eta*2/3*(a-2*chi)**2),
                  opposite_label_allowed=True, bias_generated=False)
    return dict(gram=[list(map(brief, row)) for row in gram], gamma=brief(gamma),
                strain_ray_bound=brief(coupling), ray_energy_below=.58,
                intensity_squared_margin_above=100000, release=release, prepared_bias=stored,
                domain="odd first angular shift, two j=1 strains, three passing modes",
                physical_prediction=False, attraction_derived=False,
                full_parent_solved=False)
