"""One-sided initial Euler response of independent compact gauge packets. No field continuation assumed."""
from cap import *
def columns(t):
    k=np.arange(1,4);l=np.arange(3)
    T=np.outer(t,4*k);Y=np.outer(t,4*l)
    J=np.cos(T);Jp=-4*k*np.sin(T)
    U=np.cos(Y);Up=-4*l*np.sin(Y)
    H=np.sin(4*t)[:,None]*U;Hp=4*np.cos(4*t)[:,None]*U+np.sin(4*t)[:,None]*Up
    D=np.sin(2*t)[:,None]**2*U;Dp=2*np.sin(4*t)[:,None]*U+np.sin(2*t)[:,None]**2*Up
    return J,Jp,H,Hp,D,Dp
def wave(x,center,width,n,energy,local=False):
    if n<0:
        grid,gw=roots_legendre(-n)
        points=np.array([-1.,-.3,-.04,-.005,0.,.005,.04,.3,1.])
        w=.5*np.diff(points)[:,None]
        r=(points[:-1,None]+w*(1+grid)).ravel()
        wt=(gw*w).ravel()
        n=len(r)
    else:r,wt=roots_legendre(n)
    t=center+width*r;wt=wt*width
    q=x[:10];m=x[20:]
    J,Jp,H,Hp,D,Dp=columns(t)
    phi=J@q[1:4]+q[0];Y=D@q[7:];W=D@q[4:7]
    a=R0*np.exp(phi+Y)*np.cos(t);b=R0*np.exp(phi-Y)*np.sin(t)
    L=np.hypot(a,b);R=a*b/L;C=R0*np.exp(phi+W)
    sig=-.5+2*t/np.pi-np.sin(4*t)/(2*np.pi)
    weight=1-4*sig**2;Z=L**5*weight
    N=np.exp(J@m[:3]);beta=H@m[3:];betap=Hp@m[3:]
    alpha=N/Z/C/R;G=Z*N*R/C;V=4*Z*N*C/R
    # Radial log derivatives of the Hamiltonian coefficients
    ap=Jp@q[1:4]+Dp@q[7:]-np.tan(t);bp=Jp@q[1:4]-Dp@q[7:]+1/np.tan(t)
    lp=(ap*a*a+bp*b*b)/L**2;rp=ap+bp-lp;cp=Jp@q[1:4]+Dp@q[4:7]
    zp=5*lp-8*sig*(2-2*np.cos(4*t))/np.pi/weight
    np0=Jp@m[:3]
    la=np0-zp-cp-rp;lg=np0+zp+rp-cp;lv=np0+zp+cp-rp
    # Initial magnetic packet, and an electric packet of the same local energy.
    p=(1-r*r)**8;px=-16*r*(1-r*r)**7/width
    pxx=(-16*(1-r*r)**7+224*r*r*(1-r*r)**6)/width**2
    norm=np.sqrt(energy/(wt@((G*px**2+V*p**2)/2)))
    p*=norm;px*=norm;pxx*=norm
    er=G*px**2/2;ev=V*p**2/2;e=er+ev
    pi=np.sqrt(2*e/alpha)
    ep=er*lg+ev*lv+G*px*pxx+V*p*px
    pix=.5*pi*(ep/e-la)
    # Log variations at fixed gauge data, ordered by the ten archived geometry coordinates
    O=np.zeros_like(D);A0=np.column_stack([np.ones(n),J,O,O])
    dl=A0.copy();dl[:,7:]=D*((a*a-b*b)/L**2)[:,None]
    dc=A0.copy();dc[:,4:7]=D
    dr=2*A0-dl
    ke=5*dl+dc+dr;kr=5*dl+dr-dc;kv=5*dl+dc-dr
    if local:return locals()
    # rate_gauge of the six lapse/shift loads. Two evaluations, strong and integrated by parts.
    def pack(is_e):
        if is_e:
            Q=ke
            dq=e[:,None]*Q
            j0=alpha*pi*(betap*pi+beta*pix)
            j1=pi*alpha*(la*pi+pix)
            r1=(2*betap-beta*la)*e
            r2=la*e; r3=e
        else:
            dq=-er[:,None]*kr-ev[:,None]*kv
            j0=G*px*(betap*px+beta*pxx)+V*p*beta*px
            j1=(G*(pxx+lg*px)-V*p)*px
            r1=(2*betap-beta*lg)*er-beta*lv*ev
            r2=lg*er+lv*ev;r3=er-ev
        gauge=np.r_[(wt*j0)@J,(wt*j1)@H]
        weak=np.r_[(wt*(r1-betap*e))@J-(wt*beta*e)@Jp,(wt*r2)@H-(wt*r3)@Hp]
        return dict(load=wt@dq,lv=(J.T*wt)@dq,gauge=gauge,error=max(abs(weak-gauge)))
    return dict(E=pack(True),M=pack(False),L=wt@e,lapse=(wt*e)@J,ll=(J.T*(wt*e))@J,
          match=max(abs(.5*alpha*pi*pi-e)),moment=wt@(e*(J@(s/3)))/energy)
def corrected(raw,arr,pulses):
    P=np.sum([r['lapse'] for r in pulses],axis=0);U=sum(r['L'] for r in pulses)
    Z=null_space(np.vstack((np.eye(10)[0],trace(raw)[4])))
    F=velJac(raw,0.,arr)@Z
    u=null_space(F)[:,0];a=np.zeros(8)
    for _ in range(14):
        x=raw.copy();x[10:20]+=Z@a
        _,C,g,H=evaluate(x,0.,arr)
        C=C+np.r_[-P,np.zeros(3),U]
        if max(abs(C))<3e-12:return x,max(abs(C))
        a-=np.linalg.solve(np.vstack((velJac(x,0.,arr)@Z,u)),np.r_[C,a@u])
    raise ValueError('Not prepared')
def traces(x):
    J=np.tile(np.r_[1.,s,np.zeros(6)],(3,1))
    J[0,4:7]=-s;J[1,7:]=-s;J[2,7:]=s
    return J
def instant(x,arr,pulses,labels,return_y=False):
    dx,_,g,H=evaluate(x,0.,arr)
    selected=[a[label] for a,label in zip(pulses,labels)]
    force=sum(r['load'] for r in selected)
    HM=H[10:,10:].copy()
    HM[10:13,10:13]-=sum(p['ll'] for p in pulses)
    v=x[10:20]
    rhs=np.r_[g[:10]+force,sum(r['gauge'] for r in selected)]-H[10:,:10]@v
    # The q derivative of L_m equals the lapse test times the action force density.
    rhs[10:13]-=sum(r['lv'] for r in selected)@v
    y=np.linalg.solve(HM,rhs)
    if return_y:return y
    c,w,N,R,J=trace(x)
    aq=(y[:10]-v*(s@y[10:13]))/N**2
    aw=J@aq-2*(s@v[7:])**2/(N*np.cosh(2*(s@x[7:10])))**2
    A,B=force@chart()
    A0,B0=g[:10]@chart()
    # Verify conservation of the total reduced energy at release.
    # d(v.Lv-L)/dt. The Poisson bracket of H with itself is zero.
    change=(y[:10]@g[10:20]+v@(H[10:20,:10]@v+H[10:20,10:]@y)
             -(g[:10]+force)@v-g[10:]@y+sum(p['lapse'] for p in pulses)@y[10:13])
    return dict(A_em=A,B_em=B,A_cap=A0,B_cap=B0,A=A+A0,B=B+B0,aw=aw,ad=aq[0]-aw,
        att1=traces(x)[0]@aq,att2=traces(x)[1]@aq,att3=traces(x)[2]@aq,
        condition=np.linalg.cond(HM),power=change,lin_res=max(abs(HM@y-rhs)))
def main():
    rows=[];pairs=[]
    for n in (48,64,80):
        arr=basis(n)
        for case,raw in start.items():
            base=prepare(raw,0.,arr)
            for E in [.001,.01]:
                for at in np.arange(1,10)/10:
                    center=at*np.pi/4;width=.042*np.pi/4
                    p=wave(base,center,width,n,E)
                    x,err=corrected(base,arr,[p])
                    pair={}
                    for label in ['E','M']:
                        r=instant(x,arr,[p],[label])
                        scale=7. if label=='E' else -5.
                        assert abs((r['A_em']+r['B_em'])/E-scale)<2.e-11
                        assert abs(r['B_em']/E-p['moment']*scale)<2.e-11
                        assert max(p[label]['error'],abs(r['power']),r['lin_res'])<1.e-8
                        rows.append(dict(n=n,case=case,E=E,at=at,label=label,prep=np.linalg.norm(base-x),
                                  constraint=err,strong_weak=p[label]['error'],match=p['match'],**r))
                        pair[label]=r
                    pairs.append(dict(n=n,case=case,E=E,at=at,
                        **{name:pair['E'][name]-pair['M'][name] for name in ['A_em','B_em','aw','ad','att1','att2','att3']}))
    write('pulse',rows);write('pulse_difference',pairs)
    for r in pairs:
        if r['n']==64 and r['case']=='original' and r['E']==.01:print(r['at'],*[float(r[k]) for k in ['A_em','B_em','aw','ad']])
if __name__=='__main__':main()
