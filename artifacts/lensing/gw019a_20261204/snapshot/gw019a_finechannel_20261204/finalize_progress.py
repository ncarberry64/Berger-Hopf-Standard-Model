"""Summarize corrected GW019A progress without modifying frozen predictions."""
from pathlib import Path
import hashlib,json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent


def read(path):return json.loads((ROOT/path).read_text(encoding='utf-8'))


def main():
    frozen=ROOT.parent/'mg0414_mode_transfer_20261204/forecast/RESOLVED_BRANCH_DIAGNOSTIC.json'
    digest=hashlib.sha256(frozen.read_bytes()).hexdigest()
    assert digest=='5320c453e94b8c3928a7c065957843a7d1db04f9dfe2a002f9a38bdb3f99968d'
    h0=read('extended/POSITIVE_SKY_SUMMARY.json')
    h1=read('injection/positive_sky_hypothesis/HYPOTHESIS_RECOVERY.json')
    large=read('injection/positive_sky600k_hypothesis/HYPOTHESIS_RECOVERY.json')
    recovery=read('injection/positive_sky_recovery/RECOVERY_FULL.json')
    forecast=next(x for x in json.loads(frozen.read_text())['cases'] if x['floor_mas']==0.)
    prediction=[]
    for row in forecast['images']:
        east,north=row['ordinary_offset_from_affected_east_north_mas']
        prediction.append(f"  {row['image']:<3} {east:>10.3f} {north:>10.3f} {row['mode_separation_mas']:>10.3f} {row['ordinary_to_affected_flux_ratio_equal_emission_transmission']:>10.3f}")
    observed=h1['cases'][0]['amplitudes'];observed_large=large['cases'][0]['amplitudes']
    zero=next(c for c in recovery['cases'] if c['label']=='zero-repeat')['zero_repeat_max_visibility_difference']
    strong=[c['recovered_fraction'] for c in h1['cases'] if c['case'] in ['all_0p35','all_1p0']]
    status={
        'date':'2026-12-04','scope':'Research progress; no manuscript revision or new physical prediction claim',
        'result':'Corrected, reproducible conditional counterpart test; no established counterpart detection or predictive advantage',
        'all_18_original_IDI_retrieved_and_published_MD5_verified':True,
        'native_channel_calibration_reconstructed':True,
        'native_target_chunks':148,'native_target_rows':1319414,
        'fine_channel_H0_and_H1_gain_source_injection_tests_run':True,
        'source_training_samples_primary':300000,'sample_stability_samples':600000,
        'all_native_samples_used_for_gain_training':False,
        'full_native_IF1to6_evaluation_samples':64212198,
        'full_native_samples_with_supported_target_gains':51878048,
        'positive_AIPS_sky_phase_verified_from_primary_sources':True,
        'prior_negative_sky_physical_results_superseded':True,
        'strong_H1_tested_injection_recovery_range':[float(np.min(strong)),float(np.max(strong))],
        'strongest_simultaneous_H0_case_reached_iteration_cap':True,
        'zero_injection_repeat_max_visibility_difference':zero,
        'actual_counterpart_detection_validated':False,
        'actual_ordinary_over_q_brightness_ratios_validated':False,
        'calibrated_physical_upper_limits_derived':False,
        'original_q_identified_at_1p6GHz':False,
        'physical_mode_population_derived':False,
        'predictive_advantage_established':False,
        'new_comparison_against_standard_lens_mass_models':False,
        'frozen_forecast_changed':False,'frozen_forecast_sha256':digest,
        'manuscript_changed':False,
        'primary_results':['extended/POSITIVE_SKY_SUMMARY.json','extended/POSITIVE_SKY600K_SUMMARY.json',
            'extended/POSITIVE_SKY_FULL_NATIVE_EVALUATION.json','extended/POSITIVE_SKY_AMPLITUDE_SUMMARY.json',
            'injection/positive_sky_recovery/RECOVERY_FULL.json',
            'injection/positive_sky_hypothesis/HYPOTHESIS_RECOVERY.json',
            'validation/POSITIVE_SKY_PAIRED_LOSS.json','validation/POSITIVE_SKY600K_PAIRED_LOSS.json'],
    }
    (ROOT/'STATUS.json').write_text(json.dumps(status,indent=2)+'\n')
    report=f"""GW019A FINE-CHANNEL MG0414 TEST — CORRECTED RESEARCH PROGRESS
4 December 2026

OUTCOME

Retrieved and verified all 18 original radio-data files, reconstructed native
channel calibration, fitted extended emission and residual antenna gains,
and ran counterpart injection/recovery through repeated gain AND source fits.
The corrected analysis provides no established counterpart detection or
predictive advantage. It does not yet measure the physical ordinary/q
brightness ratios or provide calibrated physical upper limits.

This is a research progress record. No manuscript or frozen BHSM forecast
was changed. It is not a new head-to-head comparison of lens mass models.

IMPORTANT CORRECTION TO PREVIOUS RADIO RESULTS

The earlier radio modelling used the wrong physical Fourier sky sign for
AIPS/UVFITS. Both primary Obit and official AIPS source establish positive
east/north phase exp(+2*pi*i*[u*l+v*m+w*(n-1)]). The calibration importer had
correctly reproduced archive SPLIT data, but that alone did not establish
physical sky handedness. The A1/A2 pair's approximate symmetry concealed it.

The corrected model changes both the sky phase and the joint instrumental/
sky channel and integration response to SUMS of their delay/rate terms.
The dirty-image adjoint uses the negative exponent. Original native
visibilities remain unchanged. Known B/C plus A1/A2 independently support
the correction; no counterpart position was used to choose it.

All earlier negative-sky physical counterpart results are superseded,
including the preceding averaged-data analysis and this directory's early
BASELINE/STABILITY600K/CONVERGED results. They are retained as provenance,
not as contrary scientific evidence. See SIGN_CORRECTION_NOTICE.txt and
calibration_import/SKY_HANDEDNESS_AUDIT.txt. Only POSITIVE_SKY and
injection/positive_sky* outputs support this report.

DATA AND RECALIBRATION

Public EVN/JIVE experiment GW019A, 7 June 2008:
https://doi.org/10.48717/f7vn-s471
https://archive.jive.nl/exp/GW019A_080607/

18 original FITS-IDI files total 30,815,000,640 bytes. Every file matches the
published MD5 checksum; local SHA256 and HTTP receipts are retained.
Native data contain sixteen 0.5 MHz channels per band and 1-second samples.
The reconstruction applies archived CL3/BP1/FG1 with validated antenna/time
mapping, raw FITS-IDI conjugation, delay/rate-aware interpolation and finite
integration rate restoration. Raw-to-SPLIT conjugation is a FILE-convention
conversion and must not be confused with the separate physical sky sign.

148 bounded calibrated chunks contain 1,319,414 usable RR/LL target rows
(about 5.99 GB locally). A primary-code compression control reproduces
574,726 archived averaged cells with pooled relative complex RMS6.03e-5.
Eleven flag disagreements are conservative exclusions near an invalid
calibration boundary. There are no unmatched positive calibrated rows.

The old AIPS compression uses a single maximum positive weight and a shared
16-bit complex scale per row. A tiny-weight corrupt cell can therefore
become greatly overweighted and degrade quantization of healthy cells.
The new native stream preserves original cell precision and propagates
relative variances through the full CL/BP/rate correction. The 199 repeated
raw boundary records have complementary populated cells, not conflicting
positive overlaps; both contributions are retained without double counting.

PHYSICAL MEASUREMENT RESPONSE AND NOISE

The response includes per-hand instrumental residual delays/rates, physical
sky geometry, native channel averaging and integration averaging, then forms
I=(RR+LL)/2. Equal incident parallel-hand powers are assumed for injections.
Independent actual-geometry time/frequency quadrature agrees with the corrected
response within7.79e-7 absolute and8.02e-7 relative on tested nonzero responses.
The adopted general AIPS spherical W convention agrees with Obit; an isolated
historical point-model branch differs. Its measured weighted kernel effect
is about0.63% at B and0.59% at C, not a measured flux bias.

The empirical Stokes-I component variance normalization is approximately
2.07e-6 divided by the harmonic relative weight. Noise has modest adjacent
channel and RR/LL correlations, baseline-dependent variance and heavy tails.
Channel averaging adds about21% central variance relative to an independent-
channel formula. Consequently nominal diagonal weights alone cannot supply
Gaussian detection significance or reliable upper limits.

EXTENDED SOURCE AND GAIN FIT

The source uses58 nonnegative Gaussian atoms at independently published
component positions and intermediate jet positions, with a sky-gradient
smoothness penalty. Flagged/duplicated printed catalogue entries are retained
in provenance and excluded as independent anchors. No BHSM counterpart is
used to build this baseline source model or select regularization.

Training selects regularization0.01. Residual phase gains are per antenna,
120-second interval and band, with connected-graph checks. Baseline and scan
holdouts are explicit. The primary fit uses a reproducible uniform300,000
native-channel sample; the nested600,000 sample is a sample-size sensitivity,
not an independent replicate. Strict convergence and several source starts
agree; four-image integrated fluxes change by less than0.3% on doubling
the sample. These are source-reconstruction diagnostics, not q fluxes.

The phase-only solution is streamed over64,212,198 valid native IF1-6 samples;
51,878,048 have supported target gains. Whole-data coherent correlation is
about0.932 and held-baseline correlation about0.712. Training was NOT repeated
on all64 million samples. Unsupported temporal interpolation remains flagged.
Only two withheld scan blocks are evaluable and one carries about92% of their
weight, so scan-level results do not establish broad temporal generalization.

A restrained amplitude-plus-phase sensitivity selects the strongest tested
gain prior10; four-image totals change by less than0.9%. The 1st-99th
percentile gain-amplitude range is0.954-1.054 (central98%). The main injection results below use the
phase-only family; the amplitude-family source check is not an independent
amplitude-family counterpart detection test.

UNCHANGED CONDITIONAL COUNTERPART FORECAST

Offsets of the ordinary branch from affected q, in milliarcseconds:
  Image   East mas  North mas  Separation  Fordinary/Faffected
{chr(10).join(prediction)}

The brightness ratios assume equal emitted mode powers and transmission,
no conversion/absorption and transfer of the fitted response across frequency.
The physical BHSM mode populations were not derived by this calculation.
Original q is not separately identified at1.6GHz. I-anchored fitted core flux
is only a scale for injection scenarios, not an established measurement of q.
B's0.168mas mode splitting is unresolved and is not tested as a separate
resolved counterpart. Primary and alternative parent registrations are saved.

INJECTION AND RECOVERY

Synthetic sources are added before the NEW target self-calibration, forward
corrupted by the baseline residual gains. The gains and source are then
refitted from the declared initialization. The original CL/BP operator and
data-quality selection stay fixed. No BHSM lens parameters are refitted.
Zero-injection repetition agrees within{zero:.3g} Jy in the corrected visibilities.

H0 omits counterparts from the calibration sky. Its strong simultaneous
injections can be absorbed into gains/source structure: signed recovery at
the strongest tested level is about-5.9%,21.5%,27.0% for A1,A2,C at the declared
120-iteration cap. That case did not meet the1e-8 convergence tolerance; these
are capped-run diagnostics, not asymptotic recovery fractions. A negative
signed coefficient is not negative physical brightness. This demonstrates
why image absence alone cannot reject the prediction.

H1 permits nonnegative compact flux at all three FROZEN counterpart positions
during calibration, with three deterministic starts selected only by the
development objective. At the two stronger tested levels, actual-data
injected increments recover{100*min(np.ravel(strong)):.1f}%-{100*max(np.ravel(strong)):.1f}%.
At the lower0.07 reference level, A1 recovery is only67.8%; low-flux completeness
is not certified. Extended5mas injections fitted with compact templates also
lose flux. Recovery is conditional on the adopted gain family, source model,
positions, morphology and forward response; it is not false-positive calibration.

ACTUAL COUNTERPART FIT AND HELD-OUT TEST

H1 compact nonnegative coefficients, mJy; THESE ARE NOT DETECTIONS:
  Sample     A1          A2          C
  300k       {observed[0]*1000:.5f}     {observed[1]*1000:.5f}     {observed[2]*1000:.5f}
  600k       {observed_large[0]*1000:.5f}     {observed_large[1]*1000:.5f}     {observed_large[2]*1000:.5f}

Adding the actual counterpart hypotheses changes held-baseline weighted loss
by +0.04695% at300k (worse) and-0.02755% at600k (better). The sign changes and
both scan-block and baseline-block resampling ranges for HELD BASELINES include zero. Identical
H1 fits at rotated control locations do not establish position specificity.
The block calculations condition on the trained models; they are neither a
full refit posterior nor a calibrated physical false-alarm probability.

Thus the real data do not currently establish the predicted counterparts or
an improvement due to them. The small fitted coefficients cannot be promoted
to measured ordinary/q ratios. No calibrated physical upper limit is claimed.
This does not falsify the full BHSM framework; it also does not validate it.

RESEARCH STATUS AND NEXT USE

The achieved progress is a native-data reconstruction, an independently
verified convention correction, empirical noise characterization, extended-
source calibration, and a working full-refit injection/control experiment.
It is not yet the scientific BHSM lensing contribution required for a paper.
The remaining physical issue is identifying the same q emission and fixing
mode populations/transfer independently; deeper limits also need appropriate
morphology and correlated calibration uncertainty. Full-native sufficient-
statistics fitting is a possible numerical extension, not a result claimed here.

PROVENANCE AND REPLAY

raw/FINAL_RAW_VALIDATION.json and raw/DOWNLOAD_MANIFEST.json: archive receipt.
calibration_import/RECALIBRATION_REPORT.txt: exact importer and control.
calibration_import/SKY_HANDEDNESS_AUDIT.txt: primary physical convention.
raw/NOISE_AUDIT.txt and NOISE_AUDIT_RESPONSE.json: independent noise/response.
extended/POSITIVE_SKY_*: corrected source/gain results and sensitivities.
injection/positive_sky_recovery/RECOVERY_FULL.json:18 full-refit scenarios.
injection/positive_sky_hypothesis/HYPOTHESIS_RECOVERY.json:inclusive fits.
validation/POSITIVE_SKY_PAIRED_LOSS_REVIEW.txt: independent controls/uncertainty.
imaging/POSITIVE_SKY_RECOVERY.png: recovery comparison, not a detection plot.
STATUS.json: machine-readable scope and unchanged frozen forecast SHA256.

Public Git packaging should include reviewed source, compact reports/results,
checksums and retrieval/replay instructions. The31GB originals, native chunks,
runtime packages and third-party source archives remain local/retrievable,
not embedded in Git. Original archive data and frozen forecasts are unchanged.

PRIMARY REFERENCES
JIVE GW019A data: https://doi.org/10.48717/f7vn-s471
Published component geometry: https://arxiv.org/abs/2002.07186
AIPS conventions/source links and precise line evidence are in
calibration_import/SKY_HANDEDNESS_AUDIT.txt.
"""
    (ROOT/'RESULT.txt').write_text(report,encoding='utf-8')
    out=ROOT/'imaging';out.mkdir(exist_ok=True)
    fig,axes=plt.subplots(1,3,figsize=(12,4.2),layout='constrained')
    for i,(label,ax) in enumerate(zip(['A1','A2','C'],axes)):
        inclusive=[c for c in h1['cases'] if c['case']!='observed']
        x=np.array([c['input_fluxes'][i] for c in inclusive])*1000
        y=np.array([c['amplitudes'][i]-observed[i] for c in inclusive])*1000
        omitted=[c for c in recovery['cases'] if c['label'].startswith('all-three-')]
        x0=np.array([c['input_fluxes'][i] for c in omitted])*1000
        y0=np.array([c['amplitude_change'][i] for c in omitted])*1000
        maximum=max(x.max(),x0.max())*1.05
        ax.plot([0,maximum],[0,maximum],'--',color='gray',label='Complete recovery')
        ax.plot(x0,y0,'o-',color='#bd4b37',label='Counterparts omitted (120-iteration maximum)')
        ax.plot(x,y,'s-',color='#246898',label='Fixed counterparts included during calibration')
        ax.axhline(0,color='gray',linewidth=.6);ax.set_xlim(0,maximum)
        ax.set_title(label);ax.set_xlabel('Injected flux (mJy)');ax.set_ylabel('Recovered increment (mJy)')
        ax.grid(alpha=.2)
    handles,labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='outside lower center',ncol=1,fontsize=9)
    fig.suptitle('GW019A: injections into actual native-channel data, with gain and source refitting\nCorrected AIPS sky convention; conditional recovery test, not counterpart detection',fontsize=11)
    fig.savefig(out/'POSITIVE_SKY_RECOVERY.png',dpi=180)
    fig.savefig(out/'POSITIVE_SKY_RECOVERY.svg');plt.close(fig)
    print(json.dumps({'status':status['result'],'strong_recovery_range':status['strong_H1_tested_injection_recovery_range'],
                      'forecast_hash_unchanged':True,'report':str(ROOT/'RESULT.txt')}))


if __name__=='__main__':main()
