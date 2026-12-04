"""Wide diagnostic maps of a declared calibrated native-channel sample."""
from pathlib import Path
import argparse,json,sys
import numpy as np
from astropy.io import fits
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/'gw019a_counterpart_test_20261204/runtime/packages'))
import finufft
ARCSEC=np.pi/(180*3600)


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--prefix',default='STABILITY600K');args=ap.parse_args()
    data=dict(np.load(ROOT/f'extended/{args.prefix}_DATA.npz'))
    fitted=dict(np.load(ROOT/f'extended/{args.prefix}_FIT.npz'))
    out=ROOT/'imaging';out.mkdir(exist_ok=True)
    n=2048;pixel=.003;axis=(np.arange(n)-n//2)*pixel
    weight=data['weight']*fitted['valid_sample_gains']
    step=1/(n*pixel*ARCSEC);ix=np.rint(data['u']/step).astype(int);iy=np.rint(data['v']/step).astype(int)
    side=2*max(abs(ix).max(),abs(iy).max())+3;mid=side//2
    idx=(ix+mid)*side+iy+mid;neg=(-ix+mid)*side-iy+mid
    density=np.bincount(np.r_[idx,neg],weights=np.r_[weight,weight],minlength=side*side)
    uniform=np.divide(weight,density[idx],out=np.zeros_like(weight),where=density[idx]>0)
    uniform*=np.exp(-.5*(np.hypot(data['u'],data['v'])/30e6)**2)
    plan=finufft.Plan(1,(n,n),eps=1e-8,isign=-1,nthreads=4)
    plan.setpts(np.ascontiguousarray(2*np.pi*pixel*ARCSEC*data['u']),np.ascontiguousarray(2*np.pi*pixel*ARCSEC*data['v']))
    fields=[('Archive calibration',data['vis']),('Extended-source phase calibration',fitted['corrected_vis']),
            ('Fitted extended-source model',fitted['model']),('Residual',fitted['corrected_vis']-fitted['model'])]
    arrays=[]
    for label,vis in fields:
        arrays.append((plan.execute(np.ascontiguousarray(uniform*vis)).real/uniform.sum()).T)
    psf=(plan.execute(uniform.astype(complex)).real/uniform.sum()).T
    targets=json.loads((ROOT/'injection/PROTOCOL.json').read_text())['targets']
    targets=[r for r in targets if r['registration']=='global_Bp_to_BI']
    cores=np.array([[0.,0.],[.133959,.405112],[-.589932,1.938372],[-1.944832,.300152]])
    fig,axes=plt.subplots(2,2,figsize=(12,10),layout='constrained')
    vmax=max(float(np.max(a)) for a in arrays[:3]);limit=max(vmax*.05,.001)
    for ax,(label,_),arr in zip(axes.flat,fields,arrays):
        if label=='Residual':lo,hi=-max(limit,.3*vmax),max(limit,.3*vmax)
        else:lo,hi=-limit,vmax
        im=ax.imshow(arr,origin='lower',extent=[axis[0],axis[-1],axis[0],axis[-1]],cmap='RdBu_r',vmin=lo,vmax=hi)
        ax.scatter(cores[:,0],cores[:,1],s=90,facecolors='none',edgecolors='limegreen',linewidths=1.2)
        for name,pos in zip(['A1','A2','B','C'],cores):ax.text(pos[0]-.07,pos[1]+.09,name,fontsize=9)
        for r in targets:ax.scatter(*r['position_east_north_arcsec_from_A1I'],marker='x',color='darkorange',s=70)
        ax.set_xlim(.65,-2.45);ax.set_ylim(-.5,2.35);ax.set_title(label)
        ax.set_xlabel('East from assumed A1-I (arcsec)');ax.set_ylabel('North (arcsec)')
        fig.colorbar(im,ax=ax,label='Jy / weighted dirty beam',shrink=.85)
    fig.suptitle(f'GW019A: {len(data["vis"]):,} native-channel samples; diagnostic dirty maps\nGreen: published cores. Orange: frozen ordinary-mode positions. No detection significance implied.',fontsize=11)
    fig.savefig(out/f'{args.prefix}_WIDE.png',dpi=170);fig.savefig(out/f'{args.prefix}_WIDE.svg');plt.close(fig)
    header=fits.Header();header['BUNIT']='Jy/dirty beam';header['CDELT1']=pixel/3600;header['CDELT2']=pixel/3600
    header['CRPIX1']=n//2+1;header['CRPIX2']=n//2+1;header['CRVAL1']=0.;header['CRVAL2']=0.
    header['CTYPE1']='OFFSET-E';header['CTYPE2']='OFFSET-N';header['HISTORY']='Diagnostic subset; no absolute astrometry; no deconvolution; 2D adjoint.'
    for (label,_),arr in zip(fields,arrays):fits.writeto(out/f'{args.prefix}_{label.replace(" ","_")}.fits',arr.astype('f4'),header,overwrite=True)
    fits.writeto(out/f'{args.prefix}_PSF.fits',psf.astype('f4'),header,overwrite=True)
    print(json.dumps({'samples':len(data['vis']),'output':str(out/f'{args.prefix}_WIDE.png'),'map_peaks':[float(a.max()) for a in arrays]}))


if __name__=='__main__':main()
