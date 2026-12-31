"""Reciprocal mass response on the saved moving comparison, in normalized optical units."""
from fractions import Fraction
from math import pi, sqrt
from types import SimpleNamespace as NS

import numpy as np
from scipy import linalg as la

from . import deformation_fields as df, deformation_matter as dm, deformation_spin as spin
from . import selection_modes as sm, shape_border, shape_trace, timing_series
from .gap_metric import require


def profiles(bg, key, count):
    """Real Jacobi coefficients, with the Fourier factor excluded from the gradient."""
    f, dy = sm.radial(bg.y, *key, count)
    dr = (2*np.sqrt(bg.y*(1-bg.y)))[:, None]*dy
    g = df.gradient(bg.y, key, f, dr)
    def gram(weight):
        return f.T@((bg.w*weight)[:, None]*f)
    k = np.einsum("y,yij,ykj->ik", bg.w*bg.S**2, g.conj(), g, optimize=True)
    require(np.max(abs(k.imag)) < 1.e-10, "real scalar stiffness")
    return NS(f=f, g=g, dr=dr, stiffness=k.real, kinetic=gram(bg.S**2), mass=gram(bg.S**4))


def geometry_columns(run):
    """Scale and lapse in the stored pencil, with the scale dipole still held out."""
    d, f = run.response.d, run.first
    ix = f.ix
    columns = np.r_[d.s:d.q.start, d.r:d.r+d.m, d.r+d.m:len(d.g), d.q.start:d.q.stop]
    slots = np.r_[ix.u.start+1:ix.u.stop, ix.h.start:ix.h.stop, ix.b.start:ix.b.stop,
                  ix.q.start:ix.q.stop]
    scale = d.scale[columns]
    return NS(columns=columns, u=f.u[:, slots]*scale, h=f.h[:, slots]*scale,
              b=f.b[:, slots]*scale[:, None], q=f.q[:, slots]*scale[:, None, None])


def vertex(run, trace, cols):
    """Functional derivative of the local fractional-mass source on the retained variables."""
    bg, d = run.bg, run.response.d
    result = np.zeros((len(bg.y), len(d.g)), complex)
    tr = dm.transitions(bg, df.A, run.z, 0, run.response.p.mode)
    for i, trial in enumerate(tr.rows):
        current = bg.ket[i//2]
        m = (spin.bilinear(current, trial) if i % 2 == 0 else spin.bilinear(trial, current))["mass"]
        result[:, tr.slices[i]] = ((-1)**(i//2)*bg.mu*bg.S)[:, None]*m
    result[:, cols.columns] = trace[0, df.O][:, None]*(cols.h+cols.u/bg.S[:, None])
    target = trace[1, df.A]
    error = la.norm(result@run.w-target)/la.norm(target)
    require(error < 1.e-9 and np.max(abs(result.imag)) < 1.e-14, "mass source replay")
    return result.real, error


def radial_mix(bg, cols, angular, static, slope, mass2):
    """First variation of the radial scalar equation on a nonuniform static profile.

    The scalar uses W times the fractional displacement. The test frequency is
    the negative of the physical frequency in the action pairing.
    """
    s, w = bg.S[:, None], bg.w[:, None]
    h, u = cols.h, cols.u
    potential = mass2*(s**4*h+4*s**3*u)*static[:, None]
    flux = -s[:, :, None]**2*cols.q[..., 0]
    flux[:, :, 0] += s**2*h+2*s*u
    constant = angular.f.T@(w*potential)
    constant += np.einsum("y,yki,yji->kj", bg.w*slope, angular.g.conj(), flux, optimize=True)
    linear = angular.f.T@(1j*w*s**2*cols.b[..., 0]*slope[:, None])
    require(max(np.max(abs(x.imag)) for x in (constant, linear)) < 1.e-15, "scalar angular phases")
    return constant.real, linear.real


def reciprocal(run, angular, coefficients, wave, z, mass2):
    """Direct weak evaluation independent of radial_mix and the component assembly."""
    bg, d = run.bg, run.response.d
    ix = run.first.ix
    x = d.scale*coefficients
    f = np.zeros(ix.size, complex)
    f[ix.u][1:], f[ix.h] = x[d.s:d.q.start], x[d.r:d.r+d.m]
    f[ix.b], f[ix.q] = x[d.r+d.m:], x[d.q]
    field = df.synthesize(run.first, f)
    s, h, u = bg.S, field.h, field.u
    v = wave.slope
    b = 1j*z*s**2*field.b[:, 0]*v
    b += mass2*(s**4*h+4*s**3*u)*wave.static
    g = np.zeros((len(s), 3), complex)
    g[:, 0] = (s*s*h+2*s*u)*v
    g -= (s*s*v)[:, None]*field.q[:, 0, :]
    return angular.f.T@(bg.w*b)+np.einsum("y,yij,yj->i", bg.w, angular.g.conj(), g)


def radial_channel(run, trace, cols, vertex_y, weight, mass2, count, disk, keep):
    """Evaluate one exchange through the existing radial Higgs sector on the stored fields."""
    bg, z = run.bg, run.z
    stationary = profiles(bg, df.O, count)
    angular = profiles(bg, df.A, count)
    j0 = stationary.f.T@(bg.w*trace[0, df.O].real)
    p0 = stationary.stiffness+mass2*stationary.mass
    # Keep the tiny response separate from one to avoid cancellation.
    x0 = la.solve(p0, -j0, assume_a="pos")
    static, slope = stationary.f@x0, stationary.dr@x0
    wave = NS(static=static, slope=slope)
    const, speed = radial_mix(bg, cols, angular, static, slope, mass2)
    l = angular.f.T@(bg.w[:, None]*vertex_y)
    v = l.astype(complex)
    v[:, cols.columns] += const+z*speed
    geom = reciprocal(run, angular, run.w, wave, z, mass2)
    first = angular.f.T@(bg.w*trace[1, df.A])
    p = angular.stiffness+mass2*angular.mass-z**2*angular.kinetic
    b = v@run.w
    x1 = la.solve(p, -b)
    ret = v.T@x1/weight
    first_profile = angular.f@x1/weight
    # Area of the frequency disk enters only through a supremum, not sampled phases.
    sup_z = abs(z)+disk["radius"]
    pmin = (la.eigvalsh(angular.stiffness+mass2*angular.mass)[0]
            -sup_z**2*la.eigvalsh(angular.kinetic)[-1])
    require(pmin > 0., "radial scalar regular on the disk")
    vmax = la.norm(v)+disk["radius"]*la.norm(speed)
    bound = vmax**2/(weight*pmin)
    checks = dict(background=la.norm(p0@x0+j0)/la.norm(j0),
                  source=la.norm(b-first-geom)/la.norm(b),
                  propagator=la.norm(p@x1+b)/la.norm(b),
                  pairing=abs(run.w@ret-b@x1/weight)/abs(b@x1/weight))
    require(max(checks.values()) < 1.e-8, "stationary and moving scalar checks")
    record = dict(count=count, static_average=bg.w@static/weight,
                  static_peak_sampled=max(abs(static))/weight,
                  first_norm=la.norm(x1)/weight, first_peak_sampled=max(abs(first_profile)),
                  projected_mass_source=la.norm(first), metric_change_in_scalar_equation=la.norm(geom),
                  reaction_norm=la.norm(ret), scalar_lower=pmin, vertex_upper=vmax,
                  correction_upper=bound, correction_times_resolvent=bound*disk["resolvent_upper"],
                  checks=checks)
    if keep:
        record.update(static_coefficients=x0/weight, first_coefficients=timing_series.pair(x1/weight))
    return record


def audit(run, sol, third, family, disk):
    """Contrast a general local mass-only response with the normalized radial field example."""
    bg = run.bg
    trace = shape_trace.density(run, sol, third)
    cols = geometry_columns(run)
    vertex_y, err = vertex(run, trace, cols)
    # No extra truncation of the load. Any orthonormal profile projection is a contraction.
    channel = np.sqrt(bg.w)[:, None]*vertex_y
    norm = la.svdvals(channel)[0]
    slope = abs(shape_trace.log_slopes(float(family["shape"]))["e"]["fixed_tau_R"])
    zmax = abs(run.z)+disk["radius"]
    ytau = float(Fraction(family["kernel"]["inputs"]["Y"][0]))
    vr = sqrt(2)*1.5/ytau
    weight = 2*pi**2*vr**2
    quartic = 1/8
    mass2 = 2*quartic*vr**2
    gap = 3*bg.S.min()**2-zmax**2*bg.S.max()**2
    require(gap > 0., "angular gradient bound")
    general = dict(replay_relative=err, mass_vertex_norm=norm, log_shape_vertex_norm=norm*slope,
                   min_mass_compliance=disk["minimum_perturbation"]/norm**2,
                   min_shape_compliance=disk["minimum_perturbation"]/(norm*slope)**2,
                   bare_radial_gap_all_positive_quartics=gap,
                   bare_radial_bound=norm**2/(weight*gap))
    scan = [radial_channel(run, trace, cols, vertex_y, weight, mass2, count, disk, count == 46)
            for count in (24, 34, 46)]
    change = max(abs(scan[-1][k]/scan[-2][k]-1.) for k in ("static_average", "first_norm", "reaction_norm"))
    require(change < 1.e-6, "scalar refinement")
    return dict(general=general, example=dict(vR=vr, W=weight, quartic=quartic, mass_squared=mass2,
                refinement=change, scan=scan), full_background_rebalanced=False,
                feedback_scope="First radial exchange on the original background. Other Hessian changes excluded.")
