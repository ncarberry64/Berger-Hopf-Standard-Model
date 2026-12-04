"""Read-only source/convention audit; no astronomical target is fitted here."""
from pathlib import Path
import hashlib
import importlib.util
import json
import numpy as np

HERE = Path(__file__).resolve().parent
SOURCE = HERE / 'docs'
RAW = HERE.parent / 'raw' / 'aips2025_source'


def source_record(path, line_ranges):
    lines = path.read_text(errors='replace').splitlines()
    return {'path': str(path.resolve()), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
            'evidence': [{'start_line': a, 'end_line': b,
                          'text': '\n'.join(f'{i}: {lines[i-1]}' for i in range(a, b+1))}
                         for a, b in line_ranges]}


def shift_sin(ra, dec, source_ra, source_dec):
    """Direct mathematical transcription of ObitSkyGeomShiftSIN, zero rotation."""
    ra, dec, source_ra, source_dec = np.deg2rad([ra, dec, source_ra, source_dec])
    east = np.cos(source_dec)*np.sin(source_ra-ra)
    north = np.sin(source_dec)*np.cos(dec)-np.cos(source_dec)*np.sin(dec)*np.cos(source_ra-ra)
    return 2*np.pi*np.array([east, north, np.sqrt(1-east*east-north*north)-1])


def main():
    receipt = json.loads((SOURCE / 'SKY_SOURCE_RECEIPT.json').read_text())
    result = {
        'audit_scope': 'Physical east/north Fourier handedness, independent of BHSM counterpart coordinates.',
        'native_visibility_convention': 'AIPS/UVFITS; original FITS-IDI correlations conjugated, UVW preserved.',
        'physical_transverse_model': 'exp(+2*pi*i*(u*l+v*m))',
        'required_action': 'Correct sky model and adjoint imaging; do not change native calibrated arrays.',
        'obit_commit': receipt['commit'],
        'sources': [
            source_record(SOURCE/'ObitSkyGeom.c', [(166,204)]),
            source_record(SOURCE/'ObitUVDesc.c', [(734,747),(777,785)]),
            source_record(SOURCE/'ObitSkyModel.c', [(1714,1718),(1963,1982),(2480,2515),(2793,2802),(2824,2839)]),
            source_record(SOURCE/'ObitTableCCUtil.c', [(674,679)]),
            source_record(RAW/'.__31DEC25__Q__SUB__NOTST__VISDFT.FOR', [(141,145),(548,560),(691,700)]),
            source_record(RAW/'.__31DEC25__Q__DEV__PSAP__QXXPTS.FOR', [(103,127)]),
            source_record(RAW/'.__31DEC25__APL__SUB__SHISIN.FOR', [(33,65)]),
        ],
        'notes': [
            'AIPS QXXPTS negative-coefficient header comment conflicts with the positive runtime VISDFT caller.',
            'Negative RA image pixel increment is not negative physical east: CC offset divided by CDELT gives pixel displacement.',
            'All old negative-exponent counterpart fits and maps are superseded for sky-position inference.',
            'Synthetic injection recovery using the same erroneous forward and inverse convention cannot detect a sky-sign mistake.',
            'Absolute astrometric translation and correlator averaging centre are separate from handedness.',
            'AIPS general spherical helper SHISIN agrees with Obit on all three coefficients +2pi*(l,m,n-1).',
            'The isolated AIPS VISDFT SMODEL point branch has an opposite w coefficient; do not import that branch discrepancy into the general spherical geometry.'
        ]
    }
    # Deliberately simple artificial sky points, unrelated to any target prediction.
    ra0, dec0 = 63.6571958333, 5.57861166667
    tests = []
    for name, dra, ddec, uvw in [
        ('one_arcsec_east', 1/(3600*np.cos(np.deg2rad(dec0))), 0, [50000,0,0]),
        ('one_arcsec_north', 0, 1/3600, [0,50000,0]),
        ('at_reference', 0, 0, [50000,25000,10000])]:
        phase_vector = shift_sin(ra0,dec0,ra0+dra,dec0+ddec)
        phase = float(np.dot(uvw,phase_vector))
        runtime = complex(np.cos(phase),np.sin(phase))
        plus = np.exp(1j*phase)
        minus = np.exp(-1j*phase)
        tests.append({'name':name,'phase_radians':phase,
                      'runtime_model_real_imag':[runtime.real,runtime.imag],
                      'plus_error':float(abs(runtime-plus)),
                      'minus_error':float(abs(runtime-minus))})
    result['artificial_coordinate_tests'] = tests
    assert tests[0]['runtime_model_real_imag'][1] > .99
    assert tests[1]['runtime_model_real_imag'][1] > .99
    assert max(t['plus_error'] for t in tests) < 1e-14
    response_path = HERE.parent/'injection'/'response.py'
    spec = importlib.util.spec_from_file_location('audited_response',response_path)
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    result['corrected_response_selfcheck'] = module.check_response()
    result['corrected_response_sha256'] = hashlib.sha256(response_path.read_bytes()).hexdigest()
    result['instrument_sky_response'] = {
        'frequency': 'sinc(channel_width_Hz*(CL_delay_difference_seconds+sky_differential_delay_seconds))',
        'time': 'sinc(integration_seconds*(CL_rate_Hz+sky_differential_rate_Hz))*stored_rate_decorrelation_factor',
        'reason': 'Imported AIPS instrumental phase and positive physical sky phase add before the native averaging integral; calibration removes the instrumental central phase only.'}
    (HERE/'SKY_HANDEDNESS_AUDIT.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'transverse_sign':'positive','test_errors':[t['plus_error'] for t in tests],
                      'response_check':result['corrected_response_selfcheck']},indent=2))


if __name__ == '__main__':
    main()
