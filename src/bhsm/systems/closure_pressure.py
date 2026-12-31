"""Gauss pressure, normalized material reaction and transverse work on the round cap."""
from flint import acb, arb, ctx

from .gap_metric import require


# Rounded trial coefficients for the scalar Gauss variational bound, powers 1..7.
TRIAL = (19044466, -63569512, 161571376, -248274756, 226801558, -112976097, 23642260)


def _density(y, mode, zeta):
    s, c, pi = y.sin(), y.cos(), arb.pi()
    F = 2*(y+s*c)/pi
    L = 1-F*F
    C = 15/(2*pi)
    if mode == "zeta":
        return C*c*L*L
    if mode == "dual":
        # g = Lambda^2 c s D. Divide its derivative by Lambda before squaring.
        D = (44+68*s*s)/100
        dg = (L*(c*c-s*s)-16*F*c**3*s/pi)*D+L*136*s*s*c*c/100
        return c*L*((C*c*L/zeta-dg)**2+9*(L*s*D)**2)
    f, fp, fpp = acb(0), acb(0), acb(0)
    for k, coeff in enumerate(TRIAL, 1):
        a = arb(coeff)/10**7
        f += a*c**k
        fp -= a*k*s*c**(k-1)
        fpp -= a*k*k*c**k
        if k > 1:
            fpp += a*k*(k-1)*c**(k-2)
    if mode == "lower":
        return C*c*c*L*L*f-L*c*(c*c*fp**2+3*f**2)/2
    if mode == "virial":
        return L*(-(c+3*y*s)*c*c*fp**2+3*(c-y*s)*f**2)/2
    if mode == "norm":
        return L*((c+3*y*s)*c*c*fp**2+3*(c+y*s)*f**2)
    Lc = 2*(1+F)*(1/(pi/2-y).sinc()-s)/pi
    r = C*L**2-8*F*c**3*fp/pi+Lc*(c*c*fpp-3*s*c*fp-3*f)
    if mode == "error":
        return pi*r*r/8
    # Weighted dual norm upper bound. r = residual / cos² y.
    r1 = C*Lc*L-8*F*c*c*fp/pi+Lc*(c*fpp-3*s*fp-3*sum(
        arb(a)*c**k/10**7 for k, a in enumerate(TRIAL)))
    return pi*c*r1*r1/4


def bounds():
    """Certified bounds for unit modal charge and kinetic constant."""
    with ctx.workprec(120):
        def integral(key, Z=1):
            return acb.integral(lambda y, analytic: _density(y, key, Z), 0, arb.pi()/2,
                                rel_tol=arb("1e-14"), abs_tol=arb("1e-14")).real
        Z = integral("zeta")
        lo = integral("lower")
        hi = lo+integral("error")
        force = integral("virial")
        err = integral("weighted").sqrt()/arb(".71")
        delta = (arb("4.72")*integral("norm")).sqrt()*err+arb("2.36")*err**2
        Q = integral("dual", Z)
        return lo, hi, force-delta, force+delta, Z, Q


def audit(redistribution, cycle, recovery, restoration, induction, parent, finite):
    old = redistribution["results"]["inverse_current"]
    require(old["field_returns"] and not old["extra_current_supplied_by_parent"]
            and not cycle["results"]["fixed_material"]["full_cycle_proved"]
            and not recovery["results"]["material"]["normal_law_selected"]
            and not restoration["results"]["odd_contact"]["pole_stress_resolved"]
            and not induction["parent_solved"]
            and parent["results"]["antipodal"]["phase_on_both_deficits"] == "pi"
            and not finite["results"]["return"]["pointwise_parent_solved"],
            "opposite-side preparation and open parent required")
    with ctx.workprec(112):
        lo, hi, v0, v1, Z, Q = bounds()
        require(arb(".2989436") < lo < hi < arb(".2989441")
                and arb(".735") < v0/hi and v1/lo < arb(".762"), "dipole energy and thrust")
        require(arb("1.690138") < 6*lo/Z and 6*hi/Z < arb("1.690142")
                and Q < arb("1.572") and 6*lo/(Z*Z*Q) > arb("1.013"), "transverse compliance")
        a = (arb(37).sqrt()-5)/2
        require(arb("4.0827") < 2*a+3 < arb("4.0828"), "fractional tip order")
    return {
        "status": "conditional cap pressure and work test",
        "assumptions": [
            "round reflected caps with identity carrier and single common Maxwell field",
            "first scalar harmonic, probability-weighted charge, electrostatic minimum at launch",
            "transverse comparison at fixed geometry with inverse-length projection and its adjoint",
        ],
        "launch": {
            "K_times_parent_conformal_energy_over_squared_modal_charge_open": ["0.2989436", "0.2989441"],
            "radial_virial_over_cap_energy_open": ["0.735", "0.762"],
            "material_force_exponent_open": ["4.0827", "4.0828"],
            "electrostatic_tip_force_balanced_by_smooth_join": False,
            "independent_normal_inverse_square_supplied": False,
        },
        "if_same_launch_energy": {
            "lambda_times_K_open": ["1.690138", "1.690142"],
            "transverse_magnetic_including_radial_over_intrinsic_above_at_nonzero_amplitude": "1.013",
            "same_nonzero_transverse_return_with_only_projected_source": False,
            "longitudinal_return_excluded_by_transverse_test": False,
        },
        "physical_normalization_selected": False, "moving_parent_solved": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
