"""Throughflow, diversion and circulation are distinct data of a conserved current.

The scalar transmission problem is a reversible test in a local chart.
A second, closed-slice example adds a freely specified azimuthal component.
See docs/obstacle_flow.md. No material properties of spacetime are assumed.
"""
from .phase_bounds import check, val


def inclusion(k):
    """Radius and incident current scaled to one, inner scalar coefficient k."""
    k = val(k)
    check(0 <= k <= 1, "test spans blocking to transparent")
    d = (1-k)/(k+2)
    inside = 1+d
    through = k*inside
    check(through == 1-2*d, "normal current continuity")
    return {"dipole": d, "inner_gradient": inside,
            "through": through, "diverted": 2*d, "equatorial_outer": 1+d}


def fluxes(k, radius, incident):
    """Signed integrals per pi. Bypass measures excess over an unobstructed annulus."""
    a, u = map(val, (radius, incident))
    check(a > 0, "positive radius required")
    info = inclusion(k)
    scale = a*a*u
    return {"reference": scale, "north": scale*info["through"],
            "south": -scale*info["through"], "bypass": scale*info["diverted"]}


def azimuthal(h, length, radius, z):
    """Alternative readings of a handed input, never a conversion among sources."""
    h, b, R, z = map(val, (h, length, radius, z))
    check(min(b, R, z) > 0, "positive length, radius and stiffness required")
    return {
        "flat_circulation_at_b_equator_over_pi": h*b*b/8,
        "flat_charge_current_moment_over_pi_squared": h*b**5/24,
        "compact_momentum_north_over_pi": 8*h*R**5/15,
        "compact_charge_current_potential_coefficient": R**4*h/(9*z),
    }


def audit():
    def strings(row):
        return {key: str(value) for key, value in row.items()}

    profiles = {k: strings(inclusion(k)) for k in ("0", "1/4", "1/2", "1")}
    signed = fluxes("1/4", 1, 1)
    reverse = fluxes("1/4", 1, -1)
    check(signed["north"]+signed["south"] == 0
          and signed["north"]+signed["bypass"] == signed["reference"]
          and all(signed[k] == -reverse[k] for k in signed), "throughflow and reversal")
    alternatives = []
    for h in (-1, 0, 1):
        alternatives.append({"h": h, "flux_per_pi": strings(signed),
                             **strings(azimuthal(h, 1, 1, 1))})
    return {
        "scope": "conserved test currents, local spherical inclusion and closed polar controls",
        "inclusion_by_inner_coefficient": profiles,
        "unit_controls_at_k_quarter": alternatives,
        "input_assumption": "h multiplies a separate azimuthal profile in each test",
        "scalar_sphere_generates_azimuthal_current": False,
        "normal_throughput_determines_handedness": False,
        "angular_momentum_inferred_from_charge_current": False,
        "literal_fluid_law_selected": False, "intrinsic_spin_derived": False,
        "physical_prediction": False,
    }
