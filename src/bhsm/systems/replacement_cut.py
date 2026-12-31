"""Excess normal-observer energy swept into the moving positive charge region."""
from types import SimpleNamespace as NS

import numpy as np

from . import contact_balance as cb, deformation_fields as df, deformation_spin as spin
from . import association_slip, deformation_marker as marker, timing_series as ts
from .gap_metric import require


def _lapse_rows(bg, wave):
    """Separate the charged and Maxwell normal densities before converting to proper units."""
    lapse = NS(key=df.O, z=0., **{k: np.zeros_like(getattr(wave, k)) for k in df.FIELDS})
    lapse.h[:] = 1.
    stationary = spin.stationary(bg)
    read = spin.op(bg, [lapse])
    change = spin.contract(spin.op(bg, [lapse, wave]), stationary)
    for j in (0, 1):
        for left, right in ((wave, bg), (bg, wave)):
            change += (-1)**j*spin.contract(read, spin.bilinear(left.bra[j], right.ket[j]))
    electric = bg.D*wave.D + bg.B*wave.B
    tensor = np.einsum("yi,yj->yij", bg.D, bg.D)+np.einsum("yi,yj->yij", bg.B, bg.B)
    em = (electric.sum(axis=-1)+.5*(tensor*wave.q).sum(axis=(1, 2)))/bg.lam
    return np.array([spin.contract(read, stationary), tensor.trace(axis1=1, axis2=2)/(2*bg.lam)]), np.array([change, em])


def _read(run, count, base, change):
    r, bg, wave = run.response, run.bg, run.fields[df.A]
    w, d = r.d.scale*run.w, r.d
    weights = marker._weights(bg, count)[0]
    h0, h = weights[df.O][0], weights[df.A][0]
    s = h0@bg.S
    y = .5
    point = np.array([y])
    f, fy = (a[0] for a in cb.sm.radial(point, 1, 0, d.m))
    modes = np.r_[0., w[d.s:d.q.start]]
    k = 1+2*np.arange(d.m)
    u, lap = f@modes, -f@(k*(k+2)*modes)
    shear = np.einsum("i,ijk->jk", w[d.q], cb.coupled_geometry.basis(point, d.pairs)[0])
    offset, charge, _, fields, _, _ = cb.ep._profiles(bg.a, bg.state)
    opt = cb.ep._optical(bg.a, bg.state, y, s, 0., fields["flow"], charge)
    intensity = f@(d.columns[:, :d.m].T@w[d.c:d.s])
    beam = intensity-.5*np.sum(shear*opt["optical_pressure"])
    optical = (beam-4*opt["optical_density"]*u/s)/s**4
    pair = (change@h-4*(base@h0)*u/s)/s**4
    summed, projection = cb._charged(r, y, s, u, shear, w)
    curvature = cb._curvature(y, s, 0., 8*offset.deriv()(0.), bg.gamma, u, fy@modes, lap, shear)
    shift = weights[df.B][0]@wave.b[:, 0]
    chk = dict(projected_constraint=abs(summed+optical-curvature),
               split_vs_extended_rows=abs(abs(pair.sum()-summed)-projection),
               background=abs((base@h0).sum()-fields["pair_field"](0.)),
               scale=abs(u-h@wave.u))
    return s, shift, np.r_[optical, pair, curvature], intensity, chk


def _product(s, speed, values):
    return -2*s**3*(speed.conjugate()*values).real


def _sky(run, order):
    """Local fundamental intensity from the retarded equation before radial projection."""
    sl = association_slip
    poly = sl.geometry(run)
    u, weights = sl.roots_legendre(order)
    theta = np.arange(2*order)*np.pi/order
    u = u[:, None]
    _, _, x, y = sl.orbit(u, theta, 0.)
    f, dx, dy = sl.kin.intensity(run.bg.state[3], 1.5/run.bg.gamma, x, y)
    weights = weights[:, None]/(4*order)
    z = weights*(4*f+x*dx+y*dy)
    b = weights*dx
    count = 2*run.response.d.m+12
    times = np.pi*np.arange(count)/count
    data = []
    for t in times:
        v = sl.vertex(poly, *sl.orbit(u, theta, t))*np.exp(-1j*t)
        data.append([np.sum(z*v), np.sum(b*v)])
    a, c = (np.fft.fft(data, axis=0)/count).T
    k = 1+2*np.rint(np.fft.fftfreq(count, 1/count))
    return np.sum((k*a-c)/(run.z-k))


def measure(run):
    """Normal sweep of density above the stationary cut value, per |a| squared and optical time."""
    eta, _ = association_slip.displacement(run)
    data = _lapse_rows(run.bg, run.fields[df.A])
    s, shift, densities, intensity, checks = _read(run, 84, *data)
    _, shift2, other, _, _ = _read(run, 76, *data)
    order = run.response.d.m+24
    local = _sky(run, order)
    speed = -1j*run.z*eta+shift
    labels = ["optical", "charged", "maxwell", "total"]

    def rows(values):
        return dict(zip(labels, values))

    projected = _product(s, speed, densities)
    checks.update(interpolation=max(abs(densities-other)), shift=abs(shift-shift2),
                  sky=abs(local-_sky(run, order-8)))
    projected_total = densities[3]
    densities[0] += (local-intensity)/s**4
    densities[3] = densities[:3].sum()
    sweep = _product(s, speed, densities)
    coordinate = _product(s, -1j*run.z*eta, densities)
    strip = _product(s, eta, densities)
    sampled = _product(s, eta, -1j*run.z*densities)
    rate = 2*run.z.imag*strip
    checks["moving_strip"] = max(abs(rate-sampled-coordinate))
    require(s > 0 and np.all(np.isfinite(densities)), "regular moving charge zero")
    return dict(sweep=rows(sweep), coordinate_sweep=rows(coordinate), strip=rows(strip),
                strip_rate=rows(rate), sampled_rate=rows(sampled), projected_sweep=rows(projected),
                density=ts.pair(densities), labels=labels, scale=s, marker=ts.pair(eta),
                speed=ts.pair(speed), shift=ts.pair(shift), checks=checks, sky_order=order,
                optical_projection_gap=abs(local-intensity)/s**4,
                local_constraint_gap=abs(densities[3]-projected_total),
                projected_sweep_sum_gap=abs(projected[:3].sum()-projected[3]))
