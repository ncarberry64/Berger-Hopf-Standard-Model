"""Model-independent target key and positive-cell duplicate audit.

Does not modify visibilities or choose a sky model. In particular, rows with
complementary nonzero IF/channel coverage are not discarded as duplicates.
"""
from pathlib import Path
from contextlib import ExitStack
import json,time,itertools,numpy as np
from astropy.io import fits
HERE=Path(__file__).resolve().parent
DTYPE=np.dtype([('milliseconds','<i8'),('baseline','<i4'),('freqid','<i4'),('file','<i2'),('row','<i4')])
def main():
    started=time.time();files=[HERE/f'gw019a_1_1.IDI{i}' for i in range(1,19)]
    assert all(p.exists() for p in files),'All18 checksum-verified final files required'
    arrays=[];file_info=[]
    with ExitStack() as stack:
        hdus={i:stack.enter_context(fits.open(p,memmap=True)) for i,p in enumerate(files,1)}
        for i,h in hdus.items():
            data=h['UV_DATA'].data
            target_ids=[int(r['SOURCE_ID']) for r in h['SOURCE'].data if str(r['SOURCE']).strip()=='MG0414']
            selected=np.flatnonzero(np.isin(data['SOURCE_ID'],target_ids))
            seconds=(data['DATE'][selected]-2454624.5)*86400+data['TIME'][selected]*86400
            ms=np.rint(seconds*1000).astype(np.int64)
            base=data['BASELINE'][selected].astype(np.int32)
            a=np.empty(len(selected),dtype=DTYPE);a['milliseconds']=ms;a['baseline']=base
            a['freqid']=data['FREQID'][selected];a['file']=i;a['row']=selected;arrays.append(a)
            file_info.append({'file':files[i-1].name,'source_ids':target_ids,'target_rows':len(selected),
                              'target_autocorrelation_rows':int(np.count_nonzero(base//256==base%256)),
                              'maximum_timestamp_rounding_seconds':float(abs(seconds-ms/1000).max())})
        keys=np.concatenate(arrays);del arrays
        keys.sort(order=['milliseconds','baseline','freqid','file','row'])
        same=(keys['milliseconds'][1:]==keys['milliseconds'][:-1])&(keys['baseline'][1:]==keys['baseline'][:-1])&(keys['freqid'][1:]==keys['freqid'][:-1])
        starts=np.flatnonzero(np.r_[True,~same]);ends=np.r_[starts[1:],len(keys)]
        sizes=ends-starts;duplicates=np.flatnonzero(sizes>1);groups=[]
        for group_index in duplicates:
            rows=keys[starts[group_index]:ends[group_index]];members=[];values=[];geometries=[]
            for r in rows:
                data=hdus[int(r['file'])]['UV_DATA'].data;row=data[int(r['row'])]
                flux=row['FLUX'][0,0].astype(float);values.append(flux)
                geometries.append(np.array([row['UU--SIN'],row['VV--SIN'],row['WW--SIN'],row['INTTIM']],float))
                good=flux[...,2]>0
                members.append({'file':int(r['file']),'row_zero_based':int(r['row']),
                                'positive_cells_per_IF':good.sum(axis=(1,2)).tolist(),
                                'positive_parallel_cells_per_IF':good[:,:,:2].sum(axis=(1,2)).tolist(),
                                'positive_cell_count':int(good.sum())})
            pairs=[]
            for j,k in itertools.combinations(range(len(values)),2):
                x,y=values[j],values[k];gx=x[...,2]>0;gy=y[...,2]>0;overlap=gx&gy
                identical=bool(np.array_equal(x[overlap],y[overlap]))
                kind='disjoint_complementary_positive_cells' if not overlap.any() else ('identical_positive_overlap' if identical else 'conflicting_positive_overlap')
                pairs.append({'members':[j,k],'classification':kind,'positive_overlap_cells':int(overlap.sum()),
                              'positive_overlap_per_IF':overlap.sum(axis=(1,2)).tolist(),
                              'left_only_positive_cells':int((gx&~gy).sum()),'right_only_positive_cells':int((gy&~gx).sum()),
                              'maximum_positive_overlap_real_imag_difference':float(abs(x[overlap,:2]-y[overlap,:2]).max()) if overlap.any() else None,
                              'maximum_positive_overlap_weight_difference':float(abs(x[overlap,2]-y[overlap,2]).max()) if overlap.any() else None,
                              'geometry_and_inttime_equal':bool(np.array_equal(geometries[j],geometries[k])),
                              'maximum_UVW_seconds_difference':float(abs(geometries[j][:3]-geometries[k][:3]).max()),
                              'inttime_seconds_difference':float(abs(geometries[j][3]-geometries[k][3]))})
            union=np.logical_or.reduce([x[...,2]>0 for x in values])
            groups.append({'milliseconds_since_JD2454624p5':int(rows[0]['milliseconds']),'baseline':int(rows[0]['baseline']),
                           'freqid':int(rows[0]['freqid']),'multiplicity':len(rows),'members':members,'pairs':pairs,
                           'union_positive_cells_per_IF':union.sum(axis=(1,2)).tolist()})
        classes={c:sum(p['classification']==c for g in groups for p in g['pairs']) for c in ['disjoint_complementary_positive_cells','identical_positive_overlap','conflicting_positive_overlap']}
        duplicate_rows=np.concatenate([keys[starts[g]:ends[g]] for g in duplicates]) if len(duplicates) else np.empty(0,dtype=DTYPE)
        np.savez_compressed(HERE/'RAW_DUPLICATE_ROW_KEYS.npz',records=duplicate_rows)
        out={'scope':'Raw sourceMG0414 time/baseline/FREQID keys; no calibrated data, model, or counterpart coordinates read',
             'key_definition':'Source-selected DATE+TIME rounded to nearest1ms, baseline integer and FREQID; half-second1s-integration timestamps are preserved',
             'all18_files_present':True,'total_target_rows':len(keys),'unique_target_keys':len(starts),
             'duplicate_key_groups':len(groups),'duplicate_extra_rows':int((sizes-1).sum()),'maximum_multiplicity':int(sizes.max()),
             'pair_classifications':classes,'file_info':file_info,'groups':groups,
             'merge_rule':'Never drop an entire repeated key blindly. Merge disjoint positive-weight cells; identical positive-overlap cells may be counted once only when geometry/INTTIM agree. Conflicting positive cells require explicit provenance/calibration review and are not silently averaged or discarded. Invalid/missing cells are not zero-intensity measurements.',
             'original_files_modified':False,'elapsed_seconds':time.time()-started}
        (HERE/'RAW_DUPLICATE_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n')
        print(json.dumps({k:out[k] for k in ['total_target_rows','unique_target_keys','duplicate_key_groups','duplicate_extra_rows','maximum_multiplicity','pair_classifications','elapsed_seconds']},indent=2))
if __name__=='__main__':main()
