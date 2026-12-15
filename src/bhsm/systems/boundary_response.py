"""Recover a finite scalar Weyl map and its first two response derivatives.

The three data are zero load, one known positive load and opposite chirality
at zero load. Calculations are exact on the supplied decimal records. The
records themselves are numerical approximations, not validated enclosures.
"""
from dataclasses import dataclass
from fractions import Fraction as Q
import json

from .phase_bounds import box, val


@dataclass(frozen=True)
class Jet:
    """Scalar value, derivative and second derivative along one common profile."""
    x: Q
    u: Q = Q(0)
    uu: Q = Q(0)

    def __post_init__(self):
        for field in ("x", "u", "uu"):
            object.__setattr__(self, field, val(getattr(self, field)))

    def __add__(self, y):
        return Jet(self.x+y.x, self.u+y.u, self.uu+y.uu)

    def __sub__(self, y):
        return Jet(self.x-y.x, self.u-y.u, self.uu-y.uu)

    def __mul__(self, y):
        return Jet(self.x*y.x, self.u*y.x+self.x*y.u,
                   self.uu*y.x+2*self.u*y.u+self.x*y.uu)

    def __truediv__(self, y):
        if not y.x:
            raise ValueError("singular response coordinate")
        x = self.x/y.x
        u = (self.u-x*y.u)/y.x
        return Jet(x, u, (self.uu-2*u*y.u-x*y.uu)/y.x)

    def reflected(self):
        return Jet(self.x, -self.u, self.uu)


@dataclass(frozen=True)
class Boundary:
    """M = m + (D-m) h L/(1+h L) on the fixed profile, geometry and z."""
    m: Jet
    D: Jet
    h: Jet

    @classmethod
    def reconstruct(cls, zero, positive, load, opposite_zero, minus_z):
        t = val(minus_z)
        load = val(load)
        if t <= 0 or load <= 0 or opposite_zero.x <= 0:
            raise ValueError("negative spectral probe and positive reference required")
        limit = Jet(t) / opposite_zero.reflected()
        if not 0 < zero.x < positive.x < limit.x:
            raise ValueError("incompatible orientation or singular terminal chart")
        h = (positive-zero) / (Jet(load)*(limit-positive))
        return cls(zero, limit, h)

    def forward(self, load):
        if load.x < 0:
            raise ValueError("negative load outside the declared domain")
        w = self.h*load
        return self.m + (self.D-self.m)*w/(Jet(1)+w)

    def backward(self, birth):
        if not self.m.x <= birth.x < self.D.x:
            raise ValueError("no nonnegative finite terminal value")
        return (birth-self.m)/(self.h*(self.D-birth))

    def load_derivatives(self, load):
        """Return M_L, M_HL, M_LL at fixed finite load."""
        if val(load) < 0:
            raise ValueError("negative load")
        denom = Jet(1)+self.h*Jet(load)
        slope = (self.D-self.m)*self.h/(denom*denom)
        return slope.x, slope.u, -2*slope.x*self.h.x/denom.x


def _jet(record, keys):
    return Jet(*(record[key+"_decimal"] for key in keys))


def _relative(x, y):
    return abs(x-y)/abs(y) if y else abs(x-y)


def _display(q):
    return box(q).decimal(32)


def audit(root, baseline):
    """Use archived data only. No segment solve, endpoint fit or physical load."""
    base = root / "artifacts/action_extension"
    report = json.loads((base / "BHSM_AE4_CURRENT_C2_TERMINAL_HS_JET_TRANSPORT.json").read_bytes())
    pairs = json.loads((base / "BHSM_AE4_CURRENT_C2_FACTORIZED_HS_CALDERON.json").read_bytes())
    for source in (report, pairs):
        domain = source["operator_domain"]
        if (source["validation_passed"] is not True or source["action_version"] != baseline["action"]
                or domain["source"] != "UNIT_COMMUTING_LR_HS_SUPERPOTENTIAL_SHIFT"
                or domain["segment_count"] != 1222 or domain["background"] !=
                "RESET_GENERATED_CURRENT_C2_PROOF_CENTER_FAMILY"):
            raise ValueError("incompatible common boundary problem")

    # Independent zero/Dirichlet tests at other frequencies, never mixed into z=-1.
    checks = []
    for probe in pairs["negative_axis_HS_Calderon_rows"]:
        ends = probe["channels"]
        for sign, other in (("plus", "minus"), ("minus", "plus")):
            k = "product_Dirac_lambda1_5_chirality_"
            r = ends[k+sign]["endpoint_domain_rows"]["Dirichlet_limit"]
            opposite = ends[k+other]["endpoint_domain_rows"]["zero_tail_load"]
            names = ("Weyl_birth_value", "D_H_Weyl_birth", "D2_H_Weyl_birth")
            if r["spectral_parameter"] != opposite["spectral_parameter"]:
                raise ValueError("incompatible spectral variables")
            z = Q(str(r["spectral_parameter"]))
            expected = Jet(-z)/_jet(opposite, names).reflected()
            actual = _jet(r, names)
            checks.extend(_relative(getattr(actual, k), getattr(expected, k)) for k in ("x", "u", "uu"))
    # The archived differentiated data lose digits by order. Report the
    # observed discrepancies below rather than assuming 60 accurate digits.
    tolerance = ("1e-55", "1e-38", "1e-15")
    if len(checks) != 18 or any(max(checks[i::3]) >= Q(t) for i, t in enumerate(tolerance)):
        raise ArithmeticError("opposite-chirality transfer mismatch")

    records = report["negative_axis_terminal_HS_jet_transport_rows"]
    zero = "zero_reference_load"
    upper = "broad_AE2_child_load_upper_reference"
    keys = ("birth_value", "first_local_coefficient_a", "second_local_coefficient_b")
    outputs = {}
    errors = []
    channels = {}
    controls = {}
    for sign, other in (("plus", "minus"), ("minus", "plus")):
        channel = "chirality_"+sign
        rows = records[channel]
        for label in (zero, upper):
            row = rows[label]
            if (row["spectral_parameter"] != -1 or row["segment_count"] != 1222
                    or row["chirality"] != (1 if sign == "plus" else -1)
                    or row["second_local_coefficient_b_decimal"] !=
                    baseline["event"]["fixed_load_reference_second_derivatives"][channel+"/"+label]):
                raise ValueError("fixed-core coefficient scope mismatch")
        # The source generator passed a binary64 load to mp.mpf at default precision.
        # The decimal rendering alone would lose the exact value of that input.
        load = Q.from_float(rows[upper]["terminal_nonnegative_load"])
        if rows[zero]["terminal_nonnegative_load"] != 0:
            raise ValueError("missing zero-load reference")
        response = Boundary.reconstruct(_jet(rows[zero], keys), _jet(rows[upper], keys),
                                        load, _jet(records["chirality_"+other][zero], keys), 1)
        for label, x in ((zero, 0), (upper, load)):
            held_out = ("terminal_first_jet_sensitivity_s", "mixed_terminal_first_coefficient_c",
                        "terminal_first_jet_quadratic_coefficient_q")
            for actual, name in zip(response.load_derivatives(x), held_out, strict=True):
                errors.append(_relative(actual, Q(rows[label][name+"_decimal"])))
        low = response.load_derivatives(load)[0]
        high = response.load_derivatives(0)[0]
        if not 0 < low < high or max(abs(low-1), abs(high-1)) >= Q("1.2e-19"):
            raise ArithmeticError("lost continuous load sensitivity")
        example = Jet(load/2, 1, -1)
        returned = response.forward(example)
        channels[sign] = response
        controls[sign] = returned
        if response.backward(returned) != example:
            raise ArithmeticError("inconsistent second derivative recovery")
        outputs[sign] = dict(load_interval=["0", str(load)],
                             slope_range_on_recorded_map=[_display(low)[0], _display(high)[1]],
                             load_at_half_response_span=_display(1/response.h.x),
                             control_midpoint_dynamic_jet=[_display(q) for q in
                                                          (returned.x, returned.u, returned.uu)])
    if len(errors) != 12 or max(errors) >= Q("1e-30"):
        raise ArithmeticError("independent coefficient check failed")
    # A *hypothesis* about identical terminal jets implies three cross-channel checks.
    # Altering just the second derivative at the second channel evades the first two.
    other_return = channels["minus"].forward(channels["plus"].backward(controls["plus"]))
    changed = channels["minus"].forward(Jet(load/2, 1, 0))
    delta = changed - other_return
    if (other_return != controls["minus"] or (delta.x, delta.u) != (0, 0)
            or delta.uu != channels["minus"].load_derivatives(load/2)[0]):
        raise ArithmeticError("shared-load control lost")
    return dict(scope="fixed scalar proof-center core, unit shift, z=-1, rounded inputs",
                cross_chirality_control={"common_load_predicts_three_leaves": True,
                    "change_if_only_minus_load_second_derivative_increases_by_one": [
                        "0", "0", _display(delta.uu)],
                    "physical_equality_of_terminal_loads": None},
                reciprocity_checks_at_three_separate_probes=len(checks),
                max_relative_discrepancy_by_derivative_order=[
                    box(max(checks[i::3])).decimal(65)[1] for i in range(3)],
                unused_derivative_checks=len(errors), derivative_relative_tolerance="1e-30",
                max_unused_derivative_relative_discrepancy=box(max(errors)).decimal(65)[1],
                channels=outputs, control_terminal_derivatives=["1", "-1"],
                physical_terminal_load=None, physical_history_hessian=None)
