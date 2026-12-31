"""Charge and current across finite parent excursions. See docs/closure_motion.md."""
from fractions import Fraction as Q

from flint import acb, arb, ctx

from .closure_response import WMIN, WMAX, MU, LAMBDA, K, constants
from .gap_metric import require
from .redistribution_contraction import exp_upper


def angular_moments(q):
    """Electric and magnetic kinetic integrals and their logarithmic slopes."""
    pi = arb.pi()

    def integrand(y, magnetic, moment):
        s, c = y.sin(), y.cos()
        F = 2*(y+s*c)/pi
        # Lambda / cos(y) expressed without the endpoint zero in the denominator.
        l_over_c = 2*(1+F)*(1/(pi/2-y).sinc()-s)/pi
        t = c*c
        w = l_over_c*(-q*t).exp() if magnetic else c*(1-F*F)*(q*t).exp()
        return t*w if moment else w

    def integral(magnetic, moment):
        return acb.integral(lambda y, analytic: integrand(y, magnetic, moment),
                            0, pi/2, abs_tol=arb("1e-18"), rel_tol=arb("1e-18")).real

    E, B = integral(False, False), integral(True, False)
    return E, B, integral(False, True)/E, integral(True, True)/B


def kinetic_projection():
    """All widths and tapers in the joint cycle, including the launch mismatch."""
    with ctx.workprec(112):
        E, B, e0, b0 = angular_moments(arb(0))
        _, _, e1, b1 = angular_moments(arb("-.55"))
        zeta = 512*(43264-3675*arb.pi()**2)/(11025*arb.pi()**5)
        require(arb("1.16986") < B/(E*zeta**2) < arb("1.16987"),
                "electric and magnetic kinetic weights differ")
        require(arb(".818") < e1 < e0 < arb(".839") and
                arb(".758") < b0 < b1 < arb(".790"), "depth weights")
    # The common ruler t-average exceeds .893 and is at most one.
    require(Q(127, 128)**6/Q("1.022") > Q(".93")
            and Q(129, 128)**6*exp_upper(Q(".182")*Q(".55")) < Q("1.17"),
            "electric factor on tapered caps")
    down = 3*Q(".032")+Q(".107")*Q(".4")+Q(".212")*Q(".55")
    require(exp_upper(down) < Q("1.30"), "electric and magnetic energy growth")


def radius_transfer():
    """Connect the existing taper and the radial/fiber scaling comparison."""
    v = Q(".032")
    require((Q(127, 128))**6 > Q(".94") and (Q(129, 128))**6 < Q("1.06")
            and exp_upper(3*v) < Q("1.11"), "sixth power during a closed excursion")
    # Independent angular deformation. Allow noncoincident extrema.
    require(Q(127, 128)/exp_upper(Q(".55")) > Q(".57")
            and Q(129, 128)*Q("1.022") < Q("1.033")
            and v+Q(".4")*Q(".107")+Q("1.10") < Q("1.175"), "angular radius envelope")


def response(*, deep, two_weights=False):
    """Simultaneous unit-time comparison. All bounds refer to the same branch."""
    constants()
    if two_weights:
        require(deep, "nonuniform projected coefficients belong to the taper test")
        rmin, zmin, zmax, growth, drop = map(Q, (".57", ".93", "1.17", "3.25", "1.30"))
        leg, pot, radial = map(Q, (".05", ".0075", ".0005"))
        tv, low, high, rms = Q("1.175"), 28, 59, Q(".016")
    elif deep:
        rmin, zmin, zmax, growth, drop = map(Q, (".57", ".94", "1.06", "3.33", "1.11"))
        leg, pot, radial = map(Q, (".05", ".0065", ".00037"))
        tv, low, high, rms = Q("1.2"), 29, 59, Q(".013")
    else:
        rmin, zmin, zmax, growth, drop = map(Q, (".967", ".5", "2", "1.088", "2"))
        leg, pot, radial = map(Q, (".10", ".005", ".000024"))
        tv, low, high, rms = Q(".08"), 36, 81, Q(".032")
    rmax = Q("1.033")
    require(exp_upper(tv) < growth and Q(".01349")*WMIN*rmin**2/(4*zmax) > low**2
            and K*WMAX*rmax**2/(4*zmin) < high**2, "joint neutral mass")
    require(12*(Q("2.26")+leg)**2 < 67, "bilinear estimate")
    diff = (20+12*leg)*leg
    scalar = growth**2*(3*pot**2*(1+3*radial)/4+67*MU/(WMIN*rmin)
                        +Q(9, 2)*radial**2*(1+radial))
    loss = 3*high*(2*radial+3*radial**2)+18*radial/(1-3*radial)
    matter = K*(1+Q(3, 8)*diff)/zmin
    torque = K*MU*rmax*67/(2*low*zmin*(1-3*radial))
    initial = Q(".0045")+56*4/WMIN
    require(0 < loss < 1, "nonlinear neutral growth")
    joint = growth*drop*(initial+matter+torque)/(1-loss)
    require(Q("1.415")*joint/low < pot and scalar < radial, "neutral and scalar bounds")
    photon = drop*(Q(".0084")/2+LAMBDA*(8+diff)/(6*zmin))
    action = photon+MU*(1-rmin+rmax*radial)+Q(3, 8)*pot
    require((Q("2.5")+3*leg)*action < leg and action < rms, "leg error bootstrap")
    # At time one use exact free moments and unitarity for the RMS error.
    require(Q(1, 2)+Q(1, 24)-Q(1, 720)+Q(1, 40320)+MU**2/4 < Q(".540303")
            and (1-2*MU**2)*(1-Q(1, 6)+Q(1, 120)-Q(1, 5040)-MU**2/4)
            > Q(".8414"), "free first harmonics")
    dmax = Q(".540303")+4*(rms+rms**2)
    jmax = -Q(".8414")+4*(Q("1.734")*rms+rms**2)/3
    dlimit, jlimit = (Q(".593"), Q("-.811")) if deep else (Q(".673"), Q("-.766"))
    if two_weights:
        dlimit, jlimit = Q(".606"), Q("-.804")
    require(dmax < dlimit and jmax < jlimit, "endpoint separation")
    return {
        "radius_closed": [str(rmin), str(rmax)], "log_radius_variation_at_most": str(tv),
        "electric_weight_closed": [str(zmin), str(zmax)],
        "wave_growth_factor_at_most": str(drop),
        "spatial_leg_error_below": str(leg), "neutral_potentials_below": str(pot),
        "radial_modulus_error_below": str(radial), "integrated_forcing_below": str(rms),
        "signed_dipole_at_one_below": str(dlimit), "current_moment_at_one_below": str(jlimit),
        "charge_pattern_returns": False, "winding_decided_by_this_bound": False,
    }


def audit(redistribution, cycle, recovery, restoration, induction, parent, finite):
    old = redistribution["results"]["joint_projection"]
    require(old["taper_interval"] == ["-0.55", "0"]
            and old["log_width_interval"] == ["-0.2", "0"]
            and Q(old["total_variation_maxima"]["log_parent_radius"]) == Q(".032")
            and cycle["results"]["fixed_material"]["inverse_zeta_ratio_below_on_log_width_interval"]
            == "1.022" and recovery["results"]["finite_time"]["margin"]["relative_degree"] == -1
            and restoration["results"]["weights"]["weight_parameter"] == "s = 2 p_low - 1"
            and induction["mu0"] == finite["results"]["screened"]["mu0"]
            and Q(".00044") < Q(induction["mu0"]) < MU
            and parent["results"]["antipodal"]["net_electric_charge"] == 0, "same motion and source")
    radius_transfer()
    kinetic_projection()
    return {
        "scope": "unit conformal period of the local variable-weight comparison",
        "assumptions": ["fixed launch, same two neutral directions with weights 6z and 10z",
                        "round angular projection, full spatial fields, no additional free carriers",
                        "positive differentiable coefficients, r and z start and end at one"],
        "abs_s_at_most": "mu0/30", "taper_and_radial_scaling": response(deep=True),
        "moderate_radius_and_variable_weight": response(deep=False),
        "depth_constant_angular_potential": {
            "scope": "one retained depth profile, not the full radial Gauss solution",
            "assumes": "frozen material weight, K_F5 proportional to R_parent^5, electric launch normalized",
            "magnetic_over_electric_at_launch_open": ["1.16986", "1.16987"],
            "actual_radial_mode_selected": False,
            "evolution": response(deep=True, two_weights=True),
        },
        "radial_scaling_test": "z=(R_parent/R_parent_initial)^6, other dimensionless factors held",
        "parent_law_selected": False, "full_recovery": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
