"""Conditional gain, loss and turnover from the saved weak current in a medium."""
from fractions import Fraction as Q
from math import isclose, pi

from .gap_metric import require


PAIRS = ("mu_e", "tau_e", "tau_mu")


def factors(light, nu_h, third, *, collision=False):
    """Gain and loss factors for the heavy mode, excluding its own occupation.

    Third is the light antineutrino in decay, the light neutrino in collision.
    """
    k, n, a = map(Q, (light, nu_h, third))
    require(all(0 <= f <= 1 for f in (k, n, a)), "Fermi occupation")
    if collision:
        a = 1-a
    return k*n*a, (1-k)*(1-n)*(1-a)


def survival_bounds(empty, full):
    """Sharp no-loss bounds from two endpoint occupations in a common bath."""
    b, a = Q(empty), Q(full)
    require(0 <= b < a <= 1, "finite common integrated hazards")
    return (a-b)/(1-b), a


def pulse_factors(empty, full, survival):
    """Gain, loss, gain attenuations matching both endpoints at fixed survival."""
    b, a, s = Q(empty), Q(full), Q(survival)
    low, high = survival_bounds(b, a)
    require(low <= s <= high, "unattainable survival")
    last = (1-a)/(1-s) if s < 1 else Q(1)
    first = (a-b)/(s*last)
    require(0 < first <= 1 and 0 < last <= 1, "negative exposure")
    for p, target in ((0, b), (1, a)):
        require(1-last*(1-s*(1-first*(1-p))) == target, "pulse inversion")
    return first, s, last


def turnover():
    """Test balance at allowed kinematic points and distinguish replacement."""
    # exp(beta*M/3)=2, all chemical potentials zero. Heavy at rest.
    data = {}
    for key, factor in (
        ("decay", factors(Q(1, 3), Q(1, 3), Q(1, 3))),
        ("collision", factors(Q(1, 5), Q(1, 5), Q(1, 3), collision=True)),
    ):
        g, loss = factor
        require(g > 0 and 8*g == loss, "forward and reverse not balanced")
        data[key] = {"gain": str(g), "loss": str(loss), "each_flux": str(loss/9)}
    for collision in (True, False):
        require(factors(1, 0, 0, collision=collision) == (0, 0), "Pauli blocking")
    # A gain-only pulse has map p -> 1-g+g*p, a loss-only pulse p -> s*p.
    b, a = Q(1, 4), Q(3, 4)
    low, high = survival_bounds(b, a)
    require(pulse_factors(b, a, low)[0] == 1 and pulse_factors(b, a, high)[2] == 1,
            "bath pulse order")
    return {"equilibrium_heavy_occupation": "1/9", "thermal_cell_factors": data,
            "blocked_heavy_occupation_can_be_stationary_at_same_value": True,
            "empty_and_full_endpoints": [str(b), str(a)],
            "sharp_survival_interval": [str(low), str(high)]}


def ledger():
    """Heavy outgoing change from the slot, with daughters counted positively."""
    species = ("e", "mu", "tau", "n_e", "n_mu", "n_tau", "anti_e", "anti_mu")
    rows = {}
    for pair in PAIRS:
        heavy, light = pair.split("_")
        for mode in ("decay", "collision"):
            row = dict.fromkeys(species, 0)
            row[heavy], row[light], row["n_"+heavy] = -1, 1, 1
            if mode == "decay":
                row["anti_"+light] = 1
            else:
                row["n_"+light] = -1
            require(sum(row[k] for k in species[:3]) == 0, "electric charge")
            for k in species[:3]:
                require(row[k]+row["n_"+k]-row.get("anti_"+k, 0) == 0, "family charge")
            rows[mode+"_"+pair] = list(row.values())
    # The two decay rows mu_e, tau_mu have independent anti columns.
    # The two corresponding collision rows are independent on e and tau.
    for mode in ("decay", "collision"):
        require(all(x+y == z for x, y, z in zip(
            rows[mode+"_mu_e"], rows["collision_tau_mu"], rows[mode+"_tau_e"])),
            "reaction cycle")
    return {"species": list(species), "changes_per_heavy_loss": rows, "rank": 4,
            "conserved": ["electric charge", "L_e", "L_mu", "L_tau"]}


def _edge(cube):
    """Enclose a cube root on the unit interval by rational bisection."""
    require(0 <= cube <= 1, "cube root range")
    lo, hi = Q(0), Q(1)
    for _ in range(48):
        mid = (lo+hi)/2
        if mid**3 < cube:
            lo = mid
        else:
            hi = mid
    return lo, hi


def _outward(lo, hi):
    scale = 10**7
    return [str(Q(lo*scale//1, scale)), str(Q(-((-hi*scale)//1), scale))]


def medium(row):
    """Loss by reverse scattering per spontaneous loss, for one stored pair.

    Use the printed phase value. Intervals apply to this input, with exact
    bounds on the remaining elementary integration and fill cutoffs.
    """
    r, f = Q(row["r"]), Q(row["phase"])
    w, s = Q(row["partial_width_over_M"]), Q(row["sigma_times_M_squared"])
    require(0 < r < Q(1, 100) and 0 < f < 1 and w > 0 and s > 0
            and isclose(float(s/w), 96*pi**2/float(f), rel_tol=1.e-10),
            "saved mass and crossed rate convention")

    def loss(a, b):
        # u=1+2z. Integral of z²(u-r)²/u, bounding the r²/u remainder.
        i = (b**3-a**3)/3
        main = (1-2*r)*i+(b**4-a**4)/2
        return tuple(96*(main+i*r*r/d)/f for d in (1+2*b, 1+2*a))

    def shells(eta):
        # Fill the lowest eta of states or the highest eta up to z=1/2.
        lo, hi = _edge(eta/8)
        left, right = _edge((1-eta)/8)
        return ((loss(0, lo)[0], loss(0, hi)[1]),
                (loss(right, Q(1, 2))[0], loss(left, Q(1, 2))[1]))

    lower, upper = shells(Q(1, 7))
    require(lower[1] < 1 < upper[0], "same-density comparison")
    return {
        "reverse_over_forward_cross_section_at_s_over_M2_2": str((2-r)**2),
        "filled_band_loss_ratio": _outward(*loss(0, Q(1, 2))),
        "lowest_seventh_loss_ratio": _outward(*lower),
        "highest_seventh_loss_ratio": _outward(*upper),
    }


def audit(weak):
    rates = weak["results"]["rates"]
    require(not weak["physical_prediction"] and not rates["physical_prediction"]
            and rates["probe_s_over_M_squared"] == 2 and set(rates["channels"]) == set(PAIRS),
            "conditional weak inputs required")
    return {
        "scope": "selected leptonic channels, local continuum contact, conditional",
        "assumptions": ["canonical external legs, unpolarized charged modes",
                        "incoherent factorized fermion occupations in weak flavor basis",
                        "prescribed memoryless bath for the two preparation test",
                        "reverse collision test uses only light neutrinos up to M/2"],
        "reaction_ledger": ledger(), "turnover": turnover(),
        "loss_ratios_to_spontaneous_channel": {
            key: medium(rates["channels"][key]) for key in PAIRS
        },
        "all_channels_included": False, "physical_lifetime": False,
        "physical_prediction": False, "empirical_reference": None, "relative_error": None,
    }
