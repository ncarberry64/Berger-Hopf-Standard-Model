"""Aggregate already-verified receipts and metadata; never edits original data."""
from pathlib import Path
import json,collections
HERE=Path(__file__).resolve().parent
names=[f'gw019a_1_1.IDI{i}' for i in range(1,19)]
receipts=[json.loads((HERE/(n+'.receipt.json')).read_text()) for n in names]
inspections=[json.loads((HERE/(n+'.inspection.json')).read_text()) for n in names]
for n,r in zip(names,receipts):
    assert r['published_md5_match'] and r['md5']==r['published_md5']
    assert (HERE/n).stat().st_size==r['bytes']
total=sum(r['bytes'] for r in receipts);assert total==30815000640
assert all(r['fits_verify']=='passed' for r in inspections)
assert all(r['sampled_data_finite'] for r in inspections)
first=inspections[0]
freq_equal=all(r['frequency']==first['frequency'] and r['UV_header']['REF_FREQ']==first['UV_header']['REF_FREQ'] for r in inspections)
source_equal=all(r['sources']==first['sources'] for r in inspections)
assert freq_equal and source_equal
counts=collections.Counter()
for r in inspections:counts.update({str(k):v for k,v in r['source_row_counts'].items()})
audit=json.loads((HERE/'RAW_DUPLICATE_AUDIT.json').read_text())
out={'files':18,'bytes':total,'published_MD5_all_pass':True,'local_SHA256_all_recorded':True,
     'fits_structure_all_pass':True,'sampled_finiteness_all_pass':True,
     'source_tables_identical':source_equal,'frequency_tables_and_reference_identical':freq_equal,
     'raw_UV_rows':sum(r['FLUX_numpy_shape'][0] for r in inspections),'source_row_counts':dict(counts),
     'target_rows':counts['1'],'target_autocorrelation_rows':sum(r['target_autocorrelation_rows'] for r in audit['file_info']),
     'JD_range':[min(r['JD_range'][0] for r in inspections),max(r['JD_range'][1] for r in inspections)],
     'duplicate_target_keys':audit['duplicate_key_groups'],
     'duplicate_crosscorrelation_keys':sum(g['baseline']//256!=g['baseline']%256 for g in audit['groups']),
     'duplicate_autocorrelation_keys':sum(g['baseline']//256==g['baseline']%256 for g in audit['groups']),
     'duplicate_policy':'199 repeated keys all have disjoint complementary positive cells: merge populated cells, never discard whole repeated rows.',
     'complete_receipts':receipts,
     'verification_scope':'Published digest and SHA256 covered every byte during retrieval; structure and metadata checked per file; finiteness uses samples, not full science-quality certification.'}
(HERE/'RAW_FITS_INSPECTION.json').write_text(json.dumps(inspections,indent=2)+'\n')
(HERE/'FINAL_RAW_VALIDATION.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='complete_receipts'},indent=2))
