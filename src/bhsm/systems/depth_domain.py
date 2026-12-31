"""First-order charged radial domain and reversible free comparison.

Full north-to-south d rho normalization. The old contact is read only to
pose inverse tests, never added to the free pair. See docs/depth_domain.md.
"""
from math import gamma, pi, sqrt

import numpy as np
from scipy.special import roots_legendre

from . import mixed_induction as mi
from .gap_metric import require
from .return_radial import CAP, ZETA


def channels(n):
    """D3 eigenvalues and bare preimage tests at either regular pole."""
    require(isinstance(n, int) and n >= 0, "nonnegative angular order")
    values = (n+1.5, -n-.5) if n else (1.5,)
    return [dict(eigenvalue=v, lower_power=abs(v), bare_L2=abs(v) > 2.5,
                 bare_H1_zero_trace=abs(v) > 3.5) for v in values]


def angular_gap(n, sign, magnetic):
    """Axial excess divided by 2 P d_x, after taking the angular branch sign."""
    require(sign in (-1, 1) and n+sign >= 0, "angular branch")
    return (3*(4*magnetic**2/(n+1)-sign/2)-(n+1+sign/2))/2


def sine_integral(power):
    """Integral of sin(rho)**power on the full interval."""
    return sqrt(pi)*gamma((power+1)/2)/gamma(1+power/2)


def lowest(rho, lam):
    """Diagonal entries of the isometry from the lowest radial pair."""
    amplitude = np.sqrt(2/sine_integral(2*abs(lam)))*np.sin(rho)**abs(lam)
    u, v = amplitude*np.cos(rho/2), amplitude*np.sin(rho/2)
    return np.array([u, v] if lam > 0 else [v, -u])


def precession(time, lam, mu, tilt):
    """Bloch vector of a free projector difference in the lowest radial pair."""
    k = abs(lam)+.5
    energy = np.hypot(k, mu)
    x, z = k/energy, mu/energy
    a, b = np.cos(tilt), np.sin(tilt)
    h, g = b*np.cos(2*energy*time), b*np.sin(2*energy*time)
    return np.array([a*x+h*z, g, a*z-h*x])


def readings(rho, lam, d, spin):
    """Signed charges and mechanical readings per d rho, with integrated cap charge."""
    s, c = np.sin(rho), np.cos(rho)
    x, y, z = d
    l, sign = abs(lam), np.sign(lam)
    p = s**(2*l)/sine_integral(2*l)
    return dict(charge=-2*sign*p*c*z, flux=2*sign*p*s*y,
                cap_charge=-sign*p*s*z/(l+.5), current=-2*sign*p*s*x*spin,
                radial_pressure=p*x, angular_trace=2*l*p*x)


def prior_targets(parent, coupled):
    """Reconstruct the old contact current and generator from the saved launch."""
    rd, old = (parent["results"][name] for name in ("radial", "contact"))
    require(abs(rd["parent_over_intrinsic_radius"]-ZETA) < 1.e-10
            and not old["complete_parent_constraints"], "saved contact comparison")
    r, mr = rd["radius"], float(rd["mR_intrinsic"])
    inertia = 2*pi*pi*(r*float(coupled["results"]["local"]["v0"]))**2
    modulus = 1+1.e-15*old["scalar_offset_times_1e15"]
    a = np.array([old["projected_potential"], 0., 0.])
    h = mi.energy_operator(a, mr*modulus)
    h += old["neutral_charge_before_scalar"]/(inertia*modulus**2)*mi.T
    h -= np.einsum("i,ijk->jk", old["projected_neutral"], mi.Q/8+mi.S/4)
    h -= old["angular_frequency"]*mi.S[2]/2
    _, u = np.linalg.eigh(h)
    delta = (u*[-1., 0., 0., 1.])@u.conj().T
    current, momentum = -mi.expect(delta, mi.Q), mi.expect(delta, mi.S)/2
    require(abs(current[0]-rd["current_x"]) < 1.e-6 and abs(momentum[2]) <= 1,
            "transverse current and matter generator conventions")
    cap = sum(old["energies"])+max(v["impulse_energy"] for v in old["pulses"].values())
    return r, ZETA*mr, current[0], momentum[2], old["pressure_gap"], cap


def occupation(p, b, momentum):
    """Two positive angular mixtures on M=-5/2,...,5/2 for particle and hole."""
    avg = np.diag([0., 1-p, p, p, 1-p, 0.])/2
    avg[2, 3] = avg[3, 2] = b
    diff = np.diag([0., -1., 0., 0., 1., 0.])*momentum/6
    require(p/2 >= abs(b) and (1-p)/2 >= abs(momentum)/6, "positive preparations")
    return avg+diff, avg-diff


def _rounded(value):
    return round(float(value), 12)


def audit(parent, coupled):
    r, mu, current, momentum, pressure, cap = prior_targets(parent, coupled)
    lam = channels(4)[0]["eigenvalue"]
    k, l = lam+.5, abs(lam)
    energy = np.hypot(k, mu)
    x = k/energy
    # All profiles per d rho on the full interval, not the folded density.
    nodes, w = roots_legendre(120)
    rho, w = (1+nodes)*pi/2, w*pi/2
    s = np.sin(rho)
    tip = np.minimum(rho, pi-rho)
    tail = 2*(tip-np.sin(tip)*np.cos(tip))/pi
    carrier = tail*(2-tail)
    density = s**(2*l)/sine_integral(2*l)
    old = 15*carrier**2*s/(4*pi*ZETA)
    probes = np.array([s*s, s**4])
    previous = probes@(w*old*current)
    unit = -2*x/ZETA*(probes@(w*density))
    p = (pressure*ZETA/(2*x)-.8)/2.4
    b = 5*previous[0]/(6*unit[0])
    particle, hole = occupation(p, b, momentum)
    m = np.arange(-2.5, 3.)
    avg = (particle+hole)/2
    gap = 2*x/ZETA*(np.diag(avg)@angular_gap(4, 1, m))
    spin_x = 6*avg[2, 3]/5
    test = unit*spin_x
    require(abs(np.diag(particle-hole)@m-momentum) < 1.e-12
            and abs(gap+pressure) < 1.e-12 and abs(test[0]-previous[0]) < 1.e-12
            and abs(test[1]-previous[1]) > 1.e-3, "three moments and independent probe")

    # Complete squares pointwise in both even angular connections.
    cd = 5*pi*pi
    allowance = (3*pi/8)/(r*ZETA**2*sine_integral(11)**2)*(
        (1/CAP+1/(64*cd))*sine_integral(20)+sine_integral(18)/(400*cd))
    floor = 2*k*x/ZETA-allowance
    require(floor > 11.29 and cap < 5.11, "conditional energy separation")

    # Independently cost the electric field required by the free beat.
    g = w@(density**2/(r*ZETA*CAP*k*k*carrier*s))
    midpoint = precession(0., lam, mu, pi/4)
    opposite = precession(pi/(2*energy), lam, mu, pi/4)
    require(opposite[0] > 0 and midpoint[2] < 0 < opposite[2] and g > 0,
            "charge reversal at fixed current hand")
    return dict(
        status="conditional oriented first-order comparison and inverse test",
        assumptions=["round spacetime differential, fixed identity label, vectorlike charge -1",
                     "cubic carrier on radial half-densities, integrated S3 spectator average",
                     "illustrative angular preparation, no feedback in the free beat"],
        regular_poles=[dict(n=n, branches=channels(n)) for n in range(5)],
        stationary_inverse=dict(
            angular_n=4, eigenvalue=lam, central_probability=_rounded(p),
            real_coherence=_rounded(b), spin_x=_rounded(spin_x),
            matter_generator_z=_rounded(momentum), axial_gap_rE=_rounded(gap),
            old_force_sin2_sin4=list(map(_rounded, previous)),
            trial_force_sin2_sin4=list(map(_rounded, test)),
            old_budget_with_larger_pulse_rE=_rounded(cap), trial_free_rE=_rounded(2*energy/ZETA),
            even_fields_lower_bound_rE=_rounded(floor), energy_compatible=False,
            exact_depth_profile_match=False),
        free_beat=dict(
            tilt="pi/4", period_t_over_R=_rounded(pi/energy),
            north_charge_extrema=list(map(_rounded, [-v[2]/(k*sine_integral(11))
                                                    for v in (opposite, midpoint)])),
            minimum_dx=_rounded(opposite[0]), gauss_energy_coefficient_RE=_rounded(g),
            maximum_missing_gauss_energy_RE=_rounded(g*opposite[2]**2),
            current_hand_retained=True, electric_field_evolved=False,
            coupled_recovery_proved=False),
        electron_identified=False, physical_prediction=False,
        empirical_reference=None, relative_error=None)
