"""Document and emulate official ZUVPAK/ZUVXPN arithmetic; source data unchanged."""
from pathlib import Path
import json,hashlib,numpy as np,requests
from astropy.io import fits
HERE=Path(__file__).resolve().parent
SOURCE=HERE/'aips2025_source'
def roundtrip(data):
    # Mirrors Fortran REAL and integer assignment, without byte packing.
    v=np.asarray(data,dtype=np.float32);positive=v[...,2]>0
    maxweight=np.max(np.where(positive,v[...,2],0))
    maxcomponent=np.max(np.where(positive[...,None],abs(v[...,:2]),0))
    step=np.float32(maxcomponent/np.float32(32760))
    inverse=np.float32(1)/step if step>np.float32(1e-10) else np.float32(1)
    scaled=v[...,:2]*inverse
    integer=np.trunc(scaled+np.copysign(np.float32(.5),scaled)).astype(np.int32)
    out=np.zeros_like(v)
    out[...,:2]=np.where(positive[...,None],integer*step,0)
    out[...,2]=np.where(positive,maxweight,0)
    return out,step,maxweight,maxcomponent
def main():
    receipts=json.loads((SOURCE/'RECEIPT.json').read_text())
    url='https://www.aips.nrao.edu/31DEC25/31DEC25.tar.gz.md5sum'
    response=requests.get(url,timeout=(20,30));response.raise_for_status()
    (SOURCE/'31DEC25.tar.gz.md5sum').write_bytes(response.content)
    expected=response.text.split()[0];assert expected==receipts['md5']
    receipts.update(published_md5=expected,published_md5_match=True,checksum_url=url,checksum_headers=dict(response.headers))
    (SOURCE/'RECEIPT.json').write_text(json.dumps(receipts,indent=2)+'\n')
    with fits.open(HERE/'gw019a_1_1.IDI13',memmap=True) as h:
        row=h['UV_DATA'].data[11850];data=row['FLUX'][0,0].astype(np.float32)
        expanded,step,maxweight,maxcomponent=roundtrip(data)
        good=data[...,2]>0;maxloc=np.unravel_index(np.argmax(np.where(good[...,None],abs(data[...,:2]),0)),data[...,:2].shape)
        differences=abs(expanded[...,:2]-data[...,:2])
        ifstats=[]
        for k in range(8):
            select=good[k]
            ifstats.append({'IF':k+1,'positive_cells':int(select.sum()),
                            'maximum_quantization_error_per_real_or_imag':float(differences[k][select].max()) if select.any() else None,
                            'maximum_input_component':float(abs(data[k,:,:,:2][select]).max()) if select.any() else None,
                            'LL_positive_cells':int(good[k,:,1].sum()),
                            'LL_real_imag_RMS_error':float(np.sqrt(np.mean(differences[k,:,1][good[k,:,1]]**2))) if good[k,:,1].any() else None})
        example={'file':'gw019a_1_1.IDI13','row_zero_based':11850,'baseline':int(row['BASELINE']),
                 'source_id':int(row['SOURCE_ID']),'JD':float(row['DATE']+row['TIME']),
                 'max_weight':float(maxweight),'max_abs_real_or_imag':float(maxcomponent),'quantization_step':float(step),
                 'scale_setting_cell_zero_based_IF_channel_pol_component':list(map(int,maxloc)),
                 'scale_setting_cell_weight':float(data[maxloc[:3]][2]),'by_IF':ifstats}
    sourcefiles=[SOURCE/'.__31DEC25__APL__DEV__ZUVPAK.FOR',SOURCE/'.__31DEC25__APL__DEV__ZUVXPN.FOR']
    out={'primary_source_tar':receipts,'source_file_hashes':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sourcefiles},
         'code_copyright_years':[1995,1998],'historical_2009_byte_identity_verified':False,
         'historical_access_note':'2009 checksum RETR returned FTP550Permission denied; that resource was not accessed by alternate means.',
         'scalar_weight':'maximum positive input cell weight over the complete correlation row',
         'scale':'maximum absolute real or imaginary component among positive-weight cells, divided by32760',
         'quantization':'Fortran REAL float32 scaling followed by integer truncation of scaled_component+SIGN(0.5,scaled_component): nearest ties away fromzero',
         'flagging':'Nonpositive-weight cells packed as magic integer-32767 and expanded to real=imag=weight=0',
         'unpack_weight':'Every positive cell gets the single rowmaximum weight; original percellweight differences are lost',
         'positive_weight_threshold_for_scale':'strictly>0; a tiny weight still contributes fully toMAXVIS',
         'low_scale_edge':'SCL reciprocal is used only if storedstep>1e-10; otherwise scaling multiplier1',
         'example':example,'application':'Emulation is a validation of legacy compression effects; retain original native fine-channel values and weights for science recalibration.'}
    (HERE/'AIPS_COMPRESSION_AUDIT.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({'checksum_verified':True,'example':example},indent=2))
if __name__=='__main__':main()
