"""Can the neutral coexact field cancel the reciprocal matter pole moment?"""
from fractions import Fraction as Q

import mpmath as mp

from . import distributed_fields, material_reaction, volume_source
from .phase_bounds import check


def coefficients(basis):
    """Moment = magnetic * (depth + angular energy) - electric * kinetic energy.

    Frozen round geometry, one radial shape u=q cos² x, both caps. Removing
    Lambda leaves integrals 8/15 and 16/5 in the mass and stiffness forms.
    """
    mass = basis.b[2]
    stiffness = 4*(2*basis.b[1]-basis.b[2])
    e = 2*(8/(15*mass)-1)
    m = 2*(16/(5*stiffness)-1)
    check(0 < e < m, "electric and magnetic pressure weights")
    return e, m


def standing(electric, magnetic, energy, phase):
    """One real free oscillator at fixed energy, magnetic maximum at phase zero."""
    check(energy >= 0 and 0 < electric < magnetic, "invalid oscillator control")
    return energy*(magnetic*mp.cos(phase)**2-electric*mp.sin(phase)**2)


def electric_gain(basis, count):
    """Sharp instantaneous |negative moment| / energy on the round trial space."""
    check(type(count) is int and 1 <= count <= basis.count, "invalid electric trial dimension")
    weighted = mp.matrix([[basis.b[i+j+2] for j in range(count)] for i in range(count)])
    bare = mp.matrix([[mp.beta(mp.mpf("0.5"), i+j+3)/2
                       for j in range(count)] for i in range(count)])
    # Whiten the energy metric, then verify the extremum in the original pencil.
    inv = mp.cholesky(weighted)**-1
    reaction = 2*(bare-weighted)
    values, modes = mp.eigsy(inv*reaction*inv.T)
    gain = values[count-1]
    v = inv.T*modes[:, count-1]
    residual = mp.norm(reaction*v-gain*weighted*v)
    check(values[0] > 0 and residual < mp.sqrt(mp.eps), "electric moment eigenpair")
    return gain, v


def virial_weight(x):
    """Return H=p (F²/Lambda)' and its derivative inside the round cap."""
    check(0 <= x < mp.pi/2, "require interior angular depth")
    tau, F, _ = material_reaction.material(x)
    lam = 1-F**2
    c = 8*mp.cos(x)**3/(mp.pi*lam)
    return c*F, c*(tau*(1+F**2)/lam-3*F*mp.tan(x))


def _matter(end, beta1):
    """Recover the unprojected matter pressures by removing the known field trace."""
    A, C, w, b = (end[key] for key in ("A", "C", "w", "b"))
    d3, dy = (-end[key]/beta1 for key in ("first_force_w", "first_force_b"))
    S = -end["electric_current"]/2
    check(abs((d3+dy)*C-2*S) < mp.mpf("1e-17"), "inconsistent saved spatial current")
    trace = 2*end["Pt"]+end["Pl"]-7*end["electric"]+5*end["magnetic_and_depth"]
    # G=(w-b)*(3 D3-DY)/8. The scalar kinetic and potential terms are isotropic.
    axial = 2*S*((1+(w+3*b)/4)/C-C/A**2)+(w-b)*(3*d3-dy)/4
    return {"matter": end["matter"], "Pt": (trace-axial)/3,
            "Pl": (trace+2*axial)/3, "sources": (d3, dy)}


def _report(**entries):
    return {key: mp.nstr(v, 17) for key, v in entries.items()}


def _endpoint(evolution, basis, order=48):
    """Quadrature of the existing nine-mode state. No time integration."""
    check(basis.count == 9 and basis.reciprocal, "require saved reciprocal basis")
    row = evolution["modes"]["9"]
    end = {key: mp.mpf(v) for key, v in row["final"].items()}
    state = tuple(map(mp.mpf, row["state"]))
    check(len(state) == 59 and abs(state[0]-end["intrinsic_radius"]) < mp.mpf("1e-18"),
          "unexpected distributed state")
    s, R = state[1], end["parent_radius"]
    beta = basis.coefficients(s)[4]
    m = _matter(end, beta[0])
    field = material_reaction.gauge_profile(state, basis, mp.mpf(evolution["initial"]["parent_radius"]))
    A, C, w, b = (end[key] for key in ("A", "C", "w", "b"))
    obs = volume_source.Projection(1, C/A**2, 1/C, w/C, b/C)
    norm = R*basis.norm*mp.pi/16

    def read(x):
        f = mp.cos(x)**2
        u = [mp.polyval(list(reversed(state[start:start+9])), f) for start in (17, 26)]
        orbit = volume_source.density_at(x, R, s, *u, carried=True, reciprocal=True)
        px = volume_source.variation(orbit, norm, obs, m)["P_x"]
        _, F, sigma = material_reaction.material(x)
        energy, h = field(x)
        return F/2, energy, h, 16*sigma*px/(1-F**2)

    samples = evolution["final_material_source_9_modes"]["profile_at_j_pi_over_12"]
    for j in (1, 3, 5):
        _, _, hg, hm = read(j*mp.pi/12)
        sample = samples[str(j)]
        check(abs(hg-mp.mpf(sample["sigma_source_gauge"])) < mp.mpf("1e-24")
              and abs(hm-mp.mpf(sample["sigma_source_carrier"])) < mp.mpf("1e-16"),
              "saved response disagrees with reconstructed variation")
    total = gauge = matter = mp.mpf(0)
    for x, weight in material_reaction.rule(order):
        f, energy, hg, hm = read(x*mp.pi/2)
        dx = weight*mp.pi/2
        total += dx*energy
        gauge += dx*f*hg
        matter += dx*f*hm
    check(abs(total-end["field"]) < mp.mpf("1e-26") and matter > -gauge > 0,
          "saved field energy or reaction")
    return _report(field_energy=total, field_moment=gauge, matter_moment=matter,
                   fraction_cancelled=-gauge/matter, residual_moment=matter+gauge,
                   radial_pressure_over_rho_squared=-4*(matter+gauge)/mp.pi)


def driven_coefficients(order=60):
    """Quadrature witnesses for the projected periodic source d_i=beta D_i."""
    rows = []
    for t, weight in material_reaction.rule(order):
        x = t*mp.pi/2
        _, F, _ = material_reaction.material(x)
        lam = 1-F**2
        bare = 15*mp.cos(x)*lam**2/(2*mp.pi)
        _, derivative = virial_weight(x)
        check(derivative > 0, "nonpositive virial derivative")
        rows.append((weight*mp.pi/2, bare, F**2/lam, derivative))
    zeta = sum(dx*b for dx, b, _, _ in rows)
    A = 4*sum(dx*b*w for dx, b, w, _ in rows)/zeta-1
    B = sum(dx*(b*(3*w-1-A)/zeta)**2/h for dx, b, w, h in rows)
    check(1 < zeta < 45*mp.pi/128 and mp.pi**2/(112*zeta) < A < 5*mp.pi/32 and B > 0,
          "reciprocal profile coefficients")
    return zeta, A, B


def periodic_bound():
    """A sufficient exclusion on mean stress and source, independent of quadrature."""
    # See the analytic proof in the accompanying note. Use outward rational
    # bounds on pi in the last step, separately from the numerical witness.
    upper = Q(225*112, 128)/Q(314, 100)*(1+Q(22, 7)**2/112)**2
    gap = Q("2.97")-75*Q("0.025")
    check(upper < 75 and gap > 0, "periodic comparison margin")
    with mp.workdps(50):
        zeta, A, B = driven_coefficients()
        other = driven_coefficients(44)
        check(max(abs(x-y) for x, y in zip((zeta, A, B), other)) < mp.mpf("1e-38"),
              "refine projected periodic coefficients")
        return {
            "scope": "frozen round reciprocal profile, periodic fields with d_i=beta D_i",
            "quadrature_witness": _report(zeta=zeta, A=A, B=B, ratio=B/(2*A)),
            "ratio_strict_rational_upper_bound": str(upper),
            "sufficient_mean_trace_over_mean_gamma": 75,
            "conditional_mean_trace_floor": "2.97",
            "conditional_mean_gamma_ceiling": "0.025",
            "mean_total_moment_over_A_lower_bound_for_these_means": str(gap),
            "periodic_cancellation_excluded_for_these_means": True,
            "periodic_means_inferred_from_initial_values": False,
        }


def audit(distribution):
    """Use the previous reciprocal solution, retaining its material variation."""
    ev = distribution["results"]["reciprocal"]["evolution"]
    source = distribution["results"]["material"]
    check(distribution["physical_source_selected"] is False
          and distribution["physical_prediction"] is False
          and ev["reciprocal_density"] is True and ev["carrier_on_amplitude"] is True
          and ev["continuum_convergence_claimed"] is False
          and mp.mpf(ev["initial"]["field"]) == 0, "unexpected distribution scope")
    with mp.workdps(54):
        moment = mp.mpf(source["tail_moment"])
        check(moment == -mp.mpf(source["required_other_moment_for_bounded_stress"]) > 0,
              "positive matter pole moment required")
        basis = distributed_fields.Basis(9, nodes=56, carried=True, reciprocal=True)
        e, m = coefficients(basis)
        controls = {}
        for count in (1, 3, 6, 9):
            gain, _ = electric_gain(basis, count)
            if count == 1:
                check(mp.almosteq(e, gain), "single-mode gain")
            controls[str(count)] = _report(electric_gain=gain, minimum_field_energy=moment/gain)
        endpoint = _endpoint(ev, basis)
        check(endpoint == _endpoint(ev, basis, 56), "refine saved state quadrature")
        return {
            "scope": "conditional reciprocal-material pole moment on the identity profile",
            "round_f_cos_squared": _report(
                electric_subtraction=e, magnetic_addition=m,
                free_cycle_mean_per_energy=(m-e)/2,
                magnetic_fraction_for_zero_field_moment=e/(e+m),
                formation_matter_moment=moment, pure_electric_instantaneous_energy=moment/e),
            "instantaneous_round_trial_spaces": controls,
            "saved_nine_mode_endpoint": endpoint,
            "projected_periodic_source": periodic_bound(),
            "regular_direct_pressure_cancels_leading_term": False,
            "free_periodic_field_cancels_positive_mean_on_frozen_round_caps": False,
            "unrestricted_energy_lower_bound_claimed": False,
            "new_initial_state_selected": False, "physical_prediction": False,
            "full_parent_solution": False, "empirical_reference": None, "relative_error": None,
        }
