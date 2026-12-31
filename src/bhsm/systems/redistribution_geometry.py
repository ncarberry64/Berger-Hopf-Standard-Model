"""Cycle pressure requirements for the fixed-material angular probe.

Only the inverse-length projection and conditional inverse-square cost
are tested. The full lapse and shear work identities are in the companion
note. No parent geometry or response law is selected.
"""
from flint import acb, arb, ctx

from .cycle_width import _integrand, _normal_coefficients
from .gap_metric import require


class Projection:
    """Moments of the saved finite push at log width a (possibly a ball)."""

    def __init__(self, a, tolerance="1e-13"):
        self.d, self.tol = a.exp(), arb(tolerance)
        u, pi = self.d**2, arb.pi()
        left, right = _normal_coefficients(pi)
        N = arb(3)/4+25/pi**2-2695/(24*pi**4)+left*(1/u-1)+right*(u-1)
        D = 2*(right*u-left/u)
        self.J = self.integral("normal")
        require(self.J < 0 and N > 0, "normal cost and regularity moment")
        self.K = -2*N/self.J
        self.dK = -(2*D+self.K*self.integral("normal_rate"))/self.J

    def integral(self, mode, power=0, *, q=0, shear=0, rate=False):
        """Integrate in the original depth, after cancellation at the pole."""
        def source(x, analytic):
            def base(name):
                return _integrand(x, analytic, self.d, name)
            raw = base(mode)
            if mode in ("normal", "normal_rate"):
                return raw
            c2, s2 = x.cos()**2, (self.d*x.sin())**2
            t, v = c2/(c2+s2), s2/(c2+s2)  # cos² y, sin² y
            if mode == "radius" or power:
                return raw*t**power*(-q*t).exp()
            z = q*t
            f = (-z).exp()*(1+2*z)
            if mode == "transfer":
                f -= 2*shear*t
            if not rate:
                return raw*f
            df = -2*z*v*(-z).exp()*(1-2*z)
            if mode == "transfer":
                df += 4*shear*t*v
                dr = (1+v)*raw+base("width")
            else:
                dr = base("tip_rate")
            return dr*f+raw*df
        return acb.integral(source, 0, arb.pi()/2, abs_tol=self.tol, rel_tol=self.tol).real

    def deficit(self, q=0, *, shear=0, rate=False):
        """Unnormalized deficit or its a derivative. The two probes are separate."""
        A = self.integral("tip", q=q)
        if not rate:
            return self.integral("transfer", q=q, shear=shear)-self.K*A
        return (self.integral("transfer", q=q, shear=shear, rate=True)
                -self.dK*A-self.K*self.integral("tip", q=q, rate=True))

    def fixed_ruler(self):
        """Angular direction t-c t² preserving zeta and N to first order."""
        c = self.integral("radius", 1)/self.integral("radius", 2)
        slope = (3*c*self.integral("tip", 2)-self.integral("tip", 1))
        return c, slope/(self.J*self.integral("radius"))


def _certify():
    q = arb("-.3612975", ".0000005")
    shear = arb(".0261984")
    for i in range(48):
        # log widths [-(i+1)/240,-i/240]
        row = Projection(arb(-2*i-1, 1)/480, "1e-6")
        require(0 < row.K < 1 and row.deficit(q, rate=True) > arb(".004"),
                "taper threshold is controlled by narrowest width")
        require(row.deficit(shear=shear, rate=True) > arb(".01"),
                "shear threshold is controlled by narrowest width")
        require(row.fixed_ruler()[1] < arb("-.014"), "missing angular variation")
    narrow = Projection(arb("-.2"))
    require(narrow.deficit(arb("-.361298")) < 0 < narrow.deficit(arb("-.361297"))
            and narrow.deficit(shear=shear) > 0
            and arb("-.361297").exp() < arb(".697"), "narrow end")
    start = Projection(arb(0))
    gain = (arb(".361297")*arb(".893")).exp()
    require(start.integral("width") < arb(".107")*start.integral("radius")
            and gain > arb("1.3807") and arb("1.022")*129/(128*gain) < arb(".746")
            and arb(".00044")*(1-arb(".746")) > arb(".00011"), "homogeneous mass contribution")
    require(start.deficit(arb("-.524898")) < 0 < start.deficit(arb("-.524897")),
            "release threshold")
    c, slope = start.fixed_ruler()
    require(arb("1.09606060") < c < arb("1.09606061")
            and arb("-.02377378") < slope < arb("-.02377377"), "fixed ruler at release")


def audit(cycle, recovery, restoration, induction, parent, finite):
    saved = cycle["results"]["fixed_material"]
    require(saved["log_width_interval"] == ["-0.2", "0"]
            and saved["inverse_zeta_ratio_below_on_log_width_interval"] == "1.022"
            and induction["mu0"] == finite["results"]["screened"]["mu0"]
            and arb(induction["mu0"]) > arb(".00044")
            and not saved["round_pressure"]["periodic_momentum_from_these_terms_alone"]
            and parent["results"]["work"]["angular_weight"] == "cos(x)^2"
            and not recovery["results"]["material"]["normal_law_selected"]
            and not restoration["results"]["odd_contact"]["pole_stress_resolved"]
            and not induction["parent_solved"]
            and not finite["results"]["return"]["pointwise_parent_solved"],
            "fixed material projection and open parent response required")
    with ctx.workprec(112):
        _certify()
    return {
        "status": "conditional constraints on separate angular deformations",
        "assumptions": [
            "fixed identity material, normalized inverse angular radius, log width in [-0.2,0]",
            "regular leading pressure, whole normal cost scaling inversely with radial length squared",
            "unit lapse and spatially uniform radial scale for numerical bounds",
            "returning radial momentum, zero tip traction, positive angular trace, no other thrust",
        ],
        "common_angular_taper": {
            "radius_over_parent": "cos(y) exp(q cos(y)^2)",
            "q_at_most": "0.5",
            "zero_at_release_q_open": ["-0.524898", "-0.524897"],
            "zero_at_log_width_minus_point_two_q_open": ["-0.361298", "-0.361297"],
            "necessary_minimum_median_radius_over_parent_below": "0.697",
            "homogeneous_projection": {
                "assumes": "round release, parent relative excursion at most 1/128, fixed local mass",
                "effective_angular_radius_over_release_below_somewhere": "0.746",
                "absolute_dimensionless_mass_shift_above_somewhere": "0.00011",
                "total_operator_or_winding_conclusion": False,
            },
        },
        "shear_only": {
            "assumes": "unchanged round trace, tip ratio and integrated radial stress",
            "shape_log_axial_over_transverse": "s cos(y)^2",
            "required_supremum_of_minus_s_times_two_thirds_axial_minus_transverse_over_trace_above":
                "0.0261984",
        },
        "fixed_ruler_and_normal_cost": {
            "direction": "t-c t^2 with t=cos(y)^2 and c=<t>/<t^2> in the angular measure",
            "c_at_release_open": ["1.09606060", "1.09606061"],
            "tip_ratio_derivative_at_release_open": ["-0.02377378", "-0.02377377"],
            "tip_ratio_derivative_below": "-0.014",
            "two_scalar_energy_sufficient_in_open_angular_neighborhood": False,
        },
        "parent_geometry_selected": False, "cycle_solved": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
