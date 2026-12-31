"""Incoming optical ray through two moving crossings in a specified first-order field."""
import numpy as np
from numpy.polynomial import chebyshev as cheb
from scipy.integrate import solve_ivp

from . import association_slip as slip
from .gap_metric import require
from .selection_rays import intensity

U, THETA = .6, .4
AMPLITUDES = (.005, .001, .0002)


def start(shift):
    """Event at t=phi=0, reference radial direction U and tangent angle THETA."""
    y = .5+shift
    h = np.sqrt(1-U**2)
    v, w = h*np.cos(THETA), h*np.sin(THETA)
    x, s = np.sqrt(y)*v, np.sqrt(1-y)*w
    z, dz = np.sqrt(y), np.sqrt(1-y)*U+1j*v
    left, right = np.angle(z-1j*dz), np.angle(z+1j*dz)
    # The cyclic beta coordinate never enters the Hamiltonian or the marker.
    return np.array([.5*(left-right),.5*(left+right),0.,x,s,0.])


def coordinates(state):
    tau, alpha, _, x, s, _ = state
    p, q = x+s, x-s
    left = .5*np.sqrt((1+p)*(1+q))*np.exp(1j*(alpha+tau))
    right = .5*np.sqrt((1-p)*(1-q))*np.exp(1j*(alpha-tau))
    return left+right, 1j*(left-right), left, right


def jet(table, state):
    """V and its tau, alpha, X, Y partials at fixed other reduced coordinates."""
    z, dz, left, right = coordinates(state)
    x, s = state[3:5]
    p, q = x+s, x-s
    lp, lq = .5*left/(1+p), .5*left/(1+q)
    rp, rq = -.5*right/(1-p), -.5*right/(1-q)
    grad_z = np.array([dz,1j*z,lp+lq+rp+rq,lp-lq+rp-rq])
    grad_dz = np.array([-z,1j*dz,1j*(lp+lq-rp-rq),1j*(lp-lq-rp+rq)])
    terms = cheb.chebval(2*abs(z)**2-1,table)
    h,b,c,d,e,f,g,k,l = terms[:9]
    factors = np.array([1.,x,s,x*x,s*s,x*s,0.,0.,0.])
    part = factors@terms[:9]
    other = g+x*k+s*l
    radial = z*(factors@terms[9:])+dz*(terms[15]+x*terms[16]+s*terms[17])
    dv = part*grad_z+other*grad_dz+4*radial*(z.conjugate()*grad_z).real
    dv[2] += z*(b+2*d*x+f*s)+dz*k
    dv[3] += z*(c+2*e*s+f*x)+dz*l
    return z*part+dz*other, dv


def table(poly):
    return np.column_stack((poly,np.vstack((cheb.chebder(poly),np.zeros((1,9))))))


def leg(coeff, omega, eta, amplitude, background, tolerance=1.e-11):
    """Integrate backwards from entry past the last exit and prior entry."""
    initial = start(2*amplitude*eta.real)

    def phase(time):
        return 2*amplitude*np.exp(-1j*omega*time)

    def rhs(time,state):
        v, dv = jet(coeff,state)
        scale = phase(time)
        x, s = state[3:5]
        w = 1+(scale*v).real
        require(w>0,"positive Hamiltonian at the sampled state")
        tau, alpha, dx, ds = (scale*dv).real
        return (w-x*dx-s*ds,dx,ds,x*tau-alpha,s*tau,-tau)

    def marker(time,state):
        z = coordinates(state)[0]
        return abs(z)**2-.5-(phase(time)*eta*z/abs(z)).real

    sol = solve_ivp(rhs,(0.,-np.pi-.25),initial,method="DOP853",rtol=tolerance,
                    atol=tolerance*.001,max_step=.085,events=marker)
    times = sol.t_events[0]
    keep = times < -1.e-7
    require(sol.success and sum(keep)==2,"two transverse previous crossings")
    f0 = background(*initial[3:5])
    rows = {}
    for key,t,state in zip(("exit","entry"),times[keep],sol.y_events[0][keep],strict=True):
        step = 1.e-6
        velocity = np.array(rhs(t,state))
        speed = (marker(t+step,state+step*velocity)-marker(t-step,state-step*velocity))/(2*step)
        require((speed if key=="entry" else -speed)>.1,"transverse orientation")
        scale = np.exp(-state[-1])
        shape = background(*state[3:5])/f0
        require(0<scale and 0<shape,"positive transported brightness")
        rows[key] = dict(duration=-t, speed=speed, zero_error=abs(marker(t,state)),
                         log_momentum=-state[-1], brightness_multiplier=scale**4,
                         angular_ratio=shape, relative_multiplier=scale**4*shape)
    error = max(abs(sol.y[4]*np.exp(sol.y[5])-initial[4]))
    return dict(amplitude=amplitude, psi_error=error, **rows)


def fourier(poly, omega, flux, bath):
    """Independent linear response on unperturbed ray, from each previous event."""
    steps = 256
    t = np.arange(steps)*2*np.pi/steps
    z,dz,x,s = slip.orbit(U,THETA,t)
    v = np.fft.fft(slip.vertex(poly,z,dz,x,s))/steps
    k = np.rint(np.fft.fftfreq(steps)*steps)
    value,dx,ds = intensity(flux,bath,x,s)
    out = {}
    for key,duration in (("exit",np.arctan2(U,x*x-s*s)),("entry",np.pi)):
        kernel = -np.expm1(1j*(omega-k)*duration)/(omega-k)
        shift = 2*np.sum(v*k*kernel).real
        drive = k*(4*value+x*dx+s*ds)-dx
        contrast = 2*np.sum(v*drive*kernel).real/value
        out[key] = dict(duration=duration, log_momentum=shift, relative_multiplier=contrast)
    return out


def measure(run):
    """Finite transport probe on the inherited mode, with its own moving charge zero."""
    poly = slip.geometry(run)
    eta, _ = slip.displacement(run)
    coeff = table(poly)
    flux,bath = run.bg.state[3],1.5/run.bg.gamma
    def background(x,s):
        return bath-flux.signed(x,s)
    linear = fourier(poly,run.z,flux,bath)
    probes = []
    for a in AMPLITUDES:
        plus,minus = [leg(coeff,run.z,eta,sign*a,background) for sign in (1,-1)]
        errors = {}
        for key in linear:
            errors[key] = {k:abs((plus[key][k]-minus[key][k])/(2*a)-linear[key][k])
                           for k in ("log_momentum","relative_multiplier")}
        probes.append(dict(plus=plus,minus=minus,derivative_errors=errors))
    return dict(radial=U,azimuth=THETA,linear=linear,probes=probes)
