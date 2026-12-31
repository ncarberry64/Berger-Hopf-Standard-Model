"""One relative clock harmonic, measured by current, magnetic flux and tidal curvature."""
import numpy as np
from scipy.special import eval_jacobi

from .gap_metric import require
from .parent_stationary_energy import model
from .sustain_history import ARMS


def gravity(k):
    """Static trace-free source comparison with cosmological term fixed. Unit relative lapse."""
    require(k > 3, "exclude homogeneous and dipole degeneracies")
    scale = -k/(3*(k-2))
    lapse = 1+scale
    density = 2*(k-3)*scale
    tide = -k*lapse
    tf = -(1+2*scale)
    return dict(eigenvalue=k, spatial_change=scale, clock_change=lapse,
                required_energy=density, tidal_trace=tide,
                traceless_stress_hessian_multiplier=tf, free_radiation_energy=-6*lapse,
                unmatched_energy=density+6*lapse,
                traceless_stress_norm=abs(tf)*np.sqrt(2*k*(k-3)/3))


def rates(l, state):
    """Odd angular quadrature of the response per unit fold. Reference electric displacement."""
    r = l.r
    a = r.a
    x = np.asarray(state)[:l.size]
    y, w = a.y, a.w
    rho, j, _ = l.sources(x)
    dv = a.dv[:, r.scalar]@(a.lam*rho/r.gauss)
    root = np.sqrt(y*(1-y))
    outward = 2*root*dv
    re, im, *_ = r.unpack(x)
    up, down = a.spin(re+1j*im)
    u, d = a.u@up, a.d@down

    def spin(z, t):
        return (z[:, 0].conj()*t[:, 0]-z[:, 1].conj()*t[:, 1]).real

    along = spin(u, u)-spin(d, d)
    mix = 2*spin(u, d)/root
    first = along-(1-y)*mix+(along+y*mix)[::-1]
    err = max(abs(a.p.T@(w*y*first)-j))
    require(err < 1.e-9, "local and projected circulating currents")
    return first, outward, err


def readings(l, state, radial=1):
    a = l.r.a
    j, e, error = rates(l, state)
    rows = {}
    # cos(phi) and cos(psi) probes have equal full-sphere square norms.
    for name, y, current in (("phi", a.y, j), ("psi", 1-a.y, j[::-1])):
        h = np.sqrt(y)*eval_jacobi(radial, 0, 1, 2*y-1)
        norm = np.sqrt(.5*(a.w@h**2))
        def rms(v):
            return np.sqrt(.5*(a.w@v**2))/norm
        sine_density = h*current
        sine_magnetic = -h*e/np.sqrt(y)
        rows[name] = dict(charge_rate_rms=rms(sine_density), magnetic_rate_rms=rms(sine_magnetic),
                          current_rms=rms(np.sqrt(y)*sine_density),
                          signed_charge_projection=.5*(a.w@(h*sine_density))/norm**2,
                          signed_magnetic_projection=.5*(a.w@(h*sine_magnetic))/norm**2)
    return dict(modes=rows, current_reconstruction_error=error)


def audit(electron, restart):
    require(restart["turns"] == 1431 and set(restart["comparisons"]) == set(ARMS), "last cut")
    rows = {"e": restart["trials"]["e"], **restart["comparisons"]}
    l = model(electron, rows["e"]["model"]["mu"]).layer
    spectrum = []
    for radial in range(1, 7):
        ell = 2*radial+1
        k = ell*(ell+2)
        source = gravity(k)
        item = readings(l, rows["e"]["state"], radial)
        spectrum.append(dict(ell=ell, source=source, free_fraction=6/k, **item["modes"]["phi"]))
    return dict(spectrum=spectrum, assumptions=["reference instantaneous angular probe with fixed initial optical data",
                             "current means spatial charge flux in common coordinate time",
                             "magnetic observable is the sine part of the x-angle flux derivative",
                             "static Einstein stress comparison about the uniform null background only"],
                gravity=gravity(15), cuts={k: readings(l, v["state"]) for k, v in rows.items()},
                pressure_to_clock_law_selected=False, field_hierarchy_derived=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
