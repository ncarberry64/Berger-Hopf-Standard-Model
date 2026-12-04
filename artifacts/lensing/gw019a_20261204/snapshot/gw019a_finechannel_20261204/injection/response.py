"""Unit-flux compact-sky responses for fine-channel injection and recovery.

Coordinates are east/north radians in the data uvw basis, with the chosen
phase and original averaging centers kept explicit. No gains are fitted here.
"""
import numpy as np

ARCSEC = np.pi / (180.0 * 3600.0)
EARTH_RATE = 2.0 * np.pi / 86164.0905
DECLINATION_RAD = np.deg2rad(5.57861166667)


def compact_response(data, position_arcsec, fwhm_mas=0.0,
                     averaging_center_arcsec=(0.0, 0.0)):
    theta = np.asarray(position_arcsec, dtype=float) * ARCSEC
    center = np.asarray(averaging_center_arcsec, dtype=float) * ARCSEC
    n = np.sqrt(1.0 - theta @ theta)
    nc = np.sqrt(1.0 - center @ center)
    u, v, w = data['u'], data['v'], data['w']
    freq = data['frequency_hz']
    phase_cycles = u * theta[0] + v * theta[1] + w * (n - 1.0)
    differential = u * (theta[0] - center[0]) + v * (theta[1] - center[1]) + w * (n - nc)
    # AIPS/UVFITS uses the positive sky exponent for physical east/north.
    # Primary ObitSkyGeomShiftSIN and ObitSkyModel DFT establish this sign.
    response = np.exp(2j * np.pi * phase_cycles)
    # First-order Earth-rotation integration; native integrations are one second.
    sine, cosine = np.sin(DECLINATION_RAD), np.cos(DECLINATION_RAD)
    udot = EARTH_RATE * (w * cosine - v * sine)
    vdot = EARTH_RATE * u * sine
    wdot = -EARTH_RATE * u * cosine
    rate = udot * (theta[0] - center[0]) + vdot * (theta[1] - center[1]) + wdot * (n - nc)
    if 'instrument_delay_seconds' in data:
        # Imported CL residual phase and physical AIPS sky phase add.
        # Each parallel hand retains its own residual delay and fringe rate.
        # No delay decorrelation restoration was applied in the imported data.
        # The time factor includes the actual archived rate restoration.
        delay = np.asarray(data['instrument_delay_seconds'])
        instrumental_rate = np.asarray(data['instrument_rate_hz'])
        restoration = np.asarray(data['applied_rate_decorrelation_factor'])
        width = np.broadcast_to(np.asarray(data['channel_width_hz']), len(freq))
        duration = np.broadcast_to(np.asarray(data.get('integration_s', 1.0)), len(freq))
        hand_response = np.sinc(width[:, None]*(delay+differential[:, None]/freq[:, None]))
        hand_response *= np.sinc(duration[:, None]*(instrumental_rate+rate[:, None]))*restoration
        response *= np.mean(hand_response, axis=1)  # I=(RR+LL)/2
    else:
        response *= np.sinc(np.asarray(data['channel_width_hz']) * differential / freq)
        response *= np.sinc(np.asarray(data.get('integration_s', 1.0)) * rate)
    if fwhm_mas:
        sigma = fwhm_mas * 0.001 * ARCSEC / np.sqrt(8.0 * np.log(2.0))
        response *= np.exp(-2.0 * np.pi**2 * sigma**2 * (u*u + v*v))
    return response


def check_response():
    rng = np.random.default_rng(190408)
    count = 200
    data = {'u': rng.uniform(-7e7, 7e7, count),
            'v': rng.uniform(-7e7, 7e7, count),
            'w': rng.uniform(-3e7, 3e7, count),
            'frequency_hz': rng.uniform(1.62e9, 1.70e9, count),
            'channel_width_hz': np.full(count, .5e6),
            'integration_s': 0.0}
    position = np.array([-1.65, .39])
    theta = position * ARCSEC
    cycles = data['u']*theta[0] + data['v']*theta[1] + data['w']*(np.sqrt(1-theta@theta)-1)
    offsets = (np.arange(512) + .5)/512 - .5
    numeric = np.mean(np.exp(2j*np.pi*cycles[:, None]*(1+offsets[None, :]*.5e6/data['frequency_hz'][:, None])), axis=1)
    analytic = compact_response(data, position)
    error = float(np.max(np.abs(numeric-analytic)))
    assert error < 1e-6, error
    at_center = compact_response(data, [0, 0])
    assert np.max(np.abs(at_center-1)) == 0
    # Check the joint instrumental/sky frequency response independently.
    data['instrument_delay_seconds'] = rng.uniform(-3e-7, 3e-7, (count, 2))
    data['instrument_rate_hz'] = np.zeros((count, 2))
    data['applied_rate_decorrelation_factor'] = np.ones((count, 2))
    delay = data['instrument_delay_seconds']+cycles[:, None]/data['frequency_hz'][:, None]
    numeric_hands = np.mean(np.exp(2j*np.pi*.5e6*delay[:, :, None]*offsets[None, None, :]), axis=2).mean(axis=1)
    joint_numeric = np.exp(2j*np.pi*cycles)*numeric_hands
    joint_error = float(np.max(np.abs(joint_numeric-compact_response(data, position))))
    assert joint_error < 1e-6
    return {'midpoint_frequency_quadrature_max_error': error,
            'physical_sky_convention': 'AIPS/UVFITS: positive exponent, east/north direction cosines; CL and sky delay/rate add',
            'joint_instrument_sky_quadrature_max_error': joint_error,
            'unit_response_at_phase_center': True,
            'time_response': 'First-order Earth-rotation analytic rectangular integral',
            'gaussian_response': 'Small-field analytic Gaussian transform at channel centroid'}


if __name__ == '__main__':
    import json
    print(json.dumps(check_response()))
