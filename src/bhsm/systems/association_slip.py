"""Relative return of marked optical paths at the moving zero of signed density."""
import numpy as np
from numpy.polynomial import chebyshev as cheb
from scipy.special import roots_legendre

from . import deformation_fields as df, deformation_marker as marker
from . import timing_kinetic as kin, timing_series
from .gap_metric import require


def geometry(run):
    """Regular polynomial Hamiltonian coefficients from the actual linear response."""
    field = run.fields[df.A]
    y = run.bg.y
    x, w = np.sqrt(y), np.sqrt(1-y)
    br, bp, bs = field.b.T
    br = br/w
    a, b, c = field.q.diagonal(axis1=1, axis2=2).T/x
    d = field.q[:, 0, 1]/(x*w)
    e = field.q[:, 0, 2]/(1-y)
    f = field.q[:, 1, 2]/w
    values = np.column_stack([field.h/x-.5*a, -(bp-1j*br)/y, -bs/(w*x),
                              -.5*(b-a-2j*d)/y, -.5*(c-a)/(1-y), -(f-1j*e)/y,
                              -br, -d, -e])
    degree = run.response.d.m+2
    take = (y > .001) & (y < .999)
    poly = cheb.chebfit(2*y[take]-1, values[take], degree)
    require(np.max(abs(cheb.chebvander(2*y[take]-1, degree)@poly-values[take])) <
            2.e-9*max(1., np.max(abs(values))), "reconstruct regular optical coefficients")
    return poly


def vertex(poly, z, dz, x, y):
    """z is the complex first coordinate, x and y are the two angular ratios."""
    h, b, c, d, e, f, g, k, l = cheb.chebval(2*abs(z)**2-1, poly)
    return z*(h+x*(b+d*x+f*y)+y*(c+e*y))+dz*(g+x*k+y*l)


def orbit(u, theta, times):
    """Start at the symmetric cut and vary radial direction u at fixed sky azimuth."""
    s = np.sqrt(1-u*u)
    x, y = s*np.cos(theta)/np.sqrt(2), s*np.sin(theta)/np.sqrt(2)
    c, t = np.cos(times), np.sin(times)
    slope = u/np.sqrt(2)+1j*np.sqrt(2)*x
    z, dz = c/np.sqrt(2)+t*slope, -t/np.sqrt(2)+c*slope
    return z, dz, x, y


def weights(z, steps):
    """Integrate the odd Fourier polynomial against exp(-izt) over [0, pi]."""
    require(steps % 2 == 0, "paired odd orbit harmonics")
    times = (np.arange(steps)+.5)*np.pi/steps
    k = np.arange(1-steps, steps, 2)
    s = 1j*(k-z)
    return times, (np.expm1(np.pi*s)/s)@np.exp(-1j*np.outer(k, times))/steps


def integrate(poly, z, u, theta, steps):
    times, w = weights(z, steps)
    out = 0j
    for t, weight in zip(times, w):
        out = out+weight*vertex(poly, *orbit(u, theta, t))
    return out


def _gradient(u, w, generator):
    """Differentiate P*G at fixed tangential covector, from a complete sky grid."""
    diff = kin.legendre_derivatives(u, w)
    opposite = np.roll(generator, generator.shape[1]//2, axis=1)
    deriv = (diff[0, 0]@(.5*(generator+opposite))+
             diff[1, 1]@(.5*(generator-opposite)))
    return u[:, None]*generator+(1-u[:, None]**2)*deriv


def _weighted(shift, marker_shift, weight):
    def mean(x):
        return np.sum(weight*x)/np.sum(weight)
    relative = shift+marker_shift
    residual = mean(abs(shift-mean(shift))**2)
    square = mean(abs(relative)**2)
    require(abs(square-residual-abs(mean(relative))**2) < 1.e-11*(1+square), "centering")
    return dict(mean_modulus=mean(abs(relative)), mean_square=square, variance=residual,
                common=timing_series.pair(mean(relative)), dispersion_fraction=residual/square,
                flow_alone=mean(abs(shift)**2))


def displacement(run):
    layers, rho = marker._data(run, {}, None)
    row = marker._evaluate(run, layers, rho, 84)
    return row["y_zero"][0], row["gradient"].real


def energy_displacement(run, eta, slope):
    from . import moving_flux as mf
    bg = run.bg
    w = marker._weights(bg, 84)[0][df.O][0]
    _, j = mf._pair(bg, bg)
    flux = mf._coord(bg.y, j)
    j0 = np.sqrt(.5)*(w@(flux[:, 0, 1:]-flux[:, 1, 1:]))
    return eta+mf._energy_tilt(run, w@bg.S, j0)/slope


def mixture(columns):
    """Center over directions after allowing an arbitrary common displacement."""
    b, w = columns[0]
    require(all(np.allclose(w, wi, rtol=1.e-12, atol=0.) for _, wi in columns), "same inventory")
    x = np.stack([bi.ravel() for bi, _ in columns], axis=1)
    weight = w.ravel()/w.sum()
    rms = np.sqrt(weight@abs(x)**2)
    x /= rms
    gram = x.conj().T@(weight[:, None]*x)
    x -= weight@x
    scatter = x.conj().T@(weight[:, None]*x)
    from scipy.linalg import eigvalsh
    return dict(rms=rms, gram=timing_series.pair(gram), scatter=timing_series.pair(scatter),
                centered_bounds=eigvalsh(scatter), fraction_bounds=eigvalsh(scatter, gram))


def measure(run, total, order, columns=None):
    """All first-order results multiply the initial dominant charged magnitude."""
    poly = geometry(run)
    u, w = roots_legendre(order)
    theta = np.arange(2*order)*np.pi/order
    r, t = u[:, None], theta[None, :]
    shift = _gradient(u, w, integrate(poly, run.z, r, t, order+1))
    _, _, x, y = orbit(r, t, 0.)
    flux, bath = run.bg.state[3], 1.5/run.bg.gamma
    weight = (bath-flux.signed(x, y))**.75*w[:, None]/(4*order)
    eta, slope = displacement(run)
    step = -np.exp(-1j*np.pi*run.z)
    bend = (1-step)*eta
    half = _weighted(shift, bend, weight)
    full = _weighted((1+step)*shift, (1+step)*bend, weight)
    eta_energy = energy_displacement(run, eta, slope)
    energy = _weighted((1+step)*shift, (1-step**2)*eta_energy, weight)
    if columns is not None:
        columns.append(((1+step)*(shift+bend), weight))
    pressure = _weighted((1+step)*shift, (1+step)*bend,
                         r**2*(bath-flux.signed(x, y))*w[:, None])
    half_mass = total/2
    cut_density = np.sum(weight)
    for item in (half, full):
        item.update(exit_slope=2/np.pi*cut_density*item["mean_modulus"]/half_mass,
                    label_charge_deficit=slope*item["mean_square"],
                    irreducible_deficit=slope*item["variance"])
    # At grazing, parameterize p,q = +/- (cos(v),sin(v)) in the orbit square.
    require(order % 2 == 1 and abs(u[order//2]) < 1.e-13, "resolve grazing direction")
    v = (u+1)*np.pi/4
    p, q = np.cos(v), np.sin(v)
    angles = np.pi/4-v
    interp = np.exp(1j*np.outer(np.r_[angles, angles+np.pi], np.fft.fftfreq(len(theta), 1/len(theta))))
    delta = (interp@(np.fft.fft(shift[order//2])/len(theta))+bend).reshape(2,-1)
    density = np.array([(bath-flux.signed(sign*(p+q)/2, sign*(p-q)/2))**.75 for sign in (1,-1)])
    grazing = np.sum(w*p*q*density*abs(delta))*np.pi/4
    residence = np.expm1(run.z.imag*np.pi)/(run.z.imag*np.pi**2)*grazing/half_mass
    return dict(order=order, cut_density=cut_density, marker=timing_series.pair(eta),
                energy_marker=timing_series.pair(eta_energy), energy_frame=energy,
                marker_slope=slope, half=half, full=full, pressure=pressure,
                continuous_loss_slope=residence, half_multiplier=timing_series.pair(step),
                returned_slip_ratio=abs(1+step))
