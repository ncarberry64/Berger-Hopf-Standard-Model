"""A local exclusion test for small feedback in the archived finite pencil."""
import numpy as np
from scipy import linalg as la

from .gap_metric import require

RADIUS = 1.e-4


def margins(radius=RADIUS):
    """Upper and lower bounds on a disk about the stored growing frequency."""
    # Conservative norm bounds verified on the inverse of the bordered pencil below.
    g, t, u, w = 1.01, 6300., 1.01, 500.
    denominator = 1.-radius*t*g
    require(denominator > 0., "regular inverse of the bordered pencil")
    linear = .62*radius
    error = 2.e-6+radius**2*u*g*w/denominator
    require(linear > error, "one zero of the inverse corner")
    vector = u+radius*w/denominator
    resolvent = t/denominator+vector**2/(linear-error)
    return dict(radius=radius, neumann_margin=denominator, leading=linear, max_remainder=error,
                min_corner=linear-error, resolvent_upper=resolvent,
                minimum_perturbation=1/resolvent)


def border(run):
    """Use the saved mode for a border. No new search for eigenvalues or trajectories."""
    d = run.response.d
    n = len(run.w)
    a = np.empty((n+1, n+1), complex)
    a[:n, :n] = run.z*d.g-d.h
    a[n, :n] = a[:n, n] = run.w.conj()/la.norm(run.w)
    a[n, n] = 0.
    b = la.inv(a)
    t, u, v, corner = b[:n, :n], b[:n, n], b[n, :n], b[n, n]
    residual = la.norm(a@b-np.eye(n+1))
    # A conservative allowance for ordinary binary64 dot products and assembling A.
    # This is a reproducible numerical margin check, not directed interval arithmetic.
    size = np.abs(a)
    size[:n, :n] = abs(run.z)*np.abs(d.g)+np.abs(d.h)
    unit = np.finfo(float).eps/2
    roundoff = 32*(n+2)*unit*(la.norm(size@np.abs(b))+np.sqrt(n+1))
    err = residual+roundoff
    require(err < 1.e-6, "border inverse residual")
    eta = err/(1.-err)
    gn = np.sqrt(la.norm(d.g, 1)*la.norm(d.g, np.inf))
    terr = la.norm(b)*eta
    uerr = terr
    verr = la.norm(b[-1])*eta
    un, vn = la.norm(u)+uerr, la.norm(v)+verr
    gu = d.g@u
    vg = v@d.g
    left = la.norm(vg@t)+gn*(verr*la.norm(t)+vn*terr)
    right = la.norm(t@gu)+gn*(la.norm(t)*uerr+terr*un)
    slope = abs(v@gu)-gn*(verr*la.norm(u)+vn*uerr)
    bounds = dict(G=gn, T=la.norm(t)+terr, u=un, v=vn, corner=abs(corner)+verr,
                  slope_lower=slope, left=left, right=right)
    require(gn < 1.01 and bounds["T"] < 6300. and max(un, vn) < 1.01
            and bounds["corner"] < 2.e-6 and slope > .62 and max(left, right) < 500.,
            "bounds for the feedback disk")
    test = margins()
    require(run.z.imag > test["radius"], "the disk remains in the growing half plane")
    return dict(frequency=[run.z.real, run.z.imag], dimension=n, inverse_residual=residual,
                roundoff_allowance=roundoff, bounds=bounds, disk=test,
                minimum_growth_inside=run.z.imag-test["radius"],
                scope="Analytic additions on the closed disk in these scaled coordinates only.")
