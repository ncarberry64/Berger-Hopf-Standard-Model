"""Screen the retained charged modes against a common radial pressure response."""
from math import hypot, pi, sqrt

from scipy.optimize import brentq

from .gap_metric import require
from .sm_surface_response import feedback

K = 1.5  # Lowest kinetic level. Independent of the internal family labels.


def value(v):
    return float(f"{v:.12g}")


def mode(x, d):
    """Minimize the archived one-connection pair at fixed mass times radius."""
    require(x >= 0 and 0 <= d < K, "positive unpaired branch")
    z = brentq(lambda c: c*hypot(x, K-d*c)-(K-d*c), 0., 1., xtol=1.e-15)
    u = K-d*z
    e = hypot(x, u)
    s = x/e
    energy = 2*e+d*z*z
    load = (K+u)*z
    # Implicit differentiation includes the Maxwell adjustment.
    h = 2*u*z*s*s/(1+d*s*s/e)
    require(abs(z*z+s*s-1) < 1.e-12 and 0 <= h < load, "current and load")
    return dict(z=z, u=u, x=x, scalar=2*s, energy=energy, load=load, h=h)


def solve(m, d, tension=1., outside=1., supply=1., beta=0):
    """Flat comparison. C is fixed or a linear-in-radius renewal control."""
    require(m >= 0 and tension > 0 and outside >= 0 and supply >= 0 and beta in (0, 1),
            "regular surface and controls")

    def balance(r):
        c = supply*r**beta
        return 4*pi*r**3*(2*tension+outside*r)-c-mode(m*r, d)["load"]

    # For beta=1 divide the balance by R to see strict monotonicity.
    top = max(1., sqrt((supply+2*K)/(8*pi*tension))*1.01)
    r = brentq(balance, 0., top, xtol=1.e-15)
    row = mode(m*r, d)
    a, p, c = 4*pi*tension*r**3, 4*pi*outside*r**4, supply*r**beta
    slope = 6*a+4*p
    h, z = row["h"], row["z"]
    inside = (a+c+row["energy"])/r
    relaxed = slope+h-beta*c
    require(abs(2*a+p-c-row["load"]) < 1.e-11 and
            abs(inside-(3*a+p)/r-m*row["scalar"]) < 1.e-11 and
            relaxed > 0, "virtual work and positive radial stiffness")
    return dict(**row, r=r, A=a, P=p, C=c, D=slope, work=inside+p/(3*r),
                inside=inside, curl_pair=r*z, connection=-d*z,
                radial=(slope+h)/a, relaxed=relaxed/a, log_R_log_m=-h/relaxed)


def excess(state, base, d, tension=1., outside=1.):
    """W*(m)-W*(0) at equal retained amount without cancellation near zero mass."""
    require(state["C"] == base["C"] and base["x"] == 0., "fixed occupied reference")
    r, r0 = state["r"], base["r"]
    x, u = state["x"], state["u"]
    # Split at W(R,0) and use stationarity at R0 to factor the second difference.
    delta = 2*x*x/(hypot(x, u)+u)+d*(1-state["z"])**2
    shape = tension*(r+2*r0)+outside*(r*r+2*r*r0+3*r0*r0)/3
    return (delta+4*pi*(r-r0)**2*shape)/r


def forward(masses, d, beta):
    """Common unit controls. Linear renewal uses the same law on all three branches."""
    base = solve(0., d, beta=beta) if beta == 0 else None
    rows = {}
    for family, mass in masses.items():
        state = solve(mass, d, beta=beta)
        row = {k: value(v) for k, v in state.items()}
        row["mass_parameter"] = value(mass)
        row["pair_current_magnitude"] = value(2*state["z"])
        if beta == 0:
            row["work_above_massless_pair"] = value(excess(state, base, d))
        else:
            reading = feedback(state["radial"], state["C"]/state["A"], 1., 1.)
            require(reading["stable"], "linear renewal control")
            row["largest_real_part"] = reading["largest_real_part"]
        rows[family] = row
    e, mu = rows["e"], rows["mu"]
    r = masses["mu"]/masses["e"]
    require(e["r"] > mu["r"] and e["x"] < mu["x"] and e["z"] > mu["z"]
            and 1 < e["curl_pair"]/mu["curl_pair"] < r, "ordered current")
    ratios = {key: value(mu[key]/e[key]) for key in
              ("r", "inside", "work", "curl_pair", "pair_current_magnitude")}
    if beta == 0:
        ratios["work_above_massless_pair"] = value(
            mu["work_above_massless_pair"]/e["work_above_massless_pair"])
        require(1 < ratios["inside"] < r and 1 < ratios["work"] < r
                < ratios["work_above_massless_pair"], "opposite subtraction effects")
    return dict(rows=rows, mu_over_e=ratios)


def occupied_reference_bound(r, lift, d):
    """Necessary bound on the next lift for a massless occupied subtraction."""
    require(r > 1 and 0 <= d < K, "ordered and screened")
    exponent = .75*(1-d/K)
    factor = r**exponent
    require(1 < lift < factor, "nontrivial first lift")
    y_min = sqrt((factor**2-lift**2)/(lift**2-1))
    return dict(exponent=value(exponent), lower_mu_y=value(y_min),
                upper_tau_mu_lift=value((hypot(y_min, 1)+1)/y_min))


def compare(muon, knot, d):
    """Hindsight only. No reference ratio is available to the state solves."""
    f, ref = muon["family"], muon["post_comparison"]
    r = float(f["mu_e"])
    target = float(ref["mu_tau"])/float(ref["e_tau"])
    lift = target/r
    upper = occupied_reference_bound(r, lift, d)
    other = float(f["mu_tau"])/float(ref["mu_tau"])
    mag = knot["results"]["magnetic"]
    _, a_mu, a_e = map(float, mag["a_through_two_loops"])
    require(abs(a_mu-float(muon["conditional_local"]["two_loop"]["a"])) < 1.e-15,
            "same Operation Muon projection")
    gain = (1+a_mu)/(1+a_e)
    width_ratio = target/gain
    require(1 < gain < lift and 1 < upper["upper_tau_mu_lift"] < other,
            "matched comparison rejects shortcuts")
    return dict(empirical_reference="Operation Muon frozen post-comparison only",
                target_mu_e=value(target), tree_relative_error=value(r/target-1),
                lift_mu_e=value(lift), lift_tau_mu=value(other),
                occupied_reference=upper, occupied_upper_relative_to_required=value(
                    upper["upper_tau_mu_lift"]/other-1),
                comparison_gain_mu_e=value(gain),
                finite_curl_as_soft_min_relative_excess=value(lift/gain-1),
                conditional_width_e_mu_floor=value(width_ratio),
                conditional_C_e_over_load_floor=value(width_ratio**3-1),
                comparison_used_for_selection=False)


def audit(electron, surface, muon, knot):
    """Use one common unit system and compare only after both trials are fixed."""
    control = surface["results"]["response"]["flat_control"]
    require(control["inputs"] == ["one per coefficient", "one tension", "one outside pressure"],
            "archived unit controls")
    stiffness = float(electron["results"]["hopf"]["local_static"]["kinetic_control_Z"])
    d = 1/(4*pi*pi*stiffness)
    f = muon["family"]
    masses = dict(e=float(f["e_tau"]), mu=float(f["mu_tau"]), tau=1.)
    require(abs(masses["mu"]/masses["e"]-float(f["mu_e"])) < 1.e-10, "slot order")
    fixed = forward(masses, d, 0)
    renewed = forward(masses, d, 1)
    return dict(status="conditional radial and finite-curl comparison", physical_prediction=False,
                assumptions=["same kinetic level and magnetic stiffness for all internal slots",
                             "compensated pair optical scale identified with a flat envelope scale as a test",
                             "distinct retained neutral energy C/R and no separate Coulomb energy",
                             "unit tension and outside pressure in tau units, illustrative only",
                             "fixed C=1 or linear renewal C*=R with unit response rate",
                             "adiabatic Maxwell adjustment and interface inertia only"],
                stiffness=stiffness, screening=value(d), fixed=fixed, renewed=renewed,
                comparison=compare(muon, knot, d), physical_supply_derived=False,
                empirical_reference="archived ratios only in comparison", relative_error=None)
