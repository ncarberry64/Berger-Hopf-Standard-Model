"""Degree-three scalar Einstein and collisionless transport response on the unit radiation sphere."""
from math import sqrt

import numpy as np

from .gap_metric import require


def modes():
    """Slow and fast free oscillations per unit h. Slopes give the sky-octupole release."""
    squares = [(22+sign*sqrt(349))/5 for sign in (-1., 1.)]
    slow, fast = spatial = [-5/(13-d) for d in squares]
    rows = []
    for d, u, slope in zip(squares, spatial, (-fast/(slow-fast), slow/(slow-fast))):
        rows.append(dict(frequency=sqrt(d), spatial_change=u, clock_change=1+u,
                         release_slope=slope, density=24*u, flux_per_h_rate=2*u,
                         directional_stress=-1-2*u, tidal_trace=24*u))
    return rows


def release(t):
    """No initial metric or stress change. The lapse derivative sets the unit amplitude."""
    rates = np.zeros((2, 3), dtype=np.result_type(float, t))
    for row in modes():
        w, s = row["frequency"], row["release_slope"]
        wave = s*np.array([np.sin(w*t)/w, np.cos(w*t), -w*np.sin(w*t)])
        rates[0] += wave
        rates[1] += wave*row["spatial_change"]
    h, u = rates
    # Inversion of the density and anisotropic-stress equations, including one derivative.
    a1 = -30*(h+u)
    a3 = 30*(h+3*u)
    return h, u, np.array([a1[0], a3[0], a1[1], a3[1]/9])


def generator():
    """Travel on the two ray frequencies with the relative lapse supplied by the stress."""
    return np.array([[0., 0., 1., 0.], [0., 0., 0., 9.],
                     [-.7, .1, 0., 0.], [.3, -.9, 0., 0.]])


def metric_form():
    """Positive conserved quadratic norm in a1,a3,b1,b3. It is not a physical energy."""
    return np.array([[18.9, -2.7, 0., 0.], [-2.7, 8.1, 0., 0.],
                     [0., 0., 27., 0.], [0., 0., 0., 81.]])


def frame(y, phi, psi):
    """Position and an orthonormal tangent frame, rows in R^4."""
    c, b = np.sqrt(y), np.sqrt(1-y)
    p, q = np.cos(phi), np.sin(phi)
    r, s = np.cos(psi), np.sin(psi)
    x = np.array([c*p, c*q, b*r, b*s])
    basis = np.array([[-b*p, -b*q, c*r, c*s], [-q, p, 0., 0.], [0., 0., -s, r]])
    return x, basis


def tensors():
    """Symmetric trace-free cubics for the prior H, H* and one mixed control."""
    def sym(axis, diagonal):
        raw = np.eye(4)[axis, :, None, None]*np.diag(diagonal)
        return (raw+raw.transpose(1, 2, 0)+raw.transpose(2, 0, 1))/3
    reference = sym(0, [1., 1., -2., -2.])
    twin = (sym(0, [1., -3., 0., 0.])+sym(2, [0., 0., 1., -3.]))/sqrt(2)
    mixed = sym(1, [2., -1., 2., -1.])+sym(3, [3., -1., 1., -1.])
    # For a trace-free cubic on S^3, mean H^2 = ||tensor||^2 / 32.
    mixed *= 2/np.linalg.norm(mixed)
    z1, z2 = np.array([[1., 1j, 0., 0.], [0., 0., 1., 1j]])
    def cubic(a):
        return np.einsum("i,j,k->ijk", a, a, a).real
    # (z1+z2)^3 also supplies the symmetric z1^2 z2 and z1 z2^2 monomials.
    hopf = (sqrt(2)*twin*(1-1/sqrt(3))+cubic(z1+z2)/sqrt(3))/2
    return dict(reference=reference, twin=twin, hopf=hopf, mixed=mixed)


def geometry(x, basis, tensor):
    """H, intrinsic gradient and trace-free Hessian from the embedded harmonic cubic."""
    b = tensor@x
    h = x@b@x
    # Intrinsic Hessian subtracts 3 H g. The trace-free part adds 5 H g.
    return h, 3*basis@b@x, 6*basis@b@basis.T+2*h*np.eye(3)


def harmonics(x, v, tensor):
    """H_1,H_3,DH_1,DH_3 at X, for each ambient unit tangent direction V."""
    b = tensor@x
    f, g = x@b@x, 3*v@b@x
    j, k = 3*np.sum((v@b)*v, axis=-1), np.einsum("...i,...j,...k,ijk->...", v, v, v, tensor)
    return np.stack((3*f+j, f-j, g+3*k, 3*(g-k)), axis=-1)/4


def sky():
    """Product rule for moments of the cubic brightness at one position."""
    p, w = np.polynomial.legendre.leggauss(8)
    theta = np.arange(16)*np.pi/8
    r = np.sqrt(1-p[:, None]**2)
    v = np.broadcast_arrays(p[:, None], r*np.cos(theta), r*np.sin(theta))
    return np.stack(v, -1).reshape(-1, 3), np.repeat(w/32, 16)


def check(x, basis, tensor, coeff, h, u):
    """Independently integrate the perturbed sky and compare every Einstein component."""
    v, w = sky()
    f = harmonics(x, v@basis, tensor)
    shape, grad, tf = geometry(x, basis, tensor)
    brightness = f@coeff-6*u[0]*shape
    weights = brightness*w
    density = weights.sum()
    flux = weights@v
    stress = v.T@(weights[:, None]*v)
    # R_00 responds both to spatial curvature of the lapse and acceleration of scale.
    tide = -15*(h[0]+u[0])-3*u[2]
    residual = np.array([abs(density-24*u[0]*shape),
                         np.max(abs(flux-2*u[1]*grad)),
                         np.max(abs(stress-8*u[0]*shape*np.eye(3)+(2*u[0]+h[0])*tf)),
                         abs(density-tide*shape)])
    return residual


def verify():
    """Compare transport and gravitational constraints in both waves and their release."""
    g = generator()
    q = metric_form()
    require(np.max(abs(g.T@q+q@g)) < 1.e-13, "conserved positive norm")
    require(np.linalg.eigvalsh(q-np.diag([7., 7., 7., 63.])).min() > 0,
            "strict lower bound on the conserved form")
    positions = [frame(*args) for args in ((.01, .18, .23), (.4, 1.2, .74),
                                           (.5, .7, 5.), (2/3, .6, .03), (.97, 4.1, .8))]
    shapes = tensors()
    for a in shapes.values():
        require(abs(np.sum(a*a)-4) < 1.e-13 and np.linalg.norm(a.trace()) < 1.e-13,
                "harmonic cubic of norm squared 1/8")
    points = [(x, b, a) for a in shapes.values() for x, b in positions]
    errors, transport, samples = [], [], []
    for t in [0., .2, .5, 1., 2., 3., np.pi, 2*np.pi]:
        h, u, coeff = release(t)
        errors.extend(check(*point, coeff, h, u) for point in points)
        derivative = release(t+1.e-20j)[2].imag/1.e-20
        transport.append(np.max(abs(derivative-g@coeff)))
        require(abs(coeff@q@coeff-25200.) < 1.e-8, "release norm")
        samples.append(dict(t=t, relative_lapse=h[0], spatial=u[0], clock=u[0]+h[0],
                            density=24*u[0], energy_flux=2*u[1], directional_stress=-2*u[0]-h[0],
                            weyl=h[0]/2, sky=coeff.tolist()))
    for row in modes():
        w = row["frequency"]
        h = np.array([1., w, -w*w])
        u = h*row["spatial_change"]
        c = -6*np.array([1., 9., w, w])/(np.array([1., 9., 1., 9.])-w*w)
        errors.extend(check(*point, c, h, u) for point in points)
    maxerr = np.max(errors, axis=0)
    require(max(max(maxerr), max(transport)) < 1.e-10, "Einstein equations and transport")
    return samples, dict(zip(("density", "flux", "stress", "tidal_trace", "transport"),
                             [*maxerr.tolist(), float(max(transport))]))


def audit(electron, prior, restart):
    """This comparison uses no electron parameters or calibrated response amplitudes."""
    old = prior["results"]["spectra"]
    require(prior["turns"] == restart["turns"] == 1431 and old["gravity"]["eigenvalue"] == 15
            and old["spectrum"][0]["ell"] == 3, "same degree-three pressure question")
    samples, errors = verify()
    return dict(status="exact linear source for the degree-three wave on uniform radiation",
                assumptions=["unit static three-sphere, fixed cosmological term and uniform null sky",
                             "small scalar perturbations with no collisions or charged backreaction",
                             "degree-three H with mean square 1/8, optical sky per unit solid-angle probability",
                             "hidden third directional harmonic at release, h'(0)=1 sets amplitude units"],
                modes=modes(), sky_columns=["H1", "H3", "D_H1", "D_H3"],
                release_initial=[0., 0., -30., 10/3], samples=samples,
                checks=errors, squared_frequency_polynomial=[5, -44, 27],
                brightness_bound_per_peak_harmonic=sqrt(7200), release_norm_squared=25200,
                angular_controls=list(tensors()), mean_square_harmonic=1/8,
                comparison_only=True, physical_prediction=False, electron_formation_derived=False,
                initial_angular_distribution_selected=False, empirical_reference=None, relative_error=None)
