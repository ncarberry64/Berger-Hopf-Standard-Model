"""Fourth derivative of log radius at release with full gauge evolution to second order."""
from mixed import *
from scipy.linalg import block_diag

def matrix(args):
    _,width,n,_=args
    x,w=roots_legendre(-n)
    bary=(-1.)**np.arange(len(x))*np.sqrt((1-x*x)*w)
    D=(bary[None,:]/bary[:,None])/(x[:,None]-x[None,:]+np.eye(len(x)))
    D-=np.diag(D.sum(1))
    ab=np.array([-1.,-.3,-.04,-.005,0.,.005,.04,.3,1.])
    return block_diag(*[2*D/(width*dx) for dx in np.diff(ab)])
def jets(x,args,label,y):
    a=wave(x,*args,local=True)
    D=matrix(args)
    if label=='E':p=np.zeros_like(a['p']);px=p.copy();pi=a['pi']
    else:p=a['p'];px=a['px'];pi=np.zeros_like(p)
    b=a['beta'];alpha=a['alpha'];G=a['G'];V=a['V']
    dp=alpha*pi+b*px;dpi=D@(G*px+b*pi)-V*p
    dpx=D@dp;N1=a['J']@y[10:13];db=a['H']@y[13:]
    v=x[10:20]
    ddp=alpha*(dpi+(N1-a['ke']@v)*pi)+db*px+b*dpx
    ddpi=D@(G*(dpx+(N1+a['kr']@v)*px)+db*pi+b*dpi)-V*(dp+(N1+a['kv']@v)*p)
    return np.array([[p,px,pi],[dp,dpx,dpi],[ddp,D@ddp,ddpi]])
def sample(x,args,dt,Z):
    a=wave(x,*args,local=True)
    p,px,pi=Z[0]+dt*Z[1]+.5*dt*dt*Z[2]
    # Recompute the local energy and shift momentum at the perturbed metric.
    return weak(x,args,1.,(.5*a['alpha']*pi*pi,.5*a['G']*px*px,.5*a['V']*p*p,0.,0.,0.,pi*px))
def measure(x,args,arr,packets,S):
    N=trace(x)[2]
    y=instant(x,arr,packets,S,True)
    dx=np.r_[x[10:20],y]
    fields=[jets(x,a,l,y) for a,l in zip(args,S)]
    def action(dt,dd=0.,rate=True):
        xt=x+dt*dx+.5*dt*dt*dd
        pk=[sample(xt,a,dt,Z) for a,Z in zip(args,fields)]
        return instant(xt,arr,pk,['U']*len(pk),rate)
    assert np.max(abs(action(0.)-y))<1.e-8
    def result(h):
        # Linear path suffices to obtain the time derivative of y.
        d=(8*(action(h)-action(-h))-action(2*h)+action(-2*h))/(12*h)
        dd=np.r_[y[:10],d]
        f=lambda u:action(u,dd,False)['aw']
        fm2,fm,f0,fp,fp2=[f(i*h) for i in (-2,-1,0,1,2)]
        j=(8*(fp-fm)-(fp2-fm2))/(12*h)
        k=(16*(fp+fm-2*f0)-(fp2+fm2-2*f0))/(12*h*h)
        return np.array([f0,j/N,(k-j*(s@y[10:13]))/N**2])
    return np.array([result(h) for h in steps])
steps=[2.56e-4,1.28e-4,6.4e-5,3.2e-5,1.6e-5,8.e-6,4.e-6,2.e-6,1.e-6]
def main():
    with (data/'mixed.csv').open() as f:r=next(csv.DictReader(f))
    E=[float(r['E'+str(i)]) for i in [1,2,3]]
    labels=r['labels']
    logs=[]
    for n,pp in [(48,14),(64,22),(80,32),(64,42)]:
        arr=basis(n)
        base=prepare(start['original'],0.,arr)
        args=[(at*np.pi/4,.042*np.pi/4,-pp,e) for at,e in zip([.1,.4,.8],E)]
        packets=[wave(base,*a) for a in args]
        x,err=corrected(base,arr,packets)
        vals=measure(x,args,arr,packets,labels)-measure(x,args,arr,packets,''.join('M' if l=='E' else 'E' for l in labels))
        print(n,pp,vals,flush=True)
        for h,(w2,w3,w4) in zip(steps,vals):
            logs.append(dict(n=n,panel_nodes=pp,step=h,aw=w2,jerk=w3,fourth=w4))
    write('fourth',logs)
if __name__=='__main__':main()
