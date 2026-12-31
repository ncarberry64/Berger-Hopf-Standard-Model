"""Elastic redirection at a corrugated contact on the unit optical three-sphere."""
from math import cos, pi, sin

import numpy as np

from .forward_tube import fourth
from .gap_metric import require


def reflect(x, gradient, rate, ray):
    """Unit incident energy. Return outgoing energy, direction and contact gains.

    Spatial components use the orthonormal x, phi, psi frame. Contact gains use
    canonical x, phi, psi momenta followed by optical energy.
    """
    require(0 < x < pi/2, "regular tube")
    g = np.asarray(gradient, dtype=float)
    v = np.asarray(ray, dtype=float)
    require(g.shape == (2,) and v.shape == (3,) and abs(v@v-1) < 1.e-12,
            "two slopes and unit incident direction")
    cov = np.r_[1., -g/[cos(x), sin(x)]]
    den = cov@cov-rate*rate
    require(den > 0, "timelike contact")
    impulse = 2*(v@cov-rate)/den
    energy = 1-impulse*rate
    return energy, (v-impulse*cov)/energy, impulse*np.r_[1., -g, rate]


def inventory(m, n, order=6):
    """Unsigned helical momentum paired with 1, A-1/3, UV, H4 on the diamond."""
    scale = max(abs(m), abs(n))
    require(scale > 0 and order >= 4, "nonzero helix and polynomial quadrature")
    # U=s*r, V=+/- s*(1-r). Simultaneous reversal cancels the measure's 1/2.
    z, w = np.polynomial.legendre.leggauss(order)
    s = (1+z[:, None])/2
    cut = abs(m)/(abs(m)+abs(n))
    out = np.zeros(4)
    for a, b in ((0., cut), (cut, 1.)):
        r = a+(1+z)*(b-a)/2
        u = s*r
        for sign in (-1, 1):
            v = sign*s*(1-r)
            measure = (b-a)*np.outer(w, w)*s*np.abs(n*u-m*v)/(4*scale)
            out += [np.sum(measure*p) for p in (1., u*u+v*v-1/3, u*v, fourth(u, v)[0])]
    return out


def drag(w):
    """Net normal pressure and its derivative for equal unit isotropic skies."""
    require(np.all(np.abs(w) < 1), "timelike normal motion")
    return (-2*w*(1+w*w/3)/(1-w*w),
            -2*(1+2*w*w-w**4/3)/(1-w*w)**2)


def contact(modes, omega, amplitude_rate=0., size=64):
    """Instantaneous elastic load on a periodic graph. Fixed input on both sides."""
    angle = np.arange(size)*2*pi/size
    phase = np.stack(np.meshgrid(angle, angle, indexing="ij"), axis=-1)
    k = np.asarray(modes, dtype=float)
    require(k.ndim == 2 and k.shape[1] == 2 and np.all(k == np.rint(k)),
            "integral angular modes")
    profile = np.cos(phase@k.T).sum(axis=-1)
    x = pi/4+profile/12
    require(np.all((x > 0) & (x < pi/2)), "regular chart")
    g = -np.sin(phase@k.T)@k/12
    norm = np.sqrt(1+(g[..., 0]/np.cos(x))**2+(g[..., 1]/np.sin(x))**2)
    rate = amplitude_rate*profile-g@omega
    w = rate/norm
    pressure, slope = drag(w)
    # The area factor N cancels against the radial projection 1/N.
    radial = np.sin(2*x)*pressure
    tau = -radial[..., None]*g
    gram = np.einsum("ab,abi,abj->ij", -np.sin(2*x)*slope/norm, g, g)/(size**2)
    return dict(max_abs_normal_speed=float(np.max(abs(w))),
                torque=tau.mean(axis=(0, 1)).tolist(),
                absolute_local_net_torque=abs(tau).mean(axis=(0, 1)).tolist(),
                power_into_contact=float(np.mean(radial*rate)),
                power_into_rays=float(np.mean(-np.sin(2*x)*norm*w*pressure)),
                minus_torque_jacobian=gram.tolist(),
                drag_eigenvalues=np.linalg.eigvalsh(gram).tolist())


def audit():
    """Conditional controls. No fitted drive, inferred wall motion or physical units."""
    one = [(2, 1)]
    pair = one+[(1, 2)]
    omega = [.3, .2]
    cases = {}
    for name, modes, velocity, rate in (
            ("single_rigid", one, omega, 0.),
            ("pair_rigid", pair, omega, 0.),
            ("pair_standing", pair, [0., 0.], .25)):
        row = contact(modes, velocity, rate, 128)
        coarse = contact(modes, velocity, rate, 64)
        # Supremum and absolute-value integrals need not be spectrally accurate.
        row["smooth_grid_change"] = max(float(np.max(abs(np.asarray(row[key])-coarse[key])))
                                         for key in ("torque", "power_into_contact",
                                                     "minus_torque_jacobian"))
        cases[name] = dict(modes=modes, omega=velocity, amplitude_rate=rate, **row)
    a, d, l, h = inventory(2, 1)
    aligned = d+2*l
    h_limit = (aligned-2*a/3)/(a-h)
    endpoint = dict(inventory_weights=[a, d, l, h],
                    fixed_energy_aligned_h_per_D=-aligned/h,
                    fixed_energy_min_L_per_D=(2*h/3-d)/l,
                    aligned_max_h_per_D=h_limit,
                    aligned_max_energy_change_per_D=-2/3-h_limit)
    return dict(status="conditional_elastic_contact", physical_prediction=False,
                assumptions=["Unit optical S3, timelike reflecting graph",
                             "Equal isotropic unit incident intensities for drag controls",
                             "Single helical symmetry on every leg and reciprocal split for endpoint bounds",
                             "Positive rigid or matched launch and specified simultaneous-even endpoint"],
                helical_21=endpoint, controls=cases)
