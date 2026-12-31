"""Steady local rotation with a nonzero axial shift and zero total generator."""
from dataclasses import replace
import numpy as np
from scipy.optimize import root
from scipy.special import roots_legendre
from scipy.interpolate import CubicSpline

from . import axial_tensor as at, mixed_induction as mi, renewal_profile as pr
from . import renewal_stress as rs, return_contact as rc
from .differential_wave import CUT, Evolution
from .gap_metric import require


def change(m, amplitude):
    """Rearrange the same label smoothly, keeping both ends and the tip powers."""
    F = m.F+amplitude*m.F*m.lam
    density = m.density*(1+amplitude*(1-3*m.F*m.F))
    lam = m.lam*(1-2*amplitude*m.F**2-amplitude**2*m.F**2*m.lam)
    require(min(density) > 0. and max(np.diff(density)) < 0, "material chart")
    return pr.Label(F, lam, density, 15/8*lam**2*density)


def solve_fields(ev, grad, state, initial):
    """Rotation with local differential rate varied in the wave and spin equations."""
    c = ev.c
    g, h = ev.read
    mat = (c.basis*grad)@ev.B
    rate = ev.layer@grad
    axial = np.linalg.solve(ev.K[1], g[:, 2])
    mass = np.linalg.inv(ev.M[0])
    factor = np.sqrt(rs.CAPS[0]/rs.CAPS[1])

    def equations(data, get=False):
        ax, az, bx, bz, ell, scalar, omega = data
        a, b = np.array([ax, 0., az]), np.array([bx, 0., bz])
        rho = scalar/rc.SCALE
        ham = rc.hamiltonian(c, ell, rho, a, b)+(ev.k-mi.K)*mi.T+(rate-omega)*mi.S[2]/2
        _, vec = np.linalg.eigh(ham)
        q = (vec*[-1., 0., 0., 1.])@vec.conj().T
        T = omega*np.eye(len(mat))-mat
        trans = np.linalg.solve(ev.K[0]-T@mass@T, g[:, 0])
        vel = mass@T@trans
        wave = np.stack([trans, np.zeros_like(axial), axial], axis=1)
        susc = np.sum(g*wave, axis=0)
        j = -mi.expect(q, mi.Q)
        jn = mi.expect(q, rc.NEUTRAL)/(1+c.inertia*(1+rho)**2*factor**2*susc/4)
        y, z = wave*j, wave*(factor*jn)
        v, w = np.zeros_like(y), np.zeros_like(z)
        v[:, 1], w[:, 1] = vel*j[0], vel*factor*jn[0]
        if get:
            return rc.pack(q, y, v, z, w, scalar, 0.), omega
        return np.r_[(a-susc*j)[[0, 2]], 1.e6*(b-susc*jn*factor**2)[[0, 2]],
                     ell-mi.expect(q, mi.T)/2,
                     rc.acceleration(c, q, ell, rho, b)*rc.SCALE/(2*c.stiffness),
                     mi.expect(q, mi.S[2])/2+y[:, 0]@v[:, 1]+z[:, 0]@w[:, 1]]

    q, y, _, z, _, sigma, _ = rc.unpack(state)
    seed = np.r_[np.sum(y*g, axis=0)[[0, 2]], np.sum(z*h, axis=0)[[0, 2]],
                 mi.expect(q, mi.T)/2, sigma, initial]
    answer = root(equations, seed, tol=1.e-12)
    require(np.linalg.norm(equations(answer.x)) < 2.e-9, "rotational response")
    return equations(answer.x, True)


def branch(sol, amplitude, shapes=16):
    """Continue the reference with prescribed material, recalculating both mean strain and shift."""
    old = sol.contact
    x, dx = old.caps.x, sol.dx
    s = np.cos(x)
    m = change(sol.material, amplitude)
    e, de = pr.basis(x, len(old.caps.d))
    c = pr.project(old.caps, old.r, x, dx, e, de, m)
    _, modes, slopes = at.modes(np.sin(x), dx*s, m.lam, 2*shapes, exponent=2*pr.K-2)
    f, df = modes[:, ::2], -slopes[:, ::2]
    coeff = np.linalg.lstsq(f, old.strain, rcond=None)[0]
    pat = rs.Pattern(c, old.r, m.P/(s*m.lam), f@coeff, old.pose, old.omega)
    pat.pose, pat.omega = rs.response(pat)
    comparison = pr.Solution(pat, m, dx, df@coeff, 0., 0)
    ev = Evolution(comparison)
    for index in range(32):
        load = ev.load(pat.pose)
        grad = ev.shift.T@(ev.shift@load)
        _, stress, _ = rs.pressure(pat)
        cost, residual, stiff = rs.shear(pat, f, df, coeff)
        force = residual+f.T@(c.weight*(stress@rs.AXIS)-2*(ev.shift@load)**2)
        if max(abs(ev.derivative(0., pat.pose))) < 1.e-9 and np.linalg.norm(force) < 1.e-9:
            return replace(comparison, shear_energy=cost, shear_slope=df@coeff, iterations=index+1)
        coeff -= np.linalg.solve(stiff, force)
        pat.strain = f@coeff
        ev = Evolution(comparison)
        pat.pose, pat.omega = solve_fields(ev, grad, pat.pose, pat.omega)
        ev.rate = pat.omega
    raise ValueError("coupled mean pressure and angular response")


def sample(sol):
    ev = Evolution(sol)
    c = ev.c
    L = ev.load(ev.start)
    shift = ev.shift@L
    _, pressure, _ = rs.pressure(sol.contact)
    q = sol.contact.strain
    g = np.pi**2*sol.contact.r
    total = pressure@rs.AXIS+16*g*(np.exp(8*q)-np.exp(2*q))
    residual = c.weight@total/2-shift@shift
    require(abs(c.weight@L) < 1.e-9 and abs(residual) < 1.e-7, "pressure and total rotation")
    require(np.max(abs(ev.derivative(0, ev.start))) < 1.e-9, "steady orientation")
    return dict(omega=round(ev.rate, 10), radius_ratio=round(ev.zeta, 10),
                retained_energy=round(ev.energy(ev.start)+sol.shear_energy, 10),
                angular_shift_energy=round(.5*(shift@shift), 12),
                signed_inner_generator=round(ev.inside@L, 10), mean_pressure_error=round(residual, 11),
                electric_charge=float(0.-np.trace(rc.unpack(ev.start)[0]).real.round(10)))


def budget(sol, excess):
    ev = Evolution(sol)
    a = CUT
    b = np.pi/4
    t, w = roots_legendre(64)
    x = (a+b+(b-a)*t)/2
    lam = CubicSpline(ev.c.x, sol.material.lam)(x)
    h = CubicSpline(ev.c.x, ev.h[:, 2])(x)
    # This tests a plateau of total angular momentum in the axial constraint.
    cost = (b-a)/2*(w@(1/(lam*np.cos(x)**5*h*h)))/ev.inertia
    d, cut, _, _ = ev.velocity_problem()
    maximum = np.sqrt(2*excess*(cut@d))
    require(cost > .07 and maximum < .01, "angular scale")
    return dict(half_unit_collar_cost=round(cost, 9),
                half_unit_collar_cost_in_kicks=round(cost/excess, 4),
                largest_cut_change_by_velocities=round(maximum, 9),
                half_unit_cut_kinetic_and_shift_cost=round(.125/(cut@d), 8))


def audit(renewal, sol, base):
    probes = {}
    for eps in (-.01, -.005, .005, .01):
        trial = branch(base, eps)
        measures = sample(trial)
        require(eps*measures["signed_inner_generator"] < 0., "direction of local mismatch")
        probes[str(eps)] = measures
    for eps in (-.01, .01):
        fine = sample(branch(sol, eps, 28))
        require(max(abs(probes[str(eps)][key]-fine[key]) for key in
                    ("omega", "radius_ratio", "retained_energy", "signed_inner_generator")) < 1.e-8,
                "refined steady rotations")
    energy = max(row["energy"] for row in renewal["results"]["profile"]["impulses"])
    return dict(status="conditional nonzero angular mismatch in stationary rotation",
                assumptions=["held normalized label F plus epsilon F(1-F^2)", "mean axisymmetric curvature",
                             "same orientation and signed spectrum", "material preparation work excluded"],
                probes=probes, cut_and_collar=budget(sol, energy), total_generator_zero=True,
                tip_powers=dict(angular_tail=round(3*pr.K+3, 9),
                                shift_minus_tip=round(2*pr.K-2, 9),
                                extra_material_derivative=round(4*pr.K-1, 9),
                                required_material_derivative=round(4*pr.K-5, 9),
                                angular_tail_for_leading_balance=round(3*pr.K+1, 9)),
                local_half_spin_selected=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
