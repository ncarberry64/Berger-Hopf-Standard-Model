"""Retarded induction on the paths entering or leaving the moving charge level."""
from types import SimpleNamespace as NS

import numpy as np
from numpy.polynomial import chebyshev as cheb
from numpy.polynomial import legendre as lg
from scipy.special import roots_legendre

from . import association_mode as mode, association_slip as sl, deformation_fields as df
from . import deformation_matter as dm, harmonic_relations as harmonics
from . import replacement_cut as cut, replacement_shear as shear, replacement_work as work
from .gap_metric import require
from .timing_series import pair


def modes(raw,n):
    """Three temporal poles on one spatial axis, all at the same cutoff."""
    a,state = mode.cp.fp.ec.build(raw["electron"],raw["circulation"])
    orders = (n,n+8,2*n+24,n,2*n+32,n)
    resp = mode.cp.Response(a,state,orders)
    x = resp.initial(raw["evolving_flow"]["results"]["phase"]["refined"])
    bg = df.background(resp)
    old = raw["replacement_work"]["results"]["resolutions"][-1]["modes"]
    for index in (1,2,0):
        row = next(s for s in old if s["index"]==index)
        fixed = complex(row["frequency"],row["growth"])
        z,v = mode.rf.residue(resp.d,fixed,x)
        require(abs(z-fixed)<.02*fixed.imag,"follow pole")
        w = v/v[np.argmax(abs(v[:resp.d.n]))]
        first = df.fundamental(bg,resp,z)
        fields = df.first_fields(bg,resp,first,w)
        dm.start(bg,resp,fields,w)
        yield NS(response=resp,bg=bg,w=w,z=z,fields=fields,index=index)


def hemisphere(order,side):
    """Two triangles per octant resolve the grazing corner of the crossing disk."""
    t,w = roots_legendre(order)
    s,r = np.meshgrid((t+1)/2,(t+1)/2,indexing="ij")
    b = np.concatenate((s,s*r))*np.pi/4
    v = np.concatenate((s*r,s))*np.pi/2
    weight = np.tile(s*np.outer(w,w)/4,(2,1))*(np.pi**2/8)*np.cos(v)/(4*np.pi)
    p,q = np.cos(v)*np.cos(b),np.cos(v)*np.sin(b)
    angles = np.stack([(a*p0,b*q0) for p0,q0 in ((p,q),(q,p))
                       for a in (-1,1) for b in (-1,1)],axis=1).reshape(2,-1)
    p,q = angles
    u = side*np.tile(np.sin(v).ravel(),8)
    w = np.tile(weight.ravel(),8)
    length = np.arctan2(abs(u),side*p*q)
    require(abs(sum(w)-.5)<1.e-10 and max(abs(p*p+q*q+u*u-1))<1.e-12,"sky measure")
    return NS(p=p,q=q,u=u,w=w,L=length,side=side,x=(p+q)/2,y=(p-q)/2)


def coefficients(polys,sky,chunk,count):
    """Hamiltonian and shear-test Fourier columns with first azimuth zero on arrival."""
    u,x,y = sky.u[chunk],sky.x[chunk],sky.y[chunk]
    t = np.pi*np.arange(count)[:,None]/count
    slope = u/np.sqrt(2)+1j*np.sqrt(2)*x
    z = np.cos(t)/np.sqrt(2)+np.sin(t)*slope
    dz = -np.sin(t)/np.sqrt(2)+np.cos(t)*slope
    point = 2*abs(z)**2-1
    a = cheb.chebvander(point.ravel(),polys.shape[0]-1)@polys
    h,b,c,d,e,f,g,k,l = np.moveaxis(a.reshape(*point.shape,2,9),-1,0)
    x,y = x[:,None],y[:,None]
    field = z[...,None]*(h+x*(b+d*x+f*y)+y*(c+e*y))+dz[...,None]*(g+x*k+y*l)
    vals = np.fft.fft(field*np.exp(-1j*t[...,None]),axis=0)/count
    return vals[...,0],vals[...,1]


def history(run,sky,polys,count):
    """Incoming first variations, plus two independent shear-work integrals."""
    k = 1+2*np.rint(np.fft.fftfreq(count,1/count))[:,None]
    gap = run.z-k
    sky.f,sky.fx,sky.fy = sl.kin.intensity(run.bg.state[3],1.5/run.bg.gamma,sky.x,sky.y)
    rows = []
    total = np.zeros(2,complex)
    previous = np.zeros(2,complex)
    cumulative = np.zeros(2,complex)
    for start in range(0,len(sky.w),256):
        idx = slice(start,start+256)
        v,test = coefficients(polys,sky,idx,count)
        L = sky.L[idx]
        gain = -np.expm1(1j*gap*L)
        response = v/gap
        rows.append(np.array([response.sum(axis=0),(k*response).sum(axis=0),
                              (gain*response).sum(axis=0),(k*gain*response).sum(axis=0)]))
        # Work is integrated from the last crossing to this one. The two
        # endpoint orientations together cover each crossing orbit once.
        w = abs(sky.u[idx])*sky.w[idx]
        fx,fy = sky.fx[idx],sky.fy[idx]
        light = 4*sky.f[idx]*k*response
        turn = (k*(sky.x[idx]*fx+sky.y[idx]*fy)-fx)*response
        integral = (test.conj()*np.exp(1j*k*L)*gain/(-1j*gap)).sum(axis=0)
        for j,b in enumerate((light,turn)):
            if sky.side>0:
                total[j] -= np.pi*w@(test.conj()*b).sum(axis=0)
            old = (b*np.exp(-1j*k*L)).sum(axis=0)
            previous[j] -= w@(old*integral)
            # Average the full force over the last segment by Fourier
            # correlation. A zero-padded FFT avoids cyclic aliasing.
            c = np.fft.fftshift(b,axes=0)
            d = np.fft.fftshift(test.conj(),axes=0)[::-1]
            prod = np.fft.ifft(np.fft.fft(c,2*count,axis=0)*np.fft.fft(d,2*count,axis=0),axis=0)[:-1]
            ell = 2j*np.arange(1-count,count)[:,None]
            measure = np.broadcast_to(L,prod.shape).astype(complex)
            np.divide(-np.expm1(-ell*L),ell,out=measure,where=ell!=0)
            cumulative[j] -= w@np.sum(prod*measure,axis=0)
    all_s,all_p,leg_s,leg_p = np.hstack(rows)
    return dict(total=total,prior=previous,arcs=cumulative),((all_s,all_p),(leg_s,leg_p))


def transfer(sky,SP):
    """Positive-sign direction changes are the initial ratios minus the final ones."""
    s,power = SP
    dp,dq = sky.p*power-s,sky.q*power-s
    color = 4*sky.f*power
    turn = .5*((sky.fx+sky.fy)*dp+(sky.fx-sky.fy)*dq)
    return NS(dp=dp,dq=dq,scale=color,turn=turn,change=color+turn)


def cut_data(run):
    data = cut._lapse_rows(run.bg,run.fields[df.A])
    s,shift,densities,intensity,tests = cut._read(run,84,*data)
    eta,_ = sl.displacement(run)
    d = run.response.d
    w = d.scale*run.w
    f = cut.cb.sm.radial(np.array([.5]),1,0,d.m)[0][0]
    u = f@np.r_[0.,w[d.s:d.q.start]]
    q = np.einsum("i,ijk->jk",w[d.q],cut.cb.coupled_geometry.basis(np.array([.5]),d.pairs)[0])
    return NS(scale=s,eta=eta,q=q,velocity=-1j*run.z*eta+shift,ds=u,
              density=densities[0],intensity=intensity,constraint=tests["projected_constraint"])


def local(sky,marker):
    """Geometric terms at fixed round covector, graph-normal observer."""
    v = np.column_stack((sky.u,np.sqrt(2)*sky.x,np.sqrt(2)*sky.y))
    qv = v@marker.q
    qvv = np.sum(v*qv,axis=1)
    du = -qv[:,0]+.5*sky.u*(marker.q[0,0]+qvv)-2j*marker.eta*sky.x
    bias = marker.eta*(sky.x*sky.fx-sky.y*sky.fy)
    fixed = sky.f*(-.5*qvv-4*marker.ds/marker.scale)
    return NS(du=du,bias=bias,fixed=fixed)


def basis(x,n):
    col = np.eye(1,n+1,n)[0]
    return lg.legval(x,col),lg.legval(x,lg.legder(col))


def signed(sky,weight,records):
    """Carried minus freshly projected normalized triple at the same crossing."""
    values = {}
    for keys in harmonics.TRIPLES:
        factors = []
        for i,j in keys:
            a,b = basis(sky.p,i)
            c,d = basis(sky.q,j)
            factors.append((a*c,b*c,a*d))
        x,y,z = [s[0] for s in factors]
        norms = [weight@(f*f) for f in (x,y,z)]
        den = np.sqrt(np.prod(norms))
        base = weight@(x*y*z)/den
        # Every reference coefficient in the two chosen triples is negative.
        derivative = {}
        for name,r in records.items():
            dx,dy,dz = [p*r.dp+q*r.dq for _,p,q in factors]
            top = weight@(dx*y*z+x*dy*z+x*y*dz)/den
            adjust = sum(weight@(f*df)/n for f,df,n in zip((x,y,z),(dx,dy,dz),norms))
            derivative[name] = pair(-top+base*adjust)
        values[str(keys[-1])] = dict(background=-base,**derivative)
    return values

def observe(sky,r,marker,shapes,run):
    u,w,f = sky.u,sky.w,sky.f
    record = {"history":transfer(sky,r[0]),"last":transfer(sky,r[1])}
    old,new = record.values()
    g = local(sky,marker)
    velocity = marker.velocity
    # A common relative azimuthal phase is left as a complex coefficient.
    outputs = {}
    weights = {}
    for key,base,angular,boost in (
        ("flux",abs(u),sky.side*g.du,-sky.side*velocity*(1+u*u)),
        ("pressure",u*u,2*u*g.du,-2*velocity*u)):
        weight = w*base
        weights[key] = weight*f/(weight@f)
        parts = dict(graph=weight@g.bias,metric=weight@g.fixed,direction=(w*f)@angular,
                     motion=(w*f)@boost,history_shift=weight@old.scale,
                     history_turn=weight@old.turn,last_shift=weight@new.scale,
                     last_turn=weight@new.turn)
        total = sum(parts[k] for k in ("graph","metric","direction","motion","history_shift","history_turn"))
        outputs[key] = dict(rest=(weight@f)/marker.scale**4,total=pair(total/marker.scale**4),
                            **{k:pair(v/marker.scale**4) for k,v in parts.items()})
    if sky.side<0:
        shapes = {}
    if shapes is not None:
        wf,wp = weights["flux"],weights["pressure"]
        for name,obj in record.items():
            for k,v in (("direction",np.hstack([np.sqrt(wf)*a for a in (obj.dp,obj.dq)])),
                        ("brightness",np.sqrt(wf)*obj.change/f),
                        ("redistribution",np.sqrt(wp)*obj.turn/f)):
                shapes[name+"_"+k] = v
        outputs["triple_flux"] = signed(sky,wf,record)
        outputs["triple_pressure"] = signed(sky,wp,record)
        outputs["rms"] = {key:np.linalg.norm(v) for key,v in shapes.items()}
        outputs["duration"] = dict(mean=wf@sky.L,std=np.sqrt(wf@(sky.L-wf@sky.L)**2))
    added = 1+np.exp(1j*np.pi*run.z)
    outputs["split"] = {}
    for key in ("direction","brightness","redistribution"):
        full = shapes["history_"+key]
        single = shapes["last_"+key]
        net = added*full
        relative = np.vdot(net,single)/np.vdot(net,net).real
        outputs["split"][key] = dict(last_norm_relative=np.linalg.norm(single)/np.linalg.norm(net),
            earlier_norm_relative=np.linalg.norm(net-single)/np.linalg.norm(net),
            projected=pair(relative),relative_residual=np.linalg.norm(single-relative*net)/np.linalg.norm(net))
    return outputs,w@old.change,w@(old.change+g.fixed+g.bias)/marker.scale**4


def cycle(z,force):
    return work.projection(z,force)["power"]*np.expm1(4*np.pi*z.imag)/(2*z.imag)


def evaluate(run,order,polys,marker):
    count = 2*run.response.d.m+14
    shapes = {}
    report = {}
    disks = dict(total=np.zeros(2,complex),arcs=np.zeros(2,complex),prior=np.zeros(2,complex))
    intensity = density = 0j
    for side in (1,-1):
        sky = hemisphere(order,side)
        integrals,r = history(run,sky,polys,count)
        for key in disks:
            disks[key] += integrals[key]
        row,change,proper = observe(sky,r,marker,shapes,run)
        report["in" if side>0 else "out"] = row
        intensity += change
        density += proper
    defect = max(abs(disks["arcs"]-disks["total"]))
    disks["last"] = disks["arcs"]-disks["prior"]
    def split(force):
        return {key:cycle(run.z,f) for key,f in zip(("shift","turn","sum"),[*force,sum(force)])}
    report["work"] = {k:split(f) for k,f in disks.items()}
    report["checks"] = dict(orbit_integral=defect,
             local_projection=abs(intensity-marker.intensity)/marker.scale**4,
             normal_density=abs(density-marker.density-(intensity-marker.intensity)/marker.scale**4),
             projected_constraint=marker.constraint)
    return report,shapes


def kernels(run):
    a,b,_,_ = shear.kernels(run)
    return np.column_stack((a,b))

def mixed(z,shapes):
    """Compare carried and induced changes at identical events on the incoming sky."""
    from scipy.linalg import eigvalsh
    lam = 1j*(z.conj()[:,None]-z[None,:])
    avg = work.interval(lam,2*np.pi)/(2*np.pi)
    def norm(x):
        return work.hermitian(x.conj().T@x)
    out = {}
    for key in ("direction","brightness","redistribution"):
        full = np.column_stack([s["history_"+key] for s in shapes])
        single = np.column_stack([s["last_"+key] for s in shapes])
        scale = np.linalg.norm(full,axis=0)
        full,single = full/scale,single/scale
        before = full-single
        net = full*(1+np.exp(1j*np.pi*z))
        gram = norm(full)
        def step(a,b):
            return dict(instantaneous=eigvalsh(a-b,b),averaged=eigvalsh((a-b)*avg,b*avg))
        out[key] = dict(scale=scale,gram=pair(gram),spectrum=eigvalsh(gram),
                        last_ratio=np.sqrt(eigvalsh(norm(single),gram)),
                        added_ratio=np.sqrt(eigvalsh(norm(net),gram)),
                        last_change=step(gram,norm(before)),return_change=step(gram,norm(full-net)),
                        circuit_change=step(gram*np.exp(2*np.pi*lam),gram))
    return out


def balance(run,n,result):
    """Same work pairing as the saved moving bend. The arc partition is internal."""
    panels = shear.measure(run,n+16,2*n+16)
    bulk = work.assess(work.fields(run))
    z = run.z
    factor = np.expm1(4*np.pi*z.imag)/(2*z.imag)
    optical = {k:factor*row["power"] for k,row in panels.items()}
    sector = {k:factor*row["power"] for k,row in bulk["projections"]["shear"].items()}
    delta = optical["disk"]-result["work"]["total"]["sum"]
    terms = dict(earlier=result["work"]["prior"]["sum"],last=result["work"]["last"]["sum"],
                 direct_disk=delta,edge=optical["edge"],resident=optical["resident"],
                 charged=sector["charged"],maxwell=sector["maxwell"])
    checks = dict(energy_and_fields=max(bulk["checks"].values()),
                  full_optical=abs(sector["optical"]-optical["whole"]),
                  crossing=abs(terms["earlier"]+terms["last"]+delta+terms["edge"]-optical["crossing"]),
                  total=abs(sum(terms.values())-sector["required"]))
    return dict(terms=terms,sector=sector,optical=optical,checks=checks)


def compute(raw,n):
    from . import induction_leg
    rows,shapes,zs = [],[],[]
    orders = (n+3,n+12)
    for run in modes(raw,n):
        marker = cut_data(run)
        polys = kernels(run)
        coarse,_ = evaluate(run,orders[0],polys,marker)
        fine,columns = evaluate(run,orders[1],polys,marker)
        g = balance(run,n,fine)
        additions = 1+np.exp(1j*np.pi*run.z)
        row = dict(index=run.index,z=pair(run.z),eta=pair(marker.eta),speed=pair(marker.velocity),
                   new_at_entry=pair(additions),added_magnitude=abs(additions),coarse=coarse,fine=fine,
                   balance=g,finite=induction_leg.measure(run))
        print(n,run.index,"gap",fine["checks"]["local_projection"],"work",g["checks"],
              "split",fine["in"]["split"]["direction"]["projected"],flush=True)
        rows.append(row)
        shapes.append(columns)
        zs.append(run.z)
    return dict(n=n,orders=orders,modes=rows,mixtures=mixed(np.array(zs),shapes))
