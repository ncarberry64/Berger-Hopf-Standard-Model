"""From an occupied charged column to new angular correlations at the moving level."""
from copy import copy

import numpy as np
from scipy import linalg as la

from . import induction_passage as ip, association_slip as sl, deformation_fields as df
from .gap_metric import require
from .timing_series import pair


def eliminate(run):
    """Take only the charged part and frequency as input, then check the full column."""
    d,z = run.response.d,run.z
    C,A,R,G = slice(0,d.n),slice(d.n,d.c),slice(d.c,d.s),slice(d.s,None)
    s = run.w[C]
    def block(i,j):
        return z*d.g[i,j]-d.h[i,j]
    require(np.count_nonzero(d.h[R,:d.c])==np.count_nonzero(d.g[R,:d.c])==0,
            "no bare charged or Maxwell to optical vertex")
    em = la.solve(block(A,A),np.column_stack((block(A,C)@s,block(A,G))))
    direct_em,feedback_em = em[:,0],em[:,1:]
    ray = z*d.g[R,R].diagonal()-d.h[R,R].diagonal()
    response = block(R,G)/ray[:,None]
    K = block(G,G)-block(G,A)@feedback_em-block(G,R)@response
    rhs = np.column_stack((-block(G,C)@s,block(G,A)@direct_em))
    g = la.solve(K,rhs)
    geom = g.sum(axis=1)
    light = -response@geom
    photon = -direct_em-feedback_em@geom
    result = np.concatenate((s,photon,light,geom))
    residual = z*(d.g@result)-d.h@result
    eff = block(C,C)@s-block(C,A)@direct_em
    sent_back = (block(C,G)-block(C,A)@feedback_em)@geom
    check = dict(charge_return=la.norm(eff+sent_back)/la.norm(eff),
                 pole_equation=max(abs(residual)),scaled_solve=la.norm(K@g-rhs)/la.norm(rhs),
                 optics=la.norm(light-run.w[R])/la.norm(run.w[R]),
                 field=la.norm(photon-run.w[A])/la.norm(run.w[A]),
                 geometry=la.norm(geom-run.w[G])/la.norm(run.w[G]))
    return g,dict(condition=np.linalg.cond(K),transverse_source_ratio=la.norm(rhs[:,1])/la.norm(rhs[:,0]),
                  geometry_ratio=la.norm(g[:,1])/la.norm(geom),checks=check)


def projection(run,columns,order):
    """Use the two independently solved metric columns as the two Fourier inputs."""
    d = run.response.d
    geom = []
    for column in columns.T:
        v = np.zeros_like(run.w)
        v[d.s:] = column
        sub = copy(run)
        sub.fields = df.first_fields(run.bg,run.response,df.fundamental(run.bg,run.response,run.z),v)
        geom.append(sl.geometry(sub))
    polys = np.column_stack(geom)
    sky = ip.hemisphere(order,1)
    sky.f,sky.fx,sky.fy = sl.kin.intensity(run.bg.state[3],1.5/run.bg.gamma,sky.x,sky.y)
    count = 2*d.m+14
    k = 1+2*np.rint(np.fft.fftfreq(count,1/count))[:,None,None]
    chunks = []
    for start in range(0,len(sky.u),256):
        idx = slice(start,start+256)
        response = np.stack(ip.coefficients(polys,sky,idx,count),axis=2)/(run.z-k)
        gain = -np.expm1(1j*(run.z-k)*sky.L[idx,None])
        chunks.append(np.stack([response.sum(axis=0),(k*response).sum(axis=0),
                                (gain*response).sum(axis=0),(k*gain*response).sum(axis=0)]))
    data = np.concatenate(chunks,axis=1)
    wp = sky.w*sky.f*sky.u**2
    wf = sky.w*sky.f*sky.u
    wp /= sum(wp)
    wf /= sum(wf)
    results = {}
    for key,a in (("history",data[:2]),("last",data[2:])):
        records = {name:ip.transfer(sky,a[:,:,i]) for i,name in enumerate(("direct","transverse"))}
        def ratio(get):
            base,via = [get(obj) for obj in records.values()]
            total = base+via
            norm = la.norm(total)
            return dict(rms=norm,relative_norm=la.norm(via)/norm,
                        projection=pair(np.vdot(total,via)/norm**2))
        results[key] = dict(
            direction=ratio(lambda obj:np.hstack([np.sqrt(wf)*a for a in (obj.dp,obj.dq)])),
            brightness=ratio(lambda obj:np.sqrt(wf)*obj.change/sky.f),
            redistribution=ratio(lambda obj:np.sqrt(wp)*obj.turn/sky.f),
            pressure=ip.signed(sky,wp,records),flux=ip.signed(sky,wf,records))
    return results


def audit(raw,reference):
    n = reference["n"]
    rows = []
    for run,ref in zip(ip.modes(raw,n),reference["modes"],strict=True):
        require(run.index==ref["index"],"same pole order")
        cols,row = eliminate(run)
        record = projection(run,cols,reference["orders"][-1])
        incoming = ref["fine"]["in"]
        differences = []
        for key,section in record.items():
            for mode in ("direction","brightness","redistribution"):
                differences.append(abs(section[mode]["rms"]/incoming["rms"][key+"_"+mode]-1))
            for group in ("pressure","flux"):
                for tag,r in section[group].items():
                    pred = r["direct"]+r["transverse"]
                    previous = incoming["triple_"+group][tag][key]
                    differences.append(la.norm(pred-previous)/la.norm(previous))
        row["checks"]["incoming"] = max(differences)
        row.update(index=run.index,signals=record)
        print(n,run.index,row["checks"],flush=True)
        rows.append(row)
    return dict(n=n,modes=rows)
