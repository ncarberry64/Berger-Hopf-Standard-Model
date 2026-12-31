"""Signed particle current through the moving zero of the slice-normal density."""
import numpy as np

from bhsm.systems import deformation_fields as df, deformation_marker as marker
from bhsm.systems.deformation_spin import bilinear
from bhsm.systems.gap_metric import require


def _pair(left, right):
    """Return density and tetrad current per unit reference volume, both occupations."""
    d = [bilinear(l, r) for l, r in zip(left.bra, right.ket, strict=True)]
    return np.stack([a["rho"] for a in d], axis=1), np.stack([a["current"] for a in d], axis=1)


def _mv(q, j):
    return np.einsum("yij,ykj->yki", q, j)


def _drift(w, rho, j):
    """First variation of (1+h) exp(-Q/2) j - b rho with spinors fixed."""
    return w.h[:, None, None]*j-.5*_mv(w.q, j)-w.b[:, None, :]*rho[..., None]


def _coord(y, j):
    """Convert increasing-radius, phi, psi components to coordinate flux."""
    return j*np.stack((2*np.sqrt(y*(1-y)), 1/np.sqrt(y), 1/np.sqrt(1-y)), 1)[:, None, :]


def _energy_tilt(run, s, j):
    """Optical density subtracted by boosting to the frame of zero total flux."""
    from bhsm.systems import electron_relative as er
    r, y = run.response, np.array([.5])
    w = r.d.scale*run.w
    u = er.selection_modes.radial(y, 1, 0, r.d.m)[0][0, 1:]@w[r.d.s:r.d.q.start]
    q = np.einsum("i,ijk->jk", w[r.d.q], er.coupled_geometry.basis(y, r.d.pairs)[0])
    p = er._momentum(.5, s, 0., run.bg.gamma, run.z, u, q, w[r.d.r+r.d.m:])
    v = p/er._enthalpy(r, .5, 1.5/run.bg.gamma)
    return v@j


def _at_cut(run, sol, limit, energy_frame):
    """Mean influx at order two and the two local first harmonics."""
    bg, mean = run.bg, sol[df.O].field
    weights, half = marker._weights(bg, limit)
    l0, grad = weights[df.O][:2]
    signs = np.array([1., -1.])
    rho, j = _pair(bg, bg)
    f0 = _coord(bg.y, j)
    slope = grad@rho@signs
    s = l0@bg.S
    require(abs(slope)>1.e-6 and abs(l0@rho@signs)<1.e-8, "simple zero at half")
    rho2, j2 = _pair(bg, mean)
    r, u = _pair(mean, bg)
    rho2, j2 = rho2+r, j2+u+_drift(mean, rho, j)
    # At y=1/2 the scale is even, S_y=0. The two angular currents agree.
    j0 = np.sqrt(.5)*(l0@(f0[:, 0, 1:]-f0[:, 1, 1:]))
    corr = _energy_tilt(run, s, j0) if energy_frame else 0.
    angle, sampled, cut, swept, local = 0., 0., 0., 0., []
    for key in (df.A, df.B):
        w, m = run.fields[key], run.fields[df.neg(key)]
        r, u = _pair(bg, w)
        a, b = _pair(w, bg)
        r, u = r+a, u+b
        v = _coord(bg.y, u+_drift(w, rho, j))
        # The zero mode of products pairs each harmonic with its conjugate.
        t, h = _pair(m, w)
        a, b = _pair(w, m)
        rho2 += t+a
        j2 += h+b+2*(_drift(m, r, u)+_mv(m.q, _mv(w.q, j)/8-.5*w.h[:, None, None]*j)).real
        p, dp = weights[key][:2]
        density = p@r@signs
        # The second wave exchanges angles, conjugates and reverses momentum.
        d = ((corr if key == df.A else -np.conj(corr))-density)/slope
        k = np.array(key)
        tangential = l0@(f0[:, :, 1:]@k)
        # Positive is toward y>Y. Wall speed matters separately for each leg.
        flux = p@v[:, :, 0]-1j*d*tangential+1j*w.z*d*(l0@rho)
        local.append(flux/s**3)
        cut += (abs(density)**2-abs(density+slope*d)**2)/slope
        swept -= 2*((density+slope*d).conjugate()*(-1j*w.z*d)).real
        sampled += 2*(d.conjugate()*(dp@v[:, :, 0]@signs)).real
        # The coordinate angular component has an inverse polar square root.
        # Lower with the reference metric first and undo it only at the cut.
        radii2 = bg.y if key == df.A else 1-bg.y
        angular_flux = 2*(p*radii2)@(v[:, :, 1:]@k)@signs
        angle -= 2*((1j*d).conjugate()*angular_flux).real
    local = np.asarray(local)
    total = local@signs
    radial = l0@_coord(bg.y, j2)[:, :, 0]@signs
    net = radial+sampled+angle+swept
    bulk = half@rho2@signs
    charge = bulk+cut
    rate = 2*run.z.imag*charge
    require(abs(net-rate)<1.e-8, "moving-cut continuity at second order")
    return dict(shift_from_normal=abs(corr/slope), rest_charge=(half@rho@signs).real, bulk=bulk.real, moving_cut=cut.real,
                charge_change=charge.real, geometric_rate=rate.real,
                radial=radial.real, location=sampled, tilt=angle, swept=swept, net=net.real,
                balance_error=abs(net-rate), integrand_imag=abs(net.imag),
                harmonics=np.stack((total.real, total.imag), axis=-1).tolist(),
                individual_amplitudes=abs(local).tolist(),
                signed_rms=np.sqrt(2*np.sum(abs(total)**2)),
                signed_max=2*np.sum(abs(total)))


def measure(run, sol, limit=84):
    """Flux through the signed density zero of the hypersurface normal."""
    return _at_cut(run, sol, limit, False)


def energy_cut(run, sol, limit=84):
    """Select the zero with the local energy frame. Integrate on the same slice."""
    return _at_cut(run, sol, limit, True)
