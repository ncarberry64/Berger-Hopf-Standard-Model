"""Reconstruct a single return profile from the resolved angular differential."""
from dataclasses import dataclass, replace

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from . import axial_response as ar, axial_shift as sh, axial_tensor as at
from . import mixed_induction as mi, return_contact as rc
from .gap_metric import require


def restricted_floor(c, r, pose):
    """Variable Maxwell amplitudes, same projected spin and inverse length."""
    q = rc.unpack(pose)[0]
    energy = rc.budget(c, pose)[0][2:].sum()
    j = -mi.expect(q, mi.S)[2]/2
    s = np.cos(c.x)
    alpha, rate = .08, 2.1864
    angular = rate-alpha/s
    wave = np.diag(c.d)-(c.basis*(c.weight*angular**2))@c.basis.T
    smallest = np.linalg.eigvalsh(wave)[0]
    fee = rc.ZETA*at.inertia(r*rc.ZETA)/16*(c.weight@np.sin(c.x)**2)
    lower = (rate-alpha*rc.ZETA)*j-alpha**2*fee-energy
    require(smallest > .0004 and lower > .00087, "dual test")
    return np.array([smallest, fee, lower])


@dataclass
class Formation:
    caps: rc.Caps
    state: np.ndarray
    omega: float
    ratio: float
    layer: np.ndarray
    op: np.ndarray


def form(c, r, reference):
    """Solve the stationary circular projected problem with zero axial mismatch."""
    pose = reference
    s = np.cos(c.x)
    previous = sh.spin_weight(c)
    for _ in range(30):
        _, y, _, z, *_ = rc.unpack(pose)
        density = sum((c.basis.T@a[:, 0])**2 for a in (y, z))
        layer = density/(c.weight@density)
        ratio = c.weight@(layer/s)
        coeff = c.basis@(c.weight*layer/s)/(ratio**2*np.sqrt(r))
        caps = replace(c, d=c.d*(rc.ZETA/ratio)**2,
                       g=coeff/np.sqrt(rc.radial.CAP), h=coeff/np.sqrt(5*np.pi**2))
        pose, omega = rc.steady(caps)
        if np.linalg.norm(layer-previous) < 1.e-12:
            break
        previous = layer
    else:
        raise ValueError("shared profile iteration failed")
    # I_tau is proportional to (R/r)^2 at fixed r.
    return Formation(caps, pose, omega, ratio, layer, sh.constraint(c, r)*(rc.ZETA/ratio))


def load(branch, pose):
    """Local generator per Lambda cos(x). No separate seed term."""
    c = branch.caps
    q, y, v, z, w, *_ = rc.unpack(pose)
    value = branch.layer[:, None]*mi.expect(q, mi.S)/2
    return value+np.cross(c.basis.T@y, c.basis.T@v)+np.cross(c.basis.T@z, c.basis.T@w)


def budget(branch, pose):
    parts, angular = rc.budget(branch.caps, pose)
    shift = np.sum((branch.op@load(branch, pose))**2)/2
    return parts.sum()+shift, angular, shift


def derivative(branch, pose):
    """Vary the same completed angular energy in both the spin and wave equations."""
    c = branch.caps
    q, y, v, z, w, *_ = rc.unpack(pose)
    grad = branch.op.T@(branch.op@load(branch, pose))
    ham = np.einsum('a,aij->ij', branch.layer@grad, mi.S)/2
    result = rc.derivative(c, pose, branch.omega)
    dq, *blocks = rc.unpack(result)
    dq -= 1j*(ham@q-q@ham)
    for d, field in zip(blocks[:4], (y, v, z, w)):
        d += c.basis@np.cross(grad, c.basis.T@field)
    return result


def gap(branch, pose):
    """Axial stress of the projected fields and occupation before extra metric terms."""
    c = branch.caps
    _, y, _, z, _, *_ = rc.unpack(pose)
    old, _, _ = rc.pressure(c, pose)
    term = 0.
    for u in (y, z):
        b = 2*(c.basis.T@u)/np.cos(c.x[:, None])
        a = c.slope.T@u
        term += rc.angular_gap(a.T@(c.weight[:, None]*a)-b.T@(c.weight[:, None]*b))
    return old+term*(1/branch.ratio**2-1/rc.ZETA**2)


def launch(branch, excess, sign):
    """Reuse the shape of the saved local kick, including the new shift cost."""
    c, ref = branch.caps, branch.state
    delta = rc.packet(c, ref, excess, sign)-ref
    total = budget(branch, ref)[0]
    def error(scale):
        return budget(branch, ref+scale*delta)[0]-total-excess
    return ref+brentq(error, .5, 1.1)*delta


def trace(branch, excess, sign, steps=256):
    """Respond to one impulse with no later holding force or state reset."""
    c = branch.caps
    start = launch(branch, excess, sign)
    times = np.linspace(0., 2*np.pi*branch.ratio, steps+1)
    out = solve_ivp(lambda _, p: derivative(branch, p), (0., times[-1]), start,
                    method="DOP853", t_eval=times, rtol=2.e-9, atol=1.e-11)
    require(out.success, "response integration")
    rows = []
    slopes = tip_slopes(branch)
    for pose in out.y.T:
        total, angular, shift = budget(branch, pose)
        q, y, v, *_ = rc.unpack(pose)
        a, e = c.g@y, c.g@v
        # A phase change or tilt cannot change the two singular values.
        shape = np.linalg.svd(np.stack([branch.omega*a, e]), compute_uv=False)
        rows.append([total, np.linalg.norm(angular), shift, gap(branch, pose),
                     np.linalg.norm(a), np.linalg.norm(e), shape[0]-shape[1],
                     np.linalg.norm(q@q@q-q), np.linalg.norm(e-branch.omega*mi.TURN@a),
                     np.linalg.norm(tip_load(slopes, pose))])
    return np.array(rows).T


def tip_slopes(branch):
    """Coefficients of the leading power of cos(x) at either pole."""
    k, harmonics = rc.harmonics(branch.caps)
    row = ((-1.)**np.arange(len(k))*k)@harmonics
    _, y, _, z, *_ = rc.unpack(branch.state)
    axis = np.column_stack([y[:, 0], z[:, 0]])
    return row, np.sum((row@axis)**2)/np.sum(axis**2)


def tip_load(slopes, pose):
    """Coefficient of load / cos(x)^2 in the fixed-layer evolution."""
    row, amplitude = slopes
    q, y, v, z, w, *_ = rc.unpack(pose)
    return (amplitude*mi.expect(q, mi.S)/2 + np.cross(row@y, row@v)
            + np.cross(row@z, row@w))


def tip_amplitude(branch):
    return np.sqrt(tip_slopes(branch)[1]/(8/(3*np.pi)))


def summarize(branch, excess, sign):
    rows = trace(branch, excess, sign)
    energy, angular, shift, pressure, a, e, distortion, spectrum, defect, tip = rows
    ratio = distortion/distortion[0]
    require(abs(energy[0]-budget(branch, branch.state)[0]-excess) < 1.e-11 and
            np.ptp(energy) < 3.e-10 and max(angular) < 1.e-9 and max(spectrum) < 1.e-9,
            "response invariants")
    require(min(a) > .057 and min(e) > .119 and min(pressure) > 1.9 and
            min(ratio) > .95, "persistent distortion in the sampled response")
    require(max(tip) > 1.e-5, "pole regularity lost")
    return dict(peak_tip_load_coefficient=round(max(tip), 9),
                minimum_shape_error_fraction=round(min(ratio), 8),
                final_shape_error_fraction=round(ratio[-1], 8),
                minimum_projected_position=round(min(a), 8),
                minimum_projected_momentum=round(min(e), 8),
                minimum_field_and_occupation_gap=round(min(pressure), 8),
                peak_angular_constraint_energy_ratio=round(max(shift)/excess, 8),
                samples=dict(error=ratio[::4].round(8).tolist(),
                             constraint_fraction=(shift[::4]/excess).round(8).tolist()))


def profiles(c, pose, branch):
    """Positive magnitudes of opposing currents, normalized to unit integral."""
    s = np.cos(c.x)
    tail = (np.pi-2*c.x-np.sin(2*c.x))/np.pi
    p = tail*(2-tail)*s
    old = sh.spin_weight(c)
    j = -mi.expect(rc.unpack(pose)[0], mi.S)[2]/2
    wave = old+sh.momentum(c, pose)[:, 2]/j
    require(max(abs(c.weight@a-1) for a in (old, wave, branch.layer)) < 1.e-10,
            "unit depth profiles")
    return {k: v.round(10).tolist() for k, v in
            dict(depth=c.x*2/np.pi, previous=p*old, wave=p*wave, shared=p*branch.layer).items()}


def audit(parent, mixed, path, coupled):
    c, r, pose, omega = ar.inputs(parent, mixed, path, coupled)
    old = parent["results"]["contact"]
    lower = restricted_floor(c, r, pose)
    branch = form(c, r, pose)
    energy, ang, extra = budget(branch, branch.state)
    require(np.linalg.norm(ang) < 1.e-10 and np.max(abs(load(branch, branch.state))) < 1.e-10
            and extra < 1.e-20 and np.linalg.norm(derivative(branch, branch.state)) < 1.e-9,
            "projected balance")
    require(tip_amplitude(branch) > 1. and
            np.linalg.norm(tip_load(tip_slopes(branch), branch.state)) < 1.e-9, "stronger input domain fails")
    fine, _, seed, _ = ar.inputs(parent, mixed, path, coupled, count=40)
    other = form(fine, r, seed)
    require(abs(energy-budget(other, other.state)[0]) < 1.e-8 and
            abs(branch.ratio-other.ratio) < 1.e-8 and
            abs(restricted_floor(fine, r, seed)[2]-lower[2]) < 1.e-8, "radial refinement")
    pulses = {}
    for key, data in old["pulses"].items():
        for sign, name in [(1, "plus"), (-1, "minus")]:
            pulses[key+"_"+name] = summarize(branch, data["impulse_energy"], sign)
    refined = trace(other, old["pulses"]["out"]["impulse_energy"], 1, 512)
    check = refined[6, ::8]/refined[6, 0]
    change = max(abs(check-pulses["out_plus"]["samples"]["error"]))
    require(change < 2.e-5, "refined shape response")
    return dict(
        original=dict(radius_ratio=round(rc.ZETA, 11), omega=round(omega, 11),
                      energy=round(sum(old["energies"]), 11),
                      dual_pencil_floor=round(lower[0], 10), shift_coefficient=round(lower[1], 10),
                      extra_required_at_same_readings=round(lower[2], 10)),
        formed=dict(radius_ratio=round(branch.ratio, 11), omega=round(branch.omega, 11),
                    energy=round(energy, 11), extra_generator_below=1.e-10,
                    tip_input=round(tip_amplitude(branch), 8),
                    axial_gap=round(gap(branch, branch.state), 9),
                    admissible_on_zero_trace_domain=False, pressure_balanced=False),
        profiles=profiles(c, pose, branch), steps=256, trips=np.linspace(0., 2., 65).tolist(), pulses=pulses,
        shape_refinement_change=float("%.3g" % change), fixed_profile_during_test=True,
        assumptions=["one projected state on weighted reciprocal caps",
                     "fixed intrinsic length and mass", "new differential radius at formation",
                     "additional energy of the parent geometry not determined"],
        physical_prediction=False, restoration_established=False)
