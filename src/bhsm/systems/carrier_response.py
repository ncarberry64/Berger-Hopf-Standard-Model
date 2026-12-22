"""Pair the two archived affine first variations. All arithmetic uses printed decimals."""
from fractions import Fraction as Q

from .phase_bounds import box, check

PREFIX = "artifacts/action_extension/BHSM_AE4_CURRENT_C2_AFFINE72_"
GAUGE = PREFIX + "GAUGE_CALDERON_FIRST_JET.json"
PARTICLE = PREFIX + "PARTICLE_FIBER_CALDERON.json"
ACTION = "BHSM-AE-4.0.0"


def dot(a, b):
    return sum(x*y for x, y in zip(a, b, strict=True))


def combine(a, b, scale):
    return tuple(x + scale*y for x, y in zip(a, b, strict=True))


def transverse(row, normal):
    check(dot(normal, normal) > 0, "vanishing normal")
    return combine(row, normal, -dot(row, normal)/dot(normal, normal))


def norm(a):
    return box(dot(a, a)).sqrt().decimal(22)


def rows(records, suffix):
    result = [tuple(Q(str(x)) for x in record["D_parameter_Weyl" + suffix])
              for record in records]
    check(all(len(row) == 72 for row in result), "direction count")
    return result


def channels(gauge, particle, gauge_hash):
    for obj in (gauge, particle):
        check(obj["validation_passed"] is True and obj["action_version"] == ACTION
              and obj["carrier"]["nonlinear_exact_family_authority"] is False
              and obj["carrier"]["base_path"] == "ACCEPTED_CANONICAL_STOP_CENTER_PROPER_TIME_PATH",
              "changed authority, carrier or action")
    check(particle["inputs"][GAUGE].lower() == gauge_hash, "unpaired gauge calculation")
    common = gauge["inputs"].keys() & particle["inputs"].keys()
    check(len(common) == 10 and all(gauge["inputs"][key] == particle["inputs"][key]
                                   for key in common), "different shared inputs")
    attachment = particle["particle_fiber_Calderon_attachment"]
    fibers = attachment["attached_particle_fibers"]
    check(attachment["carrier_response_is_family_central_before_existing_internal_operators"]
          and attachment["physical_mass_operator_derived"] is False and len(fibers) == 9
          and {(f["sector"], f["slot"]) for f in fibers}
          == {(s, j) for s in ("charged_lepton", "up", "down") for j in range(3)}
          and all(f["carrier_response_key"] == "COMMON_LOWEST_SPATIAL_PRODUCT_DIRAC_BLOCK"
                  and f["family_projector_reused"] and not f["internal_mode_relabelled_as_spatial_mode"]
                  for f in fibers), "changed family attachment")
    g = gauge["gauge_BRST_first_jet"]["coexact"]
    chiral = attachment["chiral_carrier_responses"]
    p, m = chiral["plus"], chiral["minus"]
    for record in (g, p, m):
        check(record["action_version"] == ACTION and record["node_count"] == 371
              and record["segment_count"] == 370 and record["parameter_count"] == 72
              and record["proper_duration"] == gauge["proper_time_pullback"]["proper_duration"]
              and Q(str(record["proper_duration"])) > 0 and Q(str(record["spectral_parameter"])) == -1
              and record["terminal_domain"] == "CANONICAL_STOP_FRIEDRICHS_FORM_CLOSURE"
              and not record["terminal_load_or_jet_inserted"], "channel mismatch")
    check(Q(str(g["unit_potential_coefficient"])) == 4, "coexact potential")
    for sign, record in ((1, p), (-1, m)):
        check(record["chirality"] == sign and record["spatial_dirac_level_n"] == 0
              and Q(str(record["unit_radius_dirac_eigenvalue_mu_n"])) == Q(3, 2),
              "particle channel")
    return g, p, m


def project(records, timing, ratio):
    """Return an unscaled witness and its support on the restricted unit sphere."""
    g, p, m = (transverse(row, timing) for row in records)
    even = tuple(x/2 for x in combine(p, m, 1))
    odd = tuple(x/2 for x in combine(p, m, -1))
    error = combine(even, g, -ratio)
    witness = transverse(odd, g)
    check(dot(even, even) > 0 and dot(witness, witness) > 0, "lost response")
    check(dot(witness, timing) == dot(witness, records[0]) == 0
          and dot(odd, witness) == dot(witness, witness), "invalid witness")
    return witness, {
        "gauge_norm": norm(g), "even_norm": norm(even), "odd_norm": norm(odd),
        "even_error_per_unit_direction": norm(error),
        "even_error_over_even_norm": box(dot(error, error)/dot(even, even)).sqrt().decimal(22),
        "max_abs_odd_at_zero_timing_and_gauge": norm(witness),
        "exact_witness_on_printed_rows": True,
    }


def audit(gauge, particle, gauge_hash):
    records = channels(gauge, particle, gauge_hash)
    full, radius, duration = (rows(records, s) for s in ("", "_radius_part", "_duration_part"))
    g, p, m = (Q(str(r["Weyl_birth_value"])) for r in records)
    gap = g - (p+m)/2
    check(gap > 0, "failed common form comparison")
    # Fixed before row comparisons by (3/2)^2 divided by 4.
    ratio = Q(9, 16)
    t = duration[0]
    w, split = project(radius, t, ratio)
    v, combined = project(full, t, ratio)
    return {
        "scope": "affine carrier only, Euclidean norm on printed 72 coordinates",
        "common_input_hash_count": 10, "attached_fibers": 9,
        "proper_duration": str(records[0]["proper_duration"]), "gauge_minus_even": str(gap),
        "short_constant_profile_factor": str(ratio), "split_radius": split,
        "full_rows": combined, "raw_norms_g_plus_minus": [norm(row) for row in full],
        "duration_leakage_plus_minus": [norm(transverse(row, t)) for row in duration[1:]],
        "addition_defects_g_plus_minus": [
            norm(combine(combine(a, b, -1), c, -1))
            for a, b, c in zip(full, radius, duration, strict=True)],
        "full_odd_on_unit_split_witness": (
            box(dot(combine(full[1], full[2], -1), w)/2)/box(dot(w, w)).sqrt()
        ).decimal(22),
        "full_gauge_on_unit_split_witness": (
            box(dot(full[0], w))/box(dot(w, w)).sqrt()
        ).decimal(22),
        "witness_cosine": (box(dot(v, w))/box(dot(v, v)*dot(w, w)).sqrt()).decimal(22),
        "nonlinear_transfer": False, "physical_pole_or_moment": None,
    }
