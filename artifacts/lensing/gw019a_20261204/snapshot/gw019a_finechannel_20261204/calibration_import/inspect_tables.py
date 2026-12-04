from pathlib import Path
import json
import numpy as np
from astropy.io import fits

BASE=Path(__file__).resolve().parent
OLD=BASE.parent.parent/'gw019a_counterpart_test_20261204/archive'
paths=[OLD/'gw019a.tasav.FITS.gz', BASE.parent/'raw/gw019a_1_1.IDI18']
result={}
def conv(x):
    if isinstance(x,np.ndarray):return x.tolist()
    if isinstance(x,np.generic):return x.item()
    return x
for p in paths:
    if not p.exists():continue
    hs=fits.open(p,memmap=True)
    out=[]
    for h in hs:
        item={'name':h.name,'version':h.header.get('EXTVER'), 'shape':None if h.data is None else h.data.shape}
        if isinstance(h, fits.BinTableHDU):
            item['columns']=[{'name':c.name,'format':c.format,'unit':c.unit,'dim':c.dim} for c in h.columns]
            keys=['RDATE','REF_DATE','REF_FREQ','REF_PIXL','NO_CHAN','NO_BAND','NO_STKD','STK_1','CHAN_BW','NO_POL','NO_IF','NO_ANT','TABREV','EXTVER']
            item['meta']={}
            for k in keys:
                if k in h.header:
                    try:item['meta'][k]=h.header[k]
                    except Exception:item['meta'][k]='UNPARSEABLE'
            n=min(3,len(h.data))
            item['samples']=[{c:conv(h.data[c][i]) for c in h.columns.names if c not in ['FLUX']} for i in range(n)]
            if h.name in ['AIPS AN','AIPS SU','ARRAY_GEOMETRY','SOURCE']:
                item['all_rows']=[{c:conv(h.data[c][i]) for c in h.columns.names} for i in range(len(h.data))]
        out.append(item)
    result[p.name]=out
    hs.close()
(BASE/'TABLE_INVENTORY.json').write_text(json.dumps(result,indent=2,default=str))
for f,hs in result.items():
    print(f)
    for h in hs:
        print(h['name'],h['version'],h['shape'],h.get('meta',{}))
        if h['name'] in ['AIPS CL','AIPS BP','AIPS FG','UV_DATA']:
            print(h.get('columns'));print(str(h.get('samples'))[:4000])
