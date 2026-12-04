"""Transcribe the verified publication and freeze coordinate choices before matching."""
from pathlib import Path
import hashlib,json
import numpy as np
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
source=ROOT/'mg0414_pilot_20261204/catalog/TROTTER2000_TABLE1.json'
cat=json.loads(source.read_text())
old={(r['image'],r['feature']):r for r in cat['records']}
# x west, y north, both arcsec, exactly as printed in Stacey Table 1, PDF p3.
values={
'A1':[
[-.589932,-1.938372,.000005,.000009],[-.60892,-1.92669,.00004,.00008],
[-.58320,-1.91770,.00002,.00005],[-.63538,-1.88383,.00010,.00017]],
'A2':[
[-.723891,-1.53326,.000006,.00001],[-.73902,-1.50852,.00001,.00004],
[-.69423,-1.60586,.00003,.00005],[-.74172,-1.53706,.000016,.00008]],
'B':[
[0.,0.,.00004,.00003],[-.05185,-.02566,.00010,.00007],
[.06236,.03189,.00006,.00010],[-.72623,-.03282,.00030,.00014]],
'C':[
[1.3549,-1.63822,.00002,.00005],[1.3549,-1.61619,.0005,.00005],
[1.34980,-1.66682,.00004,.00013],[1.35486,-1.61619,.00049,.00080]],
}
rows=[]
for image,entries in values.items():
    for component,v in zip(['I','II','III','IV'],entries):
        issue=None
        if image=='B' and component=='IV':issue='Printed x=-0.72623 is inconsistent with plotted compact B field; do not silently change decimal.'
        if image=='C' and component=='IV':issue='Nearly duplicates C-II (separation .04mas), not an independent distinct candidate.'
        rows.append({'image':image,'component':component,'west_north_arcsec':v[:2],
                     'east_north_arcsec':[-v[0],v[1]],'sigma_xy_arcsec':v[2:],
                     'issue':issue,'use_as_independent_candidate':issue is None})
table={'source':'https://arxiv.org/pdf/2002.07186','pdf_page_1_based':3,
       'pdf_sha256':hashlib.sha256((HERE/'Stacey2020_2002.07186.pdf').read_bytes()).hexdigest(),
       'coordinate_frame':'West/north arcsec relative to measured B-I; x sign established from relative RA in Figure1.',
       'formal_uncertainties_only':True,'within_xy_covariance_available':False,
       'shared_reference_covariance_available':False,'flux_table_available':False,
       'table_values_verified_visually_in_pdf':True,'records':rows}
(HERE/'STACEY2020_TABLE1.json').write_text(json.dumps(table,indent=2)+'\n')
registration={
    'date':'2026-12-04',
    'scope':'Conditional cross-frequency/epoch registration; no counterpart used to choose transform',
    'old_data':'1995 VLBA 5GHz p/q/r/s, 1.5x3.5mas beam',
    'new_data':'2008 globalVLBI1.6GHz I/II/III/IV, approximately7x11mas beam',
    'coordinate_operation':'west/north -> east/north with diag(-1,1); no rotation, rescaling or lens-model refit',
    'primary':{'name':'global_Bp_to_BI','formula':'theta_new=theta_old-theta_Bp_old',
               'assumption':'Published bright core I corresponds approximately to old p, and B anchors frame'},
    'retained_sensitivity_cases':[
        {'name':'local_p_to_I','formula':'theta_new_i=theta_old_i-theta_p_old_i+theta_I_new_i',
         'assumption':'Each local published I anchor corresponds to p; removes inter-macroimage core registration differences'},
        {'name':'local_q_to_I','formula':'theta_new_i=theta_old_i-theta_q_old_i+theta_I_new_i',
         'assumption':'Each I instead marks q; explicit alternate parent identification, not an established correspondence'},
    ],
    'unresolved_blend_warning':'I can be a frequency-dependent blend of p and q; listed alternatives are sensitivity endpoints, not a statistical confidence interval.',
    'morphological_crosschecks':['p->I (bright core)','r->III','s->II'],
    'q_correspondence_established':False,
    'background_achromaticity_assumed_for_crossband_test':True,
    'formal_significance_allowed':False,
    'candidate_policy':'Nearest listed feature within the same macroimage; preserve all results; exclude printed B-IV anomaly and non-independent C-IV duplicate from primary candidate list.',
    'nondetection_from_catalog_absence_allowed':False,
    'no_brightness_ratio_measurement_from_this_coordinate_table':True,
}
# Core mapping residuals are a registration diagnostic independent of predicted counterparts.
bp=np.array(old['B','p']['position_mas'])/1000*np.array([-1,1])
diags=[]
for image in values:
    p=np.array(old[image,'p']['position_mas'])/1000*np.array([-1,1])
    q=np.array(old[image,'q']['position_mas'])/1000*np.array([-1,1])
    new_i=np.array([-values[image][0][0],values[image][0][1]])
    checks={}
    for f,component in [('p',0),('r',2),('s',1)]:
        oldpos=np.array(old[image,f]['position_mas'])/1000*np.array([-1,1])
        newpos=np.array([-values[image][component][0],values[image][component][1]])
        checks[f+'->'+['I','II','III','IV'][component]]=(1000*(newpos-(oldpos-bp))).tolist()
    diags.append({'image':image,'p_q_separation_mas':float(np.linalg.norm(p-q)*1000),
                  'new_minus_registered_old_offsets_mas':checks})
registration['independent_registration_diagnostics']=diags
registration['source_hashes']={str(source):hashlib.sha256(source.read_bytes()).hexdigest(),
                              str(HERE/'STACEY2020_TABLE1.json'):hashlib.sha256((HERE/'STACEY2020_TABLE1.json').read_bytes()).hexdigest()}
(HERE/'REGISTRATION_FREEZE.json').write_text(json.dumps(registration,indent=2)+'\n')
print(json.dumps({'registration_sha256':hashlib.sha256((HERE/'REGISTRATION_FREEZE.json').read_bytes()).hexdigest(),
                  'diagnostics':diags},indent=2))
