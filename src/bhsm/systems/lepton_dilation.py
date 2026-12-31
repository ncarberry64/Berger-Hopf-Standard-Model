"""Test a single dilation coordinate for the linked modes with an applied curl field."""
from math import pi

import numpy as np
from scipy.optimize import brentq
from scipy.linalg import expm

from .gap_metric import require
from .lepton_optical import row, stationary
from .lepton_pressure import value
from .sm_surface_response import feedback


def equilibrium(electron, mass, order, field=0., renewal=True):
    """Solve the force equation at fixed applied field, including the probe work."""
    def evaluate(r):
        x, b = mass*r, field*r*r/2
        fields = stationary(electron, x, order=order, probe=b)[-1]
        load = fields["energy"]-x*fields["scalar"]+2*b*fields["current"]
        c = r if renewal else 1.
        return 4*pi*r**3*(2+r)-c-load, fields

    radius = brentq(lambda r: evaluate(r)[0], .4, 1., xtol=1.e-14)
    error, fields = evaluate(radius)
    require(abs(error) < 1.e-10, "root of spatial force")
    return radius, fields


def remaining(a, k, c, f):
    """Unit radius perturbation, no initial speed or supply change, time in units of R."""
    op = np.array([[0., 1., 0.], [-k/a, 0., c/a], [f/c, 0., -1.]])
    # Remove the time-dependent sign of the radius by measuring the decay functional.
    y, v, z = expm(400*op)[:, 0]
    ratio = (v*v+(k-f)/a*y*y+(c*c/(a*f)*(z-y*f/c)**2 if f else 0.))/(k/a)
    require(0 <= ratio < .01 if f else abs(ratio-1) < 1.e-10, "radial impulse check")
    return ratio


def branch(electron, mass, order, renewal):
    """Adiabatic projection only. Test the resolved spatial mode inside the load law."""
    r, fields = equilibrium(electron, mass, order, renewal=renewal)
    x = mass*r
    st = row(electron, x, order)
    a, p = 4*pi*r**3, 4*pi*r**4
    c, f = (r, r) if renewal else (1., 0.)
    h = -st["d_work_d_log_radius"]
    k = 6*a+4*p+h
    q = st["current"]+x*st["dJ_dx"]
    # Log radius per unit B, with b=B R^2/2.
    shift = r*r*q/(2*(k-f))
    direct = r**3*st["dJ_db"]/4
    recoil = r**3*q*q/(4*(k-f))
    j = fields["current"]
    require(k > f and h > 0 and q > 0 and direct < 0 < direct+recoil,
            "restoring response and opposite slopes")
    roots = feedback(k/a, c/a, 1., 1. if renewal else 0.)
    require(roots["stable"] == renewal, "renewal radial stability")
    limit = -q*q/st["dJ_db"]
    ceiling = 4*(c+st["pressure_work"])+h
    require(k-f < ceiling < limit, "positive slope for all restoring load splits at this state")
    return dict(radius=r, x=x, current=j, contrast=st["contrast"], moment=r*j/2,
                force_derivative=k-f, force_ceiling=ceiling, sign_threshold=limit,
                radial_functional_at_400=remaining(a, k, c, f),
                energy=fields["energy"]/r, pressure_work=st["pressure_work"],
                contained=(a+c+fields["energy"])/r, frozen_stiffness=k/a,
                relaxed_stiffness=(k-f)/a, d_log_R_d_B=shift,
                d_current_d_B_fixed=r*r*st["dJ_db"]/2,
                d_current_d_B_moving=r*r*st["dJ_db"]/2+shift*x*st["dJ_dx"],
                d_moment_d_B_fixed=direct, d_moment_d_B_radius=recoil,
                d_moment_d_B_moving=direct+recoil,
                spectral_abscissa=roots["largest_real_part"] if renewal else 0.)


def variation(electron, mass, renewal, trial):
    """Resolve the field and radius again on both sides of zero applied field."""
    def minus_current(r, b):
        # J-2 is much smaller than J. Project directly onto the negative eigenspace.
        a, col, _, _ = stationary(electron, mass*r, order=12, probe=b*r*r/2)
        wave = col.reshape(2, -1)
        return -4*(wave[0, a.order+1:]@wave[0, a.order+1:]
                   +wave[1, :a.order+1]@wave[1, :a.order+1])
    def measures(b):
        r, s = equilibrium(electron, mass, 12, field=b, renewal=renewal)
        return r, r*s["current"]/2, minus_current(r, b), minus_current(trial["radius"], b)
    step = .001
    left, lo, hi, right = (measures(i*step) for i in (-2, -1, 1, 2))
    for i, ref in enumerate((trial["radius"]*trial["d_log_R_d_B"],
                             trial["d_moment_d_B_moving"], trial["d_current_d_B_moving"],
                             trial["d_current_d_B_fixed"])):
        slope = ((left[i]-right[i])+8*(hi[i]-lo[i]))/(12*step)
        require(abs(slope-ref) < (1.e-9 if i < 2 else 1.e-5*abs(ref)),
                "moving field and pressure derivative")


def run(electron, masses, renewal):
    """Hold all mechanical coefficients fixed when switching internal slots."""
    rows = {}
    for family, mass in masses.items():
        coarse, fine = (branch(electron, mass, n, renewal) for n in (12, 20))
        variation(electron, mass, renewal, coarse)
        require(all(abs(coarse[k]-fine[k]) < 1.e-10*max(1., abs(fine[k])) for k in fine)
                and abs(coarse["d_current_d_B_fixed"]/fine["d_current_d_B_fixed"]-1) < 1.e-7,
                "resolved dilation")
        rows[family] = {k: float(f"{v:.9g}") for k, v in fine.items()}
    mu, e = rows["mu"], rows["e"]
    ratios = {k: value(mu[k]/e[k]) for k in
              ("radius", "contained", "moment", "d_moment_d_B_fixed",
               "d_moment_d_B_moving", "d_current_d_B_moving")}
    return dict(cases=rows, mu_over_e=ratios, radial_damping=renewal)


def audit(electron, muon):
    """Comparison only. Radius normalization uses the tau parameter as the mass unit."""
    f = muon["family"]
    masses = dict(e=float(f["e_tau"]), mu=float(f["mu_tau"]), tau=1.)
    return dict(status="conditional one-coordinate motion with linked currents",
                assumptions=["linked optical length varied as a single dilation coordinate",
                             "one tension and one exterior pressure in tau units",
                             "additional neutral supply C=1 or C*=R with rate one",
                             "readjusted matter and Maxwell fields at fixed B, b=B R^2/2",
                             "interface inertia only, other modes constrained"],
                fixed_amount=run(electron, masses, False),
                linear_renewal=run(electron, masses, True),
                absolute_moment_slope_and_radius_slope_check_below=1.e-9,
                relative_current_slope_check_below=1.e-5,
                physical_prediction=False, actual_moving_surface_derived=False,
                empirical_reference=None, relative_error=None)
