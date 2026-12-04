"""Counterpart injections through repeated extended-sky and gain estimation.

Uses an explicit saved fine-channel subset. It does not claim full-dataset
equivalence, polarization calibration, or identification of original q.
"""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import sys
import time
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/'extended'))
import solver
from response import compact_response, check_response
from linear_profile import ProfileOperator, check_profile


def serializable(value):
    if isinstance(value, np.ndarray): return serializable(value.tolist())
    if isinstance(value, np.generic): return serializable(value.item())
    if isinstance(value, float) and not np.isfinite(value): return None
    if isinstance(value, dict): return {k: serializable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)): return [serializable(v) for v in value]
    return value


def load_targets():
    protocol = json.loads((HERE/'PROTOCOL.json').read_text())
    roots = HERE.parents[1]
    previous = roots/'gw019a_counterpart_test_20261204/registration'
    table = json.loads((previous/'STACEY2020_TABLE1.json').read_text())['records']
    origin = np.array(next(r['east_north_arcsec'] for r in table if r['image']=='A1' and r['component']=='I'))
    cores = {r['image']: np.array(r['east_north_arcsec'])-origin for r in table if r['component']=='I'}
    main = [r for r in protocol['targets'] if r['registration']=='global_Bp_to_BI']
    rows = []
    for r in main:
        rows.append(dict(label=r['image']+'-ordinary', image=r['image'], kind='primary',
                         position=r['position_east_north_arcsec_from_A1I'],
                         ratio=r['conditional_ordinary_over_q']))
    # Controls have the same angular distance from I as each ordinary target.
    for r in main:
        pos = np.array(r['position_east_north_arcsec_from_A1I'])
        center = cores[r['image']]
        for degrees in (120, 240):
            angle = np.deg2rad(degrees)
            rotation = np.array([[np.cos(angle), -np.sin(angle)], [np.sin(angle), np.cos(angle)]])
            rows.append(dict(label=f"{r['image']}-control{degrees}", image=r['image'], kind='control',
                             position=(center+rotation@(pos-center)).tolist(), ratio=r['conditional_ordinary_over_q']))
    comparison = json.loads((previous/'CATALOG_COMPARISON.json').read_text())
    case = next(c for c in comparison['cases'] if c['floor_mas']==0 and c['registration']=='global_Bp_to_BI')
    affected = [dict(label=r['image']+'-affected-q', image=r['image'], kind='affected_q',
                     position=(np.array(r['affected_east_north_arcsec'])-origin).tolist())
                for r in case['images'] if r['image']!='B']
    return protocol, rows, affected


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data', default=str(HERE.parent/'extended/BASELINE_DATA.npz'))
    parser.add_argument('--baseline', default=str(HERE.parent/'extended/BASELINE_FIT.npz'))
    parser.add_argument('--summary', default=str(HERE.parent/'extended/BASELINE_SUMMARY.json'))
    parser.add_argument('--mode', choices=['smoke', 'full'], default='full')
    parser.add_argument('--output', default=str(HERE))
    parser.add_argument('--synthetic', action='store_true')
    parser.add_argument('--flux-reference', help='Previously frozen RUN_CONFIGURATION.json supplying fixed positive test flux references; not a new q measurement.')
    args = parser.parse_args()
    started = time.time()
    output = Path(args.output); output.mkdir(parents=True, exist_ok=True)
    data = dict(np.load(args.data))
    baseline = dict(np.load(args.baseline))
    summary = json.loads(Path(args.summary).read_text())
    protocol = copy.deepcopy(summary['fixed_protocol'])
    if protocol.get('gain_family','phase_only') != 'phase_only':
        raise ValueError('This cached-weight recovery driver is validated for phase-only gains; amplitude gains need case-specific transformed weights.')
    protocol['selected_lambda'] = summary['chosen_lambda']
    seed = summary.get('initialization_seed', 20261204)
    context = solver.prepare(data, protocol)
    frozen, targets, affected = load_targets()
    center = protocol.get('averaging_center_arcsec', [0., 0.])
    kernels = np.column_stack([compact_response(data, r['position'], averaging_center_arcsec=center) for r in targets])
    valid = baseline['valid_sample_gains'].astype(bool)
    weight = data['weight']*valid
    operator = ProfileOperator(weight, context['matrix'], kernels)
    base_coefficients = operator.fit(baseline['corrected_vis'])
    test_mask = (context['masks']['test_baselines']|context['masks']['test_scans'])&valid
    hold_operator = ProfileOperator(data['weight']*test_mask, context['matrix'], kernels)
    base_hold = hold_operator.fit(baseline['corrected_vis'])
    q_kernels = np.column_stack([compact_response(data, r['position'], averaging_center_arcsec=center) for r in affected])
    q_operator = ProfileOperator(weight, context['matrix'], np.column_stack((kernels[:, :3], q_kernels)))
    q_coefficients = q_operator.fit(baseline['corrected_vis'])

    core = {image: float(sum(amplitude for atom, amplitude in zip(context['basis'], baseline['source_amplitudes'])
                            if atom['image']==image and atom['anchor']=='I' and atom['kind']=='published_component'))
            for image in ['A1', 'A2', 'B', 'C']}
    if args.flux_reference:
        core=json.loads(Path(args.flux_reference).read_text())['fitted_I_core_flux_reference']
    if any(core[image]<=0 for image in ['A1','A2','C']):
        raise ValueError('A fitted I-anchor has zero flux, so it cannot define an injection. Supply a frozen positive --flux-reference and retain the q-identification limitation.')
    cases = [dict(label='zero-repeat', entries=[])]
    fractions = [1.0] if args.mode=='smoke' else [.1, 1.0]
    for index in range(3):
        for fraction in fractions:
            r = targets[index]
            flux = fraction*core[r['image']]*r['ratio']
            cases.append(dict(label=f"{r['label']}-qfraction{fraction}", entries=[dict(index=index, flux=flux, fwhm_mas=0.)]))
    if args.mode=='full':
        for index in range(3, len(targets)):
            r = targets[index]
            cases.append(dict(label=r['label'], entries=[dict(index=index, flux=.1*core[r['image']]*r['ratio'], fwhm_mas=0.)]))
        for index in range(3):
            r = targets[index]
            cases.append(dict(label=r['label']+'-extended5mas', entries=[dict(index=index, flux=.1*core[r['image']]*r['ratio'], fwhm_mas=5.)]))
        for fraction in fractions:
            cases.append(dict(label=f'all-three-qfraction{fraction}', entries=[dict(index=i, flux=fraction*core[r['image']]*r['ratio'], fwhm_mas=0.) for i, r in enumerate(targets[:3])]))

    manifest = {'classification': 'Conditional repeated calibration/injection diagnostic on explicit fine-channel sample',
                'synthetic_fixture': args.synthetic,
                'original_q_identified': False, 'all_native_samples_used': False,
                'initialization_seed': seed, 'protocol': protocol,
                'source_data': str(Path(args.data).resolve()),
                'source_data_sha256': hashlib.sha256(Path(args.data).read_bytes()).hexdigest(),
                'baseline_summary': summary, 'numerical_checks': {'response': check_response(), 'profile': check_profile()},
                'targets': targets, 'fitted_I_core_flux_reference': core,
                'frozen_flux_reference_file': args.flux_reference,
                'flux_reference_scope': 'Sum of fitted I-anchored Gaussian atoms; q/I fraction is a scenario, not a measured q fraction.',
                'baseline_signed_amplitudes': base_coefficients,
                'baseline_held_out_signed_amplitudes': base_hold,
                'profile_information': operator.information, 'profile_rank': operator.rank,
                'profile_retained_norm_fraction': operator.retained_norm_fraction,
                'q_identifiability': {'targets': targets[:3]+affected, 'signed_coefficients': q_coefficients,
                                     'rank': q_operator.rank, 'retained_norm_fraction': q_operator.retained_norm_fraction,
                                     'physical_identification_established': False},
                'cases': [], 'gain_family': 'As specified in extended solver protocol; saved initial CL/BP operator stays fixed.'}
    (output/'RUN_CONFIGURATION.json').write_text(json.dumps(serializable(manifest), indent=2)+'\n')
    outpath = output/f'RECOVERY_{args.mode.upper()}.json'
    for case in cases:
        sky = np.zeros(len(data['vis']), complex)
        injected = np.zeros(len(targets))
        for entry in case['entries']:
            index, flux = entry['index'], entry['flux']
            if entry['fwhm_mas']:
                response = compact_response(data, targets[index]['position'], entry['fwhm_mas'], center)
            else:
                response = kernels[:, index]
            sky += flux*response
            injected[index] += flux
        altered = dict(data)
        # J_residual multiplies injected sky before the new target gain solve.
        altered['vis'] = data['vis']+baseline['gain_factors']*sky
        fitted = solver.fit(altered, protocol, seed, prepared=context)
        changed_valid = int(np.count_nonzero(fitted['valid_sample_gains']!=valid))
        measured = operator.fit(fitted['corrected_vis'])
        held = hold_operator.fit(fitted['corrected_vis'])
        delta = measured-base_coefficients
        held_delta = held-base_hold
        recovery = np.divide(delta, injected, out=np.full(len(targets), np.nan), where=injected!=0)
        held_recovery = np.divide(held_delta, injected, out=np.full(len(targets), np.nan), where=injected!=0)
        zero_change = float(np.max(np.abs(fitted['corrected_vis']-baseline['corrected_vis']))) if not case['entries'] else None
        record = {'label': case['label'], 'entries': case['entries'], 'input_fluxes': injected,
                  'signed_recovered_amplitudes': measured, 'amplitude_change': delta,
                  'recovered_fraction': recovery, 'held_out_recovered_fraction': held_recovery,
                  'gain_validity_changes': changed_valid, 'zero_repeat_max_visibility_difference': zero_change,
                  'relative_gain_product_rms_change': float(np.sqrt(np.sum(weight*np.abs(fitted['gain_factors']-baseline['gain_factors'])**2)/weight.sum())),
                  'validation_metrics': fitted['validation_metrics'], 'trace': fitted['trace'],
                  'elapsed_s': time.time()-started}
        manifest['cases'].append(record)
        outpath.write_text(json.dumps(serializable(manifest), indent=2, allow_nan=False)+'\n')
        print(json.dumps(serializable({'completed': case['label'], 'recovery': recovery, 'held_recovery': held_recovery,
                                      'zero_repeat': zero_change, 'elapsed_s': time.time()-started})), flush=True)
    print('Complete', outpath, flush=True)


if __name__=='__main__':
    main()
