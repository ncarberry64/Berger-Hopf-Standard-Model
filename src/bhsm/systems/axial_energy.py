"""Available-energy bounds and a signed rotating preparation on the fixed caps."""
from dataclasses import replace
from math import sqrt

import numpy as np
from scipy.linalg import eigh
from scipy.optimize import brentq, root

from . import depth_domain as domain, depth_local as local
from .gap_metric import require


def budget_floor(c, angular, purity, cap):
    """RH internally. Both parities, full finite grid, common field only."""
    rows = c.field/c.s[:, None]/np.sqrt(c.norm*c.eig)
    w = c.w*np.linalg.norm(rows, axis=1)
    b = np.linalg.eigvalsh((c.basis.swapaxes(-1, -2)*w)@c.basis).max()
    level = np.hypot(c.level.min(), c.mu)
    # Tangent lower bound on the minimum of the convex field cost.
    d = c.eig[0]*angular**2
    r = brentq(lambda x: x-2*b-d/x**3, 1.e-6, 2*b+1+d)
    slope = r-2*b-d/r**3
    extra = (r*r+d/r**2)/2-2*b*r-slope*slope/2
    return dict(coupling_norm=round(b, 10), field_floor_RH=round(extra, 10),
                pure_rH=round((2*level-2*b*b)/local.ZETA, 9),
                pure_fixed_L_rH=round((2*level+extra)/local.ZETA, 9),
                sea_fixed_L_rH=round((purity*level+extra)/local.ZETA, 9),
                continuum_A_threshold=round(sqrt(4.5*3.5)*(1-cap*local.ZETA/(2*level)), 9))


def seed(c):
    """Reverse the energy sign at |M|=3/2. Subtract partners with opposite M and energy."""
    psi = np.zeros((2, *c.level.shape, 12))
    energy = np.hypot(6, c.mu)
    a, b = np.sqrt((1+c.mu/energy)/2), np.sqrt((1-c.mu/energy)/2)
    for i, mag in enumerate([-.5, -1.5, -2.5, .5, 1.5, 2.5]):
        j, = np.flatnonzero((c.lam == 5.5) & (c.mag == mag))
        reverse = abs(mag) == 1.5
        psi[:, j, 0, i] = (-b, a) if reverse else (a, b)
        psi[:, j, 0, 6+(i+3) % 6] = (a, b) if reverse else (-b, a)
    return psi


def weights(params):
    f, g, alpha = params
    mass = np.array([f, g, 1-f-g])
    bias = np.array([0., alpha, 0.])
    require(0 < alpha <= g and min(mass) > 0, "signed occupation")
    pos = .5*np.r_[mass+bias, mass-bias]
    return np.r_[pos, -pos]


def orbit(c, params):
    """Relative equilibrium at given signed populations. No standing axial source added."""
    occ = weights(params)
    bare = seed(c)
    omega = np.sqrt(c.eig[0])
    y = np.zeros((len(c.eig), 3))
    y[0, 0] = np.sqrt(3*params[2]/omega)
    phi = c.t*0
    for _ in range(40):
        h = local.matrix(c, phi, y, omega)
        _, cols = eigh(h)
        overlap = bare.reshape(-1, 12).T@cols
        idx = np.argmax(abs(overlap), axis=1)
        diag = overlap[np.arange(12), idx]
        require(min(abs(diag)) > .95 and len(set(idx)) == 12, "separate signed states")
        psi = (cols[:, idx]*np.sign(diag)).reshape(bare.shape)
        q, j, _ = local.densities(c, local.reconstruct(c, psi), occ)
        force = local.field_force(c, j)
        mag = np.einsum("ainl,i,l->", psi**2, c.mag, occ)
        trial = np.zeros_like(force)
        trial[:, 2] = force[:, 2]/c.eig
        trial[1:, 0] = force[1:, 0]/(c.eig[1:]-omega**2)
        trial[0, 0] = np.sqrt(-mag/omega-trial[1:, 0]@trial[1:, 0])
        new = np.sqrt(c.eig[0]-force[0, 0]/trial[0, 0])
        pot = c.poisson@q
        err = max(abs(new-omega), np.linalg.norm(y-trial), np.linalg.norm(phi-pot))
        if err < 5.e-13:
            break
        omega, y, phi = new, trial, pot
    require(err < 5.e-13, "signed rotation")
    return psi, y, y@(omega*local.TURN.T), omega, occ


def readings(c, state):
    psi, y, v, omega, occ = state
    u = local.reconstruct(c, psi)
    q, j, _ = local.densities(c, u, occ)
    force = local.field_force(c, j)
    kinetic = (psi*local.radial_action(c, psi)).sum(axis=(0, 1, 2))@occ
    matter = kinetic-np.sum(force*y)
    coulomb = .5*(q*c.w)@(c.poisson@q)
    wave = .5*np.sum(v*v+c.eig[:, None]*y*y)
    angular = np.einsum("ainl,kij,ajnl,l->k", psi, c.total, psi, occ).real
    h = local.action(c, psi, u, y, q)-omega*c.mag[None, :, None, None]*psi
    freq = (psi*h).sum(axis=(0, 1, 2))
    residual = max(np.linalg.norm(h-psi*freq), abs(c.w@q),
                   np.linalg.norm(force-c.eig[:, None]*y-v@(omega*local.TURN.T)),
                   np.linalg.norm(angular+np.cross(y, v).sum(axis=0)))
    require(residual < 1.e-9, "signed equations and total angular generator")
    a = c.field@y
    orbital = 2*np.einsum("itl,ij,jtl,l->t", u[0], c.gap, u[1], occ)/c.s
    g = orbital+(c.weight[:, None]*((c.slope@y)**2-(c.field@v)**2-4*(a/c.s[:, None])**2)
                 -j*a/np.sqrt(c.norm)/c.s[:, None])@[-.5, -.5, 1.]
    return dict(energy_rH=(matter+coulomb+wave)/local.ZETA, matter_Lz=angular[2],
                axial_gap_RH=c.w@g, weighted_gap_RH=(c.w*c.s**2)@g, omega=omega,
                sin2_current=c.w@(j[:, 0]*c.s)/local.ZETA, occupation_purity=occ@occ,
                position_odd_moment=(c.w*c.s*c.t*c.weight)@a[:, 2],
                velocity_z=np.linalg.norm(v[:, 2]), residual=residual)


def prepare(c, energy, angular):
    """Use the free angular loads and least wave for the initial population guess."""
    scale = -angular/np.sqrt(c.eig[0])
    mag = 4*scale*((c.w*c.weight)@(c.field[:, 0]/c.s)**2)
    gap = domain.angular_gap(4, 1, np.array([.5, 1.5, 2.5]))
    net = (energy*local.ZETA-scale*c.eig[0])/12
    coeff = np.array([[1, 1, 1], [1, -1, 1], gap*[1, -1, 1]])
    f, g, _ = np.linalg.solve(coeff, [1., net, -mag/2])

    def missing(x):
        row = readings(c, orbit(c, x))
        return [row["energy_rH"]-energy, row["matter_Lz"]-angular, row["axial_gap_RH"]]

    sol = root(missing, [f, g, -angular/3])
    require(np.max(abs(sol.fun)) < 1.e-9, "matching constraints")
    return sol.x, orbit(c, sol.x)

def kick(c, state, excess):
    """Transverse y impulse. Remove projections that change field angular momentum."""
    _, y, v, _, _ = state
    profile = c.field.T@((c.w*c.weight*c.s**32)*(c.field@y[:, 0]))
    profile -= y@(np.linalg.pinv(y, rcond=1.e-12)@profile)
    dv = np.zeros_like(v)
    dv[:, 1] = np.sqrt(2*excess)*profile/np.linalg.norm(profile)
    require(abs(np.sum(v*dv))+np.linalg.norm(np.cross(y, dv).sum(axis=0)) < 1.e-12,
            "transverse pulse invariants")
    return dv


def axial_rate(c, state, dv):
    """Change of the fourth derivative of the weighted odd axial position at launch."""
    psi, _, _, _, occ = state
    u = local.reconstruct(c, psi)
    source = local.at_points(c, u, local.vector(c, dv), c.t*0)
    d2 = -1j*(c.basis.swapaxes(-1, -2)@(c.w[:, None]*source))
    du = local.reconstruct(c, d2)

    def cross(bra, ket):
        return np.einsum("itl,ij,jtl,l->t", bra.conj(), c.spin[2], ket, occ).real

    change = -2*(cross(du[0], u[1])+cross(u[0], du[1]))
    axial = c.field.T@((c.w/c.s/np.sqrt(c.norm))*change)
    return (c.w*c.s*c.t*c.weight)@(c.field@axial)



def pressure_control(c, state, dv):
    """Preserve energy, angular impulse and the polar material moment at launch."""
    _, y, v, omega, _ = state
    wt = c.w*(1-c.weight)
    vel, speed = c.field@v, c.field@dv
    mean = -wt@(speed**2).sum(axis=1)
    cross = -2*wt@(speed*vel).sum(axis=1)
    b = -mean/cross
    require(0. < b < 1., "material compensation angle")
    corrected = dv[:, 1, None]*np.array([sqrt(1-b*b), b, 0.])
    impulse = c.field@corrected
    require(abs(wt@(impulse**2+2*vel*impulse).sum(axis=1)) < 1.e-12
            and np.linalg.norm(np.cross(y, corrected).sum(axis=0)) < 1.e-12
            and abs(np.sum(v*corrected)) < 1.e-12, "material moment and total angular impulse")
    acc = v@(omega*local.TURN.T)
    derivative = 2*wt@((c.slope@y)*(c.slope@corrected)+
                       (4*(c.field@y)/c.s[:, None]**2-c.field@acc)*impulse).sum(axis=1)
    fourth = axial_rate(c, state, corrected)
    require(-.25 < derivative < -.23 and 3.e-14 < fourth < 3.2e-14,
            "material departure despite initial cancellation")
    return dict(component_y=round(b, 10), derivative_RH=round(derivative, 9),
                fourth_times_1e14=round(fourth*1.e14, 5), sustained_balance=False)

def audit(depth, parent, coupled):
    r, mu, _, angular, _, cap = domain.prior_targets(parent, coupled)
    energy = sum(parent["results"]["contact"]["energies"])
    transport = depth["results"]["transport"]
    c = local.grid(r, mu/local.ZETA, *transport["grid"])
    old_purity = local.weights(transport["occupation"])@local.weights(transport["occupation"])
    floor = budget_floor(c, angular, old_purity, cap)
    require(floor["pure_rH"] > 8.9 and floor["sea_fixed_L_rH"] > cap, "energy gaps")
    params, state = prepare(c, energy, angular)
    row = readings(c, state)
    previous = depth["results"]["domain"]["stationary_inverse"]["old_force_sin2_sin4"][0]
    require(abs(row["sin2_current"]-previous) > .09 and row["weighted_gap_RH"] < -.06,
            "mismatch away from fitted moments")
    pulse = transport["budgets_RH"]["out"]
    dv = kick(c, state, pulse)
    fourth = axial_rate(c, state, dv)
    control = {}
    for n, factor in [(8, 1), (12, -1), (12, 0), (16, 1)]:
        ref = (replace(c, mu=mu*factor) if n == 12 else
               local.grid(r, mu/local.ZETA, n, n*2, n*10+1))
        sample = orbit(ref, params)
        check = readings(ref, sample)
        value = axial_rate(ref, sample, kick(ref, sample, pulse))
        require(abs(value-factor*fourth) < 2.e-14
                and abs(check["position_odd_moment"]-factor*row["position_odd_moment"]) < 1.e-15,
                "axial response controls")
        control[f"levels_{n}_mass_{factor}"] = dict(
            fourth_times_1e12=round(value*1.e12, 5),
            position_times_1e12=round(check["position_odd_moment"]*1.e12, 5),
            energy_rH=round(check["energy_rH"], 10), gap_RH=round(check["axial_gap_RH"], 10))
    require(2.8e-12 < fourth < 2.9e-12 and row["velocity_z"] == 0., "delayed response")
    return dict(pressure_control=pressure_control(c, state, dv),
                budget_with_larger_pulse_rH=round(cap, 10), old_purity=round(old_purity, 10),
                bounds=floor, signed_preparation={k: round(v, 10) for k, v in row.items()
                if k not in ("position_odd_moment", "residual")},
                reference_sin2_current=previous, signed_parameters=params.round(10).tolist(),
                position_times_1e12=round(row["position_odd_moment"]*1.e12, 5),
                fourth_times_1e12=round(fourth*1.e12, 5), controls=control,
                equilibrium_residual_below=1.e-9, changed_reference=True,
                generated_by_parent_geometry=False, recovery_established=False,
                physical_prediction=False)
