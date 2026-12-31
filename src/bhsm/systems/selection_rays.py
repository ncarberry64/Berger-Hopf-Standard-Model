"""Collisionless optical response of the saved stationary distribution of parent rays."""
from math import comb

import numpy as np
from numpy.polynomial.legendre import leggauss

from .circulation_moving import Linked
from .circulation_streams import bound, response
from .gap_metric import require


FREQUENCIES = np.array([0, 2, -2])
MOMENTS = ["energy", "radial_flux", "first_flux", "second_flux", "normal_pressure",
           "radial_first", "radial_second", "first_pressure", "shear", "second_pressure"]


def coefficients(a, target, bath):
    """Integrated retarded kernel i sum A_k exp(i k t), in the order 0, 2, -2."""
    y, z, w = a.y, 1-a.y, a.w
    energy = bath-target["energy"]
    p0, p1, p2 = [bath/3-target[k] for k in ("pressure", "p11", "p22")]
    p12 = -target["p12"]
    m1, m2 = -np.sqrt(y)*target["flow1"], -np.sqrt(z)*target["flow2"]
    angular = w@(m1-m2)
    tilt = 4*w@(z*m1-y*m2)
    direct = w@((1-2*y)**2*(energy+p0)+energy+z*p1+y*p2-2*np.sqrt(y*z)*p12)
    return np.array([tilt-2*angular, angular+direct/2, angular-direct/2])


def sky(order):
    """Full sky in the orthonormal radial and two phase directions."""
    t, w = leggauss(order)
    theta = np.arange(4*order)*np.pi/(2*order)
    width = np.sqrt(1-t[:, None]**2)
    v = np.broadcast_arrays(t[:, None], width*np.cos(theta), width*np.sin(theta))
    return [i.ravel() for i in v], np.repeat(w/(8*order), 4*order)


def intensity(flux, bath, a, b):
    """Intensity and derivatives in the two conserved ratios of angular momentum."""
    u, v = a*a, b*b
    e, o, h = flux.even, flux.odd, flux.cross
    p = bath-flux.signed(a, b)
    left = -(2*a*e.deriv()(u)+o(u)+2*u*o.deriv()(u)+b/2*(h(u)+h(v))+b*u*h.deriv()(u))
    right = -(2*b*e.deriv()(v)-o(v)-2*v*o.deriv()(v)+a/2*(h(u)+h(v))+a*v*h.deriv()(v))
    return p, left, right


def local(flux, bath, y, order=24):
    """Rows are local moments, columns multiply 1, cos 2t, sin 2t.

    The real and imaginary parts are the responses to the two quadratures of
    a unit impulse at relative phase zero. The population is never refitted.
    """
    (v, w, r), wt = sky(order)
    x, z = np.sqrt(y), np.sqrt(1-y)
    a, b = x*w, z*r
    p, left, right = intensity(flux, bath, a, b)
    transfer = 4*p+a*left+b*right
    twist = left-right
    vx, vz = z*v+1j*w, -x*v+1j*r
    q, qv = 2*x*z, 2*vx*vz.conj()
    dq = 2*(x*vz.conj()+z*vx)
    const = .5j*twist*(q+qv)
    cosine = -transfer*dq+.5j*twist*(q-qv)
    sine = -transfer*(q-qv)-.5j*twist*dq
    moments = np.array([np.ones_like(v), v, w, r, v*v, v*w, v*r, w*w, w*r, r*r])
    return (moments*wt)@np.array([const, cosine, sine]).T


def integrated(flux, bath, order=24):
    """Integrate the local response over all positions, averaging both phases analytically."""
    nodes, weights = leggauss(order)
    y = (nodes+1)/2
    rows = np.array([local(flux, bath, x, order)[0] for x in y])
    return (weights/2*np.sqrt(y*(1-y)))@rows.conj()


def transfer(amplitudes, transform):
    """Second-order work and angular transfer after the control is switched off."""
    signed = .5*amplitudes*abs(np.asarray(transform))**2
    return signed.sum(), FREQUENCIES@signed


def pulse(amplitudes, rate):
    """h(t) = sin(t)^2 exp(i rate t) on [0,pi], for even integer rates."""
    require(rate % 2 == 0, "even pulse frequency")
    diff = abs(FREQUENCIES-rate)
    data = np.pi*np.where(diff == 0, .5, np.where(diff == 2, -.25, 0.))
    angular, work = transfer(amplitudes, data)
    return dict(angular_frequency=rate, first_momentum=round(angular, 9),
                second_momentum=round(-angular, 9), optical_work=round(work, 9))


FOURFOLD = np.arange(-4, 5, 2)


def fourfold_channels(flux, bath, order=24):
    """Orbit-averaged coefficients for q=z1^4 using the two independent uniform path labels."""
    t, w = leggauss(order)
    p, m = np.meshgrid(t, t, indexing="ij")
    weights = np.outer(w, w)/4
    a, b = (p+m)/2, (p-m)/2
    u, v = (1+p)*(1+m)/4, (1-p)*(1-m)/4
    data, left, right = intensity(flux, bath, a, b)
    amps, direct = [], []
    for k in FOURFOLD:
        r = 2+int(k)//2
        square = comb(4, r)**2*u**r*v**(4-r)
        force = k*(4*data+a*left+b*right)-4*left
        direct.append(.5*np.sum(weights*square*force))
        # Integrate the label derivatives by parts. End terms vanish even at k=+/-4.
        def factor(x):
            return (4-k*x)*(r/(1+x)-(4-r)/(1-x))
        amps.append(.5*np.sum(weights*data*square*(2*k+factor(p)+factor(m))))
    require(np.max(abs(np.subtract(amps, direct))) < 1.e-8, "whole-orbit projection")
    return np.array(amps)


def fourfold(flux, bath, omega):
    """A forced probe at the supplied complex frequency. Its metric amplitude is independent."""
    require(omega.imag > 0, "growing probe switched on in the remote past")
    amps = fourfold_channels(flux, bath)
    require(max(abs(amps-fourfold_channels(flux, bath, 32))) < 1.e-8,
            "orbit quadrature")
    pieces = amps/(omega.conjugate()-FOURFOLD)
    total = sum(pieces)
    power = FOURFOLD@pieces.imag
    angular = 4*total.imag
    work = omega.real*total.imag+omega.imag*total.real
    require(abs(work-power-2*omega.imag*total.real) < 1.e-7 and min(power, angular) > 0,
            "mechanical and interaction work at supplied pole")
    e, o, h = flux.even, flux.odd, flux.cross
    derivative = 2*bound(e.deriv())+bound(o)+2*bound(o.deriv())+bound(h)+bound(h.deriv())
    gap = min(abs(omega-FOURFOLD))
    limit = (bath-flux.bath)*gap/(16*(bath+flux.bath)+8*derivative)
    def display(value):
        return float(f"{value:.6g}")
    return dict(status="forced linear lapse response and leading quadratic exchange",
                assumptions=["quadrature z1^4, imposed growing lapse mode from the remote past",
                             "frequency supplied independently, no metric amplitude inferred",
                             "rates and cumulative transfer divided by squared current lapse amplitude"],
                frequency=[round(omega.real, 9), round(omega.imag, 9)],
                channels=FOURFOLD.tolist(), amplitudes=amps.round(9).tolist(),
                susceptibility=[display(total.real), display(total.imag)],
                angular_rate_by_channel=[display(4*v.imag) for v in pieces],
                kinetic_power_by_channel=[display(k*v.imag) for k, v in zip(FOURFOLD, pieces)],
                first_momentum_rate=display(angular), second_momentum_rate=0.,
                kinetic_power=display(power), hamiltonian_power=display(work),
                first_momentum_increase=display(angular/(2*omega.imag)),
                kinetic_gain=display(power/(2*omega.imag)),
                linear_intensity_positivity_sufficient_below=display(limit*.999),
                physical_prediction=False, empirical_reference=None, relative_error=None)


def audit(circulation, electron, prepared=None, omega=4.000362586+0.000173040j):
    """Only the unperturbed stationary coefficients are reconstructed from the record."""
    past = circulation["results"]["streams"]
    if prepared is None:
        a = Linked(electron, circulation["results"]["moving"]["first_above_95"])
        prepared = a, response(a, a.lam/3)
    a, (_, _, target, flux, _) = prepared
    bath = 4.5/a.lam
    require(abs(flux.bath-past["signed_distribution_ceiling"]) < 1.e-5 and
            abs(bath-a.w@target["energy"]-past["mean_parent_energy"]) < 1.e-7,
            "stationary ray population")
    amps = coefficients(a, target, bath)
    zero, up, down = amps
    angular, direct = (up+down)/2, up-down
    require(abs(angular+2*a.n) < 1.e-9 and up > 0 > down and zero > 0,
            "directional weights")
    expected = np.array([1j*zero, 2j*angular, -direct])
    check = integrated(flux, bath)
    equator = local(flux, bath, .5)
    require(max(abs(expected-check)) < 1.e-8 and
            np.max(abs(equator-local(flux, bath, .5, 32))) < 1.e-8 and
            np.max(abs(equator[0]-equator[[4, 7, 9]].sum(axis=0))) < 1.e-8,
            "sky, moment projection and radiation trace")
    # Unit step coefficients are first variations. Time increases from zero to pi.
    times = np.arange(33)*np.pi/32
    step = np.stack([times, .5*np.sin(2*times), .5*(1-np.cos(2*times))], axis=1)
    history = np.column_stack([times/np.pi, (step@expected).real, (step@expected).imag,
                               (step@equator[4]).real])
    return dict(status="linear transport and quadratic exchange on the stationary optical chart",
                assumptions=["saved null intensities, no refit, collisionless propagation",
                             "small prescribed relative lapse in the two 2 z1 conjugate(z2) quadratures",
                             "no variation of spatial metric, charged state or gravitational constraints",
                             "step responses per unit amplitude, pulse transfers per amplitude squared"],
                fourfold=fourfold(flux, bath, omega),
                frequencies=FREQUENCIES.tolist(), amplitudes=amps.round(10).tolist(),
                direct=round(direct, 10), angular_difference=round(angular, 10),
                pressure_columns=["constant", "cosine", "sine"],
                equator_normal_cosine_input=equator[4].real.round(10).tolist(),
                equator_normal_sine_input=equator[4].imag.round(10).tolist(),
                step_columns=["time_over_pi", "cosine_energy", "sine_energy", "local_normal_pressure"],
                step=history.round(9).tolist(), pulses=[pulse(amps, k) for k in (0, 2, -2, 6)],
                impulse_recurrence_over_pi=1, autonomous_alignment_derived=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
