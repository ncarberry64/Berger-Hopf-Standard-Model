"""Independent variation of a bare input to the oriented normal carrier.

All values are inverse requirements. No pressure law or effective force is
added to the model. See docs/redistribution_normal.md for the weak argument.
"""
from fractions import Fraction as Q

from flint import acb, arb, ctx

from .cycle_width import _integrand, pressure
from .gap_metric import require


def threshold(m):
    """Reciprocal of the weighted twice-integration bound for G/rho**m."""
    require(m in (3, 4), "tested carrier domains")
    norm_bound = 1/(m-Q(3, 2))-1/(m-Q(1, 2))
    return 1/norm_bound


def _profile(d, r):
    """G_a, dG_a/dy and d²G_a/dy² at original pole distance r."""
    pi = arb.pi()
    c, s = r.sin(), r.cos()  # cos x, sin x in original depth
    F = 1-2*(r-s*c)/pi
    L = 1-F**2
    L1 = -8*F*c**2/pi
    L2 = -32*c**4/pi**2+16*F*s*c/pi
    b, u, v = c*L, c*L1-s*L, c*L2-2*s*L1-c*L
    j = c*c/d+d*s*s
    jp, jpp = 2*(d-1/d)*s*c, 2*(d-1/d)*(c*c-s*s)
    k = (j*15/(2*pi)).sqrt()
    return (k*b, k*(j*u+jp*b/2),
            k*(j*j*v+2*j*jp*u+(jp*jp/4+j*jpp/2)*b))


class Normal:
    """Static inverse pressure and zero-mean probability derivative at one width."""

    def __init__(self, d):
        require(d > 0, "positive tangent dilation")
        self.d = d
        self.zeta = acb.integral(lambda x, analytic: _integrand(x, analytic, d, "radius"),
                                 0, arb.pi()/2).real
        self.W, self.N = pressure(d, self.zeta)

    def at(self, rho, Pi, chi):
        """Evaluate at destination pole distance rho in the open cap."""
        require(0 < rho < arb.pi()/2 and Pi > 0, "interior and positive trace")
        d, s, c = self.d, rho.sin(), rho.cos()
        r = rho+((d-1)*s*c/(c*c+d*s*s)).atan()
        G, G1, G2 = _profile(d, r)
        require(G > 0, "positive interior half-density")
        U = chi*(G2/G+self.N+arb(1)/4)+Pi*(1-1/(s*self.zeta))
        p_kin = chi*(G1*G1-G*G2)

        def thrust(v, analytic):
            sv, cv = v.sin(), v.cos()
            L = 1-(1-2*(v-sv*cv)/arb.pi())**2
            h = (sv**2+(d*cv)**2).sqrt(analytic=analytic)
            return 15/(2*arb.pi())*d*cv*h*L**2

        required = Pi*acb.integral(thrust, 0, r).real/self.zeta
        return dict(G=G, missing_derivative=U, kinetic_pressure=p_kin,
                    required_pressure=required, residual_pressure=required-p_kin)


def audit(cycle, recovery, restoration, induction, parent, finite):
    saved = cycle["results"]["fixed_material"]
    require(not saved["energy_law_derived_from_parent"]
            and not saved["round_pressure"]["direct_radial_scaling_derived_from_parent"]
            and recovery["results"]["material"]["incompatible_for_nonzero_trace"]
            and not restoration["results"]["odd_contact"]["pole_stress_resolved"]
            and not induction["parent_solved"]
            and not parent["results"]["work"]["parent_action_derived"]
            and not finite["results"]["return"]["pointwise_parent_solved"],
            "same independent normal response still open")
    require(threshold(3) == Q(15, 4) and threshold(4) == Q(35, 4)
            and 4*3 > threshold(4), "carrier endpoint comparison")
    with ctx.workprec(128):
        launch = Normal(arb(1))
        kinetic = launch.W/(2*(launch.N+arb(1)/4))
        full = launch.W/(2*launch.N)
        require(arb(".02845743") < kinetic < arb(".02845744")
                and arb(".03179712") < full < arb(".03179713"), "distinct pressure projections")
        # Even the ratio making the integrated kinetic pressure exact
        # leaves opposite signs in the residual. No tip ratio is imposed.
        require(launch.at(arb(".01"), 1, kinetic)["residual_pressure"] < 0
                and launch.at(arb("1.56"), 1, kinetic)["residual_pressure"] > 0,
                "local pressure cannot follow from a mean fit")
    return {
        "status": "conditional obstruction and inverse force requirement",
        "assumptions": [
            "independent bare variation at fixed label, normalized cubic carrier applied once",
            "oriented even cap, H(log zeta, N) with positive angular derivative",
            "static radial pressure comparison with zero tip traction and no momentum rate",
        ],
        "nonzero_stationary_state_with_only_these_two_readings": False,
        "necessary_supremum_of_abs_rho_squared_G_second_over_G_on_every_tip_exceeds": {
            "bare_L2": "15/4", "oriented_bare_H1_zero_trace": "35/4",
            "assumes": "G''=QG, Q locally integrable on the open cap, ratio interpreted as Q",
        },
        "finite_push": {
            "missing_probability_derivative_mod_constant": "chi G''/G - Pi sec(y)/zeta",
            "singular_part": "12 chi/rho^2 - Pi/(zeta rho)",
            "kinetic_pressure_integral": "2 chi (N + 1/4)",
            "required_pressure_integral": "Pi W",
            "release_chi_over_Pi_if_only_integrated_kinetic_open": ["0.02845743", "0.02845744"],
            "release_chi_over_Pi_if_whole_cost_scales_open": ["0.03179712", "0.03179713"],
        },
        "added_potential_selected": False, "actual_metric_pressure_derived": False,
        "time_dependent_parent_solved": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
