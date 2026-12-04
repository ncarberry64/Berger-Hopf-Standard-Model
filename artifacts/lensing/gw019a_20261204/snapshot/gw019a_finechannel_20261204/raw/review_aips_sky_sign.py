"""Independent primary-source evidence and data-wide W-phase scale."""
from pathlib import Path
import json, hashlib
import numpy as np

HERE = Path(__file__).resolve().parent
SRC = HERE / 'aips2025_source'
sources = {
    'VISDFT': ('.__31DEC25__Q__SUB__NOTST__VISDFT.FOR', [[144,144],[549,558],[693,699]]),
    'QXXPTS': ('.__31DEC25__Q__DEV__PSAP__QXXPTS.FOR', [[39,42],[116,121]]),
    'SHISIN': ('.__31DEC25__APL__SUB__SHISIN.FOR', [[53,64]]),
    'PRJMAT': ('.__31DEC25__APL__SUB__PRJMAT.FOR', [[71,79]]),
    'P2DMAT': ('.__31DEC25__APL__SUB__P2DMAT.FOR', []),
}
evidence = {}
for key, (filename, ranges) in sources.items():
    path = SRC / filename
    lines = path.read_text(errors='replace').splitlines()
    evidence[key] = {
        'path': str(path), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
        'line_excerpts': [{'start': a, 'end': b, 'text': '\n'.join(lines[a-1:b])} for a,b in ranges]
    }

manifest_path = HERE.parent / 'calibration_import/STREAM_MANIFEST_V2.json'
manifest = json.loads(manifest_path.read_text())
chunks = [c for f in manifest['files'] for c in f['chunks']]
maxw = 0.
for c in chunks:
    with np.load(c['path']) as data:
        maxw = max(maxw, float(np.max(np.abs(data['uvw_seconds'][:,2]))))
nu = float(np.max(manifest['channel_frequency_hz']))
landmarks = np.array([[0.,0.],[.133959,.405112],[-.589932,1.938372],[-1.944832,.300152]])
largest = float(np.max(np.linalg.norm(landmarks,axis=1)))
bounds = []
for label, radius in [('largest published macroimage offset from A1',largest),('conservative three-arcsec field',3.)]:
    r = radius*np.pi/648000.
    phase = 2*np.pi*maxw*nu*r*r/(1+np.sqrt(1-r*r))
    bounds.append({'scope':label, 'radius_arcsec':radius, 'one_w_phase_absolute_bound_radians':phase,
                   'reverse_w_unit_visibility_complex_difference_bound':float(2*np.sin(phase))})

out = {
    'status':'Independent AIPS source confirms positive physical east/north Fourier phase. General spherical SHISIN W coefficient matches positive (n-1).',
    'source_url':'https://www.aips.nrao.edu/31DEC25/31DEC25.tar.gz',
    'receipt':str(SRC/'RECEIPT.json'),
    'historical_limit':'Verified official 2025 source; historical 2008/2009 byte identity has not been established.',
    'runtime_chain':'VISDFT CONST=DG2RAD*TWOPI and positive X/Y coefficients feed QXXPTS, which accumulates +i*sin(PHS).',
    'comment_warning':'QXXPTS header says -2pi coefficients, inconsistent with actual caller. Runtime assignment and sine accumulation establish sign.',
    'spherical_geometry':'SHISIN directly computes physical increasing-RA east l, increasing-Dec north m, n, then returns +2pi*(l,m,n-1). PRJMAT is identity at coincident unrotated tangent points.',
    'isolated_branch_difference':'VISDFT single-component SMODEL branch uses -(sqrt(1-l*l-m*m)-1) for W; do not generalize that special branch to SHISIN/Obit spherical coordinate conventions. P2DMAT additionally handles a special flattened plane and is not the general sky-vector convention.',
    'adopted_kernel':'exp(+2pi*i*(u*l+v*m+w*(n-1))), independently matching Obit source trace and corrected known-quad fits reported by parent agent.',
    'evidence':evidence,
    'w_bound':{'manifest_sha256':hashlib.sha256(manifest_path.read_bytes()).hexdigest(),'all_chunks_scanned':len(chunks),
               'max_abs_w_seconds':maxw, 'max_frequency_hz':nu, 'max_w_wavelengths':maxw*nu,'bounds':bounds,
               'interpretation':'Conservative absolute complex difference per unit point-source flux. Max W and max frequency may occur in different retained samples. This is not a recovered-flux bias or sensitivity claim; fitting can absorb some phase.'},
}
(HERE/'AIPS_SKY_SIGN_REVIEW.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({'max_abs_w_seconds':maxw,'max_w_wavelengths':maxw*nu,'bounds':bounds},indent=2))
