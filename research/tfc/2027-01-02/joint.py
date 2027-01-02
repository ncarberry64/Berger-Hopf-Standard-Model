"""Scalar action projections on the stored common moving S3.

The default run replays the virtual-work and balance calculations from the
compact independent action moments. Pass --raw STRESS_WORK TRANSFER_WORK
to re-extract those from local spinor, metric and electromagnetic snapshots.
These variables are not a supplied lift to the earlier attachment pair.
"""
from pathlib import Path
import os
for name in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS'):
    os.environ[name]='1'
import argparse
import csv
import hashlib
import json
import numpy as np
from scipy.interpolate import CubicSpline

BASE=Path(__file__).resolve().parent/'data'
CASES=['moment','moment_rev','moment_time','moment_time_rev','moment_fine']
MODES=['uniform','odd','belt']
PAIRS=[('moment','moment_rev'),('moment_time','moment_time_rev'),
       ('moment','moment_time'),('moment_rev','moment_time_rev'),('moment','moment_fine')]
def write(stem,rows):
    with (BASE/('joint_'+stem+'.csv')).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
def read(stem):
    with (BASE/('joint_'+stem+'.csv')).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))

def dot(a,b):
    return np.sum(a*b,axis=-1)
def tr(a):
    return np.trace(a,axis1=-2,axis2=-1)
def T(a):
    return a.swapaxes(-1,-2)
def mul(a,b):
    return np.einsum('...ij,...j->...i',a,b)

def moments(X,p,par,w,y):
    # Original 79-entry order in src/bhsm/systems/smooth_local.py.
    ga,ell,lam,mu=par
    psi=p[...,0,:,:]
    mass=np.sum((psi.conj()*psi[...,::-1]).real*np.array([1,-1])[:,None,None],axis=(-3,-2,-1))
    s,st,f=X[...,0],X[...,4],X[...,5]
    ds,df,b=X[...,1:4],X[...,6:9],X[...,9:12]
    db=X[...,12:21].reshape(*s.shape,3,3)
    q=X[...,21:30].reshape(*s.shape,3,3)
    d=X[...,30:66].reshape(*s.shape,4,3,3)
    power=q;gradient=d;changes=d;metric=np.eye(3)+q;inv=np.eye(3)-q
    # Keep the two separate fourth-degree polynomials in the solver.
    for i in range(2,5):
        gradient=(gradient@q[...,None,:,:]+power[...,None,:,:]@d)/i
        power=power@q/i
        changes=changes+gradient
        metric=metric+power
        inv=inv+(-1)**i*power
    dm,mt=changes[...,:3,:,:],changes[...,3,:,:]
    conn=.5*np.einsum('...kl,...ijl->...kij',inv,dm+dm.swapaxes(-3,-2)-np.moveaxis(dm,-3,-1))
    product=np.einsum('...kil,...ljk->...ij',conn,conn)
    gg=np.einsum('...ij,...kij->...k',inv,conn)
    cv=np.sum(inv*(2*np.eye(3)+product),axis=(-1,-2))
    cur=s*s*f*cv-dot((s*s)[...,None]*df+2*(s*f)[...,None]*ds,gg)
    space=cur+dot(mul(inv,ds),6*f[...,None]*ds+4*s[...,None]*df)
    speed=st-dot(b,ds)
    drag=db@metric
    rate=inv@(mt-np.einsum('...k,...kij->...ij',b,dm)-drag-T(drag))
    div=tr(db)
    shear=.25*tr(rate@rate)-div*div
    kinetic=(s*s*shear+4*s*speed*div-6*speed*speed)/f
    momentum=s*(4*s*div-12*speed)/f/(2*ga)
    # Extra moment paired with the spatial derivative of a local log scale.
    radial=(-2*s**2*f*gg[...,0]+12*s*f*mul(inv,ds)[...,0]+4*s*s*mul(inv,df)[...,0])/(2*ga)-b[...,0]*momentum
    D,B=X[...,70:73],X[...,73:76]
    electric=.5*f*dot(D,mul(metric,D))/lam
    magnetic=.5*f*dot(B,mul(metric,B))/lam
    Z=2*y-1
    Y=np.stack([np.ones_like(y),Z,4*y*(1-y)])
    dY=np.stack([0*y,2+0*y,-4*Z])*2*np.sqrt(y*(1-y))
    def avg(z,W=Y):
        return (W*w)@z.mean(0)
    values={'spatial':avg(space/(2*ga)), 'kinetic':avg(kinetic/(2*ga)),
            'vacuum':avg(-ell*f*s**4/ga), 'grad_term':avg(radial,dY),
            'mass_action':avg(-mu*s*f*mass), 'pi_div':avg(4*s*s*div/f/(2*ga)),
            'pi_speed':avg(-12*s*speed/f/(2*ga)),
            'electric_lapse':avg(electric),'magnetic_lapse':avg(magnetic)}
    assert (s>0).all() and (f>0).all()
    return [{k:float(v[i]) for k,v in values.items()} for i in range(len(MODES))]

def extract(raw):
    rows=[];provenance=[]
    for case in CASES:
        dr=Path(raw[int(case=='moment_time_rev')])/case
        def record(fn):
            provenance.append(dict(run=case,name=fn.name,sha256=hashlib.sha256(fn.read_bytes()).hexdigest()))
        for name in ('grid.npz','sky.npz','history.json'):record(dr/name)
        with np.load(dr/'grid.npz') as g:
            z,w,y=g['zero'],g['w'],g['y']
            basis=g['signal']*np.r_[1,2*np.ones(6)]
            assert (g['CUT']==[0,1,4,5,6,9,12,21,30,57,66,67,70,73,76,79]).all()
        with np.load(dr/'sky.npz') as a:
            par,p0=a['params'],a['pbase']
        hist=json.loads((dr/'history.json').read_text(encoding='utf-8'))['records']
        files=sorted(dr.glob('state*.npz'))[4 if case.endswith('_rev') else 2:]
        assert len(files)==len(hist)
        def add(values,step,t):
            for m,val in zip(MODES,values):
                rows.append(dict(run=case,mode=m,step=step,t=t,**val))
        add(moments(z[None],p0[None],par,w,y),-1,0.)
        for i,(fn,row) in enumerate(zip(files,hist)):
            if row['t']>4*np.pi+1e-10:break
            record(fn)
            with np.load(fn) as f:
                assert abs(f['a']-row['scale'])+abs(f['lapse']-row['lapse'])<1e-12
                X=z+(basis@f['m'].reshape(7,-1)).real.reshape(len(basis),len(y),-1)
                P=f['p']+p0
            add(moments(X,P,par,w,y),i,float(row['t']))
        assert abs(rows[-1]['t']-4*np.pi)<1e-10
    assert len(rows)==(341+5)*len(MODES)
    write('inputs',rows)
    write('sources',provenance)

def peak(x):return np.max(np.abs(x))
def simulate():
    m=read('inputs');totals=[];summary=[];contrasts=[];seen={}
    for case in CASES:
        for mode in MODES:
            rows=[r for r in m if r['run']==case and r['mode']==mode]
            def series(key):return np.array([float(r[key]) for r in rows])
            t=series('t')[1:]
            assert t[0]==0 and np.all(np.diff(t)>0)
            Fg=2*(series('spatial')+series('kinetic'))+4*series('vacuum')+series('grad_term')
            Fs=series('mass_action')
            mom=series('pi_speed')+series('pi_div')
            energy=series('electric_lapse')+series('magnetic_lapse')
            # At fixed physical lapse the electromagnetic Hamiltonian scales
            # as exp(-epsilon Y). Its virtual force is positive. The lapse
            # contribution cancels this for a spacetime conformal variation.
            em_space=energy[1:]
            em_lapse=-em_space
            total=(Fg+Fs)[1:]
            p=mom[1:]
            impulse=CubicSpline(t,total).antiderivative()(t)
            err=p-p[0]-impulse
            numeric=dict(P=p,F_geom=Fg[1:],F_spin=Fs[1:],F_EM_space=em_space,
                         F_EM_lapse=em_lapse,F_EM_full=em_space+em_lapse,F_pass_full=np.zeros_like(p),
                         F_total=total,impulse=impulse,balance_error=err)
            seen[case,mode]=(t,numeric)
            for i,u in enumerate(t):
                totals.append(dict(run=case,mode=mode,t=u,**{k:v[i] for k,v in numeric.items()}))
            summary.append(dict(run=case,mode=mode,n=len(t),reference_geom=Fg[0],reference_spin=Fs[0],
                         reference_total=Fg[0]+Fs[0],peak_P=peak(p),peak_geom=peak(Fg[1:]),
                         peak_spin=peak(Fs[1:]),peak_EM_space=peak(em_space),peak_total=peak(total),
                         max_balance_error=peak(err),normalized_by_peak_P=peak(err)/peak(p)))
            if mode=='uniform':
                assert abs(Fg[0]+Fs[0])<1.e-10 and peak(err)/peak(p)<.006
    for left,right in PAIRS:
        for mode in MODES:
            t,x=seen[left,mode];u,b=seen[right,mode]
            ratio=(len(u)-1)//(len(t)-1)
            assert peak(u[::ratio]-t)<1.e-10
            d={k:v[::ratio]-x[k] for k,v in b.items()}
            contrasts.append(dict(reference=left,other=right,mode=mode,n=len(t),
                                  **{'max_delta_'+k:peak(v) for k,v in d.items()}))
    # A double difference cancels common time-grid bias of each preparation.
    double=[]
    for mode in MODES:
        xs=[seen[k,mode][1] for k in CASES[:4]]
        for key in ('F_geom','P','F_spin','F_EM_space','balance_error'):
            a=xs[1][key]-xs[0][key]
            b=(xs[3][key]-xs[2][key])[::2]
            ratio=peak(a-b)/peak(b)
            double.append(dict(mode=mode,quantity=key,paired_coarse_peak=peak(a),
                          paired_fine_at_coarse_peak=peak(b),max_change=peak(a-b),
                          change_over_retained=ratio))
    write('paired',double)
    write('forces',totals);write('balance',summary);write('differences',contrasts)
    print('joint scalar response',sum(r['n'] for r in summary if r['mode']=='uniform'),'slices and',len(MODES),'tests')
if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--raw',nargs=2,metavar=('STRESS_WORK','TRANSFER_WORK'))
    args=cli.parse_args()
    if args.raw:extract(args.raw)
    simulate()
