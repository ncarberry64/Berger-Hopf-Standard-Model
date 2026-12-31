"""Spin and the angular current of two separated packets on the saved contact."""
import numpy as np
from scipy.special import roots_legendre

from . import differential_charge as dc
from .gap_metric import require


def moments(edge, order=64):
    """A=(cos(theta)-edge)_+^2 in normalized Haar measure, centered at either end."""
    nodes, wt = roots_legendre(order)
    end = np.arccos(edge)
    theta = (nodes+1)*end/2
    t = np.cos(theta)
    haar = wt*end*np.sin(theta)**2/np.pi
    raw = (t-edge)**2
    norm = haar@(raw*raw)
    mass = haar*raw**2/norm
    grad = 4*(haar@((1-t*t)*raw))/(3*norm)
    characters = np.stack([np.ones_like(t), 2*t, 4*t*t-1])
    low = np.square(characters@(haar*raw))/norm
    return norm, mass@t, mass@(t*t), grad, low


def projection(sol):
    """First two moments of inverse principal lengths, with the two legs separated."""
    pat = sol.contact
    h = pat.samples()[0]
    scale = 1/(pat.ratio*np.cos(pat.caps.x)[:, None]*h)
    wt = sol.dx*sol.material.P
    spin, current, _ = dc.coefficients(sol)
    return wt@scale, wt@(scale**2), spin, current


def failed_fractions(depth):
    """Zonal character weights on branches failing the saved bare H^1 test."""
    failed = np.zeros(depth["first_complete_block"])
    total = np.zeros_like(failed)
    for row in depth["channels"]:
        n = row["n"]
        if n < len(failed):
            weight = (n+2 if row["eigenvalue"] > 0 else n)/(2*n+2)
            total[n] += weight
            if not row["bare_h1_zero_trace"]:
                failed[n] += weight
    require(np.allclose(total, 1.), "complete leading-power data")
    return failed


def packet(edge, v, first, second, failed):
    """Centroid constraint and leakage in the angular principal part."""
    norm, mean, moment, grad, low = moments(edge)
    drift = first*v
    speed = np.linalg.norm(drift)
    direction = drift/speed
    # Integral of |E_i (direction dot Im g)|^2 for each unit invariant vector.
    test = direction**2*moment+(1-direction**2)*(1-moment)/3
    required = mean*speed
    shear = grad*((v*v)@(second-first**2))

    def comparison(mean_square):
        texture = np.sqrt(grad*((1-v*v)@mean_square))
        loss = required**2/(4*(test@mean_square))
        # Spectral bound for the fidelity projector minus a multiple of the
        # centroid current, followed by Jensen in the fixed density measure.
        require(0. < loss < .25, "centroid comparison")
        spectral = (1-np.sqrt(1-4*loss))/2
        return dict(orthogonal_spinor_rate=round(texture, 9),
                    necessary_mean_infidelity=round(loss, 10),
                    spectral_infidelity_bound=round(spectral, 10))

    require(.5 < low.sum() < 1. and 0. < speed < 1. and shear > 0., "zonal packet")
    return dict(edge=edge, squared_norm_before_scaling=round(norm, 12),
                centroid_radius=round(mean, 10), axis_second_moment=round(moment, 10),
                squared_gradient_per_axis=round(grad, 10),
                angular_modes_zero_one_two=low.round(10).tolist(),
                below_complete_depth_block=round(low.sum(), 10),
                failed_separated_leading_powers=round(low@failed, 10),
                velocity_in_invariant_frame=drift.round(10).tolist(),
                centroid_speed=round(required, 10), intrinsic_speed=round(np.linalg.norm(v), 10),
                depth_shear_rate=round(np.sqrt(shear), 9),
                projected=comparison(first**2), resolved=comparison(second))


def audit(differential, sol):
    """A launch and a necessary condition for support at a fixed location."""
    first, second, spin, velocities = projection(sol)
    saved = differential["results"]["spin"]
    charge = differential["results"]["charge"]
    require(abs(spin[0, 2]-saved["occupation"]["added_leg_z"]) < 1.e-8 and
            abs(-spin[1, 2]-saved["occupation"]["hole_including_removal_sign_z"]) < 1.e-8 and
            max(abs(velocities[1]-velocities[0]-charge["original_current"])) < 1.e-8 and
            saved["depth"]["first_complete_block"] == 3, "saved pair on the same carrier")
    occupation = saved["occupation"]
    failed = failed_fractions(saved["depth"])
    electron = packet(.5, velocities[0], first, second, failed)
    return_leg = packet(0., velocities[1], first, second, failed)
    rate = np.linalg.norm(first*(velocities[0]-velocities[1]))
    require(.108 < rate < .109 and electron["resolved"]["necessary_mean_infidelity"] > .205
            and return_leg["resolved"]["necessary_mean_infidelity"] > .166,
            "opposite centers move and constant columns cannot hold the density")
    return dict(status="conditional orientation and initial transport test",
                assumptions=["normalized Haar measure on a unit angular orbit",
                             "antipodal real zonal amplitudes times saved charged columns",
                             "point-fixing rotations act on the spinor and scalar envelope together",
                             "no radial boundary flux or independent spatial current",
                             "stationarity comparison fixes the two disjoint densities"],
                time_unit="proper time divided by r", inverse_lengths=first.round(10).tolist(),
                kinematic_single_leg_spin_squared=occupation["single_leg_casimir"],
                single_full_turn=occupation["single_2pi_4pi"][0],
                pair_full_turn=occupation["transition_2pi_4pi"][0],
                added=electron, removed=return_leg,
                relative_angular_speed=round(rate, 10),
                stationary_with_unchanged_spinors=False, odd_sector_derived=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
