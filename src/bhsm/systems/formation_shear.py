"""First transverse shear driven by an admissible phase disturbance, leading radiation limit."""
from types import SimpleNamespace

import numpy as np
from scipy.linalg import eigh, expm
from scipy.special import eval_jacobi, roots_legendre

from . import selection_modes as sm
from .gap_metric import require

NORM = 5/8


def launch(y, w):
    """Zero charge variation and longitudinal total momentum, with no dipole forcing."""
    g = np.sqrt(y)*eval_jacobi(2, 4, 5, 2*y-1)
    f, b = 6*y**5, 6*(1-y)**5
    h, k = -30*(1-y)**4*g, 30*y**4*g
    size = np.sqrt(2*w@(f*h*h+b*k*k))
    return h/size, k/size


def spectrum(order=13, nodes=64, transitions=False):
    """Project the evolving massless columns onto one mixed angular stress component."""
    s, w = roots_legendre(nodes)
    y, w = (1+s)/2, w/2
    a = SimpleNamespace(y=y, w=w, mu=0.)
    x, b = np.sqrt(y), np.sqrt(1-y)
    h, k = launch(y, w)
    forcing = {}
    coeff_norm = 0.
    rows = []
    for sign, r, t, phase in [(1, 5, 0, h), (-1, 0, 5, k)]:
        bg = np.sqrt(6)*x**r*b**t
        deriv = (r*b/x-t*x/b)*bg
        for side in (1, -1):
            sector = sm.Sector(a, r+side, t, order, 0*y, 0*y, 1+0*y)
            ev, vec = eigh(sector.operator[:sector.m, :sector.m])
            up = sector.u@vec[:order]
            down = sector.d@vec[order:]
            initial = side*(up.T@(w*phase*bg))
            coeff_norm += initial@initial
            # The sign of chirality cancels the sign of the occupation.
            phi = x[:, None]*up-b[:, None]*down
            psi = b[:, None]*up+x[:, None]*down
            radial = side*(deriv[:, None]*psi-(bg*t/b)[:, None]*down)
            angular = (bg*t/b)[:, None]*phi+(bg*r/x)[:, None]*psi
            vertex = ((w*b/2)@(-b[:, None]*radial+(1-5*y[:, None])*angular))/NORM
            # Linear signed density at the charge zero, for the same infinitesimal motion.
            face = sm.radial(np.array([.5]), r+side, t, order)[0][0]
            density = sign*np.sqrt(6/32)*(face@vec[:order])
            for rate, iv, vv, rho in zip(sign*side*(ev-6.5), initial, vertex, density, strict=True):
                val = iv*vv
                freq = int(round(rate))
                require(abs(rate-freq) < 1.e-8, "integer frequency on free charged column")
                rows.append((freq, sign*side, iv, vv, rho))
                forcing[freq] = forcing.get(freq, 0.)+val
    require(abs(coeff_norm-1) < 1.e-10, "resolved initial phase profiles")
    # At release the pressure increment is current times the phase gradient.
    # A second integration by parts leaves a derivative of the two stationary currents.
    direct = -(w@(x*(1-y)**2*(30*y**4*h-30*(1-y)**4*k)))/NORM
    require(abs(sum(forcing.values())-direct) < 1.e-10, "initial angular stress by two methods")
    if transitions:
        return np.array(rows).T
    return {i: v for i, v in sorted(forcing.items()) if abs(v) > 1.e-11}, direct


def response(sources, times, transitions=None):
    """Return the causal shear and the two quadratures of the induced sky, per gamma."""
    c = 4./5.
    op = np.zeros((4+len(sources),)*2, complex)
    op[:4, :4] = [[0, 1, 0, 0], [-15, 0, -c, 0], [0, 1, 0, -1], [0, 0, 1, 0]]
    op[1, 4:] = 2
    op[4:, 4:] = -1j*np.diag(list(sources))
    start = np.r_[np.zeros(4), list(sources.values())]
    d, v = np.linalg.eig(op)
    columns = v*np.linalg.solve(v, start)
    sol = columns@np.exp(d[:, None]*times)
    defect = max(np.max(abs(expm(t*op)@start-sol[:, j])) for j, t in enumerate(times) if j in (0, len(times)-1))
    q, speed, u, b = sol[:4]
    shape = (abs(speed)**2+15*abs(q)**2)/2
    rays = c*(abs(u)**2+abs(b)**2)/2
    angular = (q.conj()*(speed+c*b)+c*b.conj()*u).imag
    derivative = op@sol
    force = sol[4:].sum(axis=0)
    power = (speed.conj()*(derivative[1]+15*q)+c*(u.conj()*derivative[2]+b.conj()*u)).real
    torque = (q.conj()*(derivative[1]+c*u)+c*speed.conj()*b+c*b.conj()*derivative[2]).imag
    error = max(defect, max(abs(power-2*(speed.conj()*force).real)),
                max(abs(torque-2*(q.conj()*force).imag)))
    out = dict(shear=abs(q), wave_energy=shape, flow_energy=rays, angular=angular,
               pressure=abs(.4*u))
    if transitions is not None:
        # First variation of the charged state from the same stress vertex, per gamma.
        rate, sign, initial, vertex, rho = transitions
        common = np.exp(-1j*rate[:, None]*times)
        phase = rate[:, None]+d.imag
        arg = phase[:, :, None]*times/2
        integral = (np.exp(1j*arg)*np.sinc(arg/np.pi)*times)
        driven = np.einsum("j,ijk->ik", columns[0], integral)
        change = 1j*NORM/2*(sign*vertex)[:, None]*common*driven
        overlap = 2*((initial[:, None]*common).conj()*change).real
        recoil = sign@overlap
        work = (rate*sign)@overlap-NORM*(q.conj()*force).real
        error = max(error, max(abs(recoil-NORM/2*angular)),
                    max(abs(work+NORM/2*(shape+rays))),
                    max(abs(vertex@(initial[:, None]*common)-force)))
        zero = rho@change/3.75
        out.update(zero_real=zero.real, zero_imag=zero.imag, charged_with_interaction=work,
                   charged_angular=recoil)
    return out, error


def onset(a, state, gamma, phases):
    """Compute the curvature acceleration directly in the finite charged state."""
    y = a.y
    _, j1, j2, *_ = a.sources(state[-1])
    s = 1+gamma*state[1][0]
    def derivative(values):
        return np.polynomial.Legendre.fit(y, values, 36, domain=[0., 1.]).deriv()(y)

    slope = derivative(j2/s**2)*phases[0]+derivative(j1[::-1]/s**2)*phases[1]
    return dict(projected_source=-(a.w@(np.sqrt(y)*(1-y)**2*slope))/NORM,
                connection_curl_acceleration_norm=gamma*np.sqrt(a.w@(slope**2)))


def audit():
    """Keep the radiation reaction and the leading force of the free charged columns."""
    coarse, _ = spectrum(10, 48)
    terms, initial = spectrum()
    require(set(terms) == set(coarse) == {-15, 15}, "resolved shear sources")
    change = max(abs(coarse[k]-terms[k]) for k in terms)
    require(change < 1.e-10, "free source refinement")
    phase = np.linspace(0., 1., 257)
    out, err = response(terms, 2*np.pi*phase, spectrum(transitions=True))
    sample, _ = response(coarse, 2*np.pi*phase[::4], spectrum(10, 48, True))
    delta = max(np.max(abs(sample[k]-v[::4])) for k, v in out.items())
    require(delta < 1.e-10, "first tensor and charged recoil refinement")
    require(err < 1.e-10 and out["flow_energy"][-1] > 0, "first shear exchange")
    return dict(source={str(k): v for k, v in terms.items()}, initial=initial,
                source_refinement=change, recoil_refinement=delta, balance_error=err, turns=phase,
                frequencies=np.sort(np.sqrt(np.roots([1., -16.8, 15.]))),
                series=out, normalization="Q=metric shear/gamma for unit charged phase perturbation",
                assumptions=["first transverse tensor, isotropic radiation in the leading limit",
                             "free massless charged pair supplies the leading time-varying source",
                             "feedback of induced rays on this tensor included",
                             "includes first shear recoil only, omits all remaining shape and shift sectors"])
