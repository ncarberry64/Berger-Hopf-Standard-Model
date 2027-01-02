"""Post-selection test. Choose disjoint initial supports only. No time-dependent controls."""
from zeros import *
from scipy.optimize import root
def pair(base,arr,n,centers,energies,labels,h=1.6e-5):
    args=[(at*np.pi/4,.042*np.pi/4,n,E) for at,E in zip(centers,energies)]
    packets=[wave(base,*a) for a in args]
    x,err=corrected(base,arr,packets)
    def master(S):
        y=instant(x,arr,packets,S,True)
        measured=instant(x,arr,packets,S)
        raw=[tangents(x,a,y,label=='E') for a,label in zip(args,S)]
        N=trace(x)[2]
        def f(dt):
            xt=x+dt*np.r_[x[10:20],y]
            pk=[weak(xt,a,dt,stat) for a,stat in zip(args,raw)]
            return instant(xt,arr,pk,['U']*len(S))['aw']
        measured['jerk']=(8*(f(h)-f(-h))-(f(2*h)-f(-2*h)))/(12*h*N)
        return measured
    a=master(labels);b=master(''.join('E' if l=='M' else 'M' for l in labels))
    return dict(constraint=err,power=max(abs(a['power']),abs(b['power'])),**{k:a[k]-b[k] for k in ['aw','jerk','ad','att1','att2','att3','A_em','B_em']})
def main():
    arr=basis(64);base=prepare(start['original'],0.,arr)
    centers=[.1,.4,.8]
    probes=[pair(base,arr,64,[u],[.01],'E') for u in centers]
    X=np.array([[r[k] for r in probes] for k in ['aw','jerk']])
    z=null_space(X)[:,0]
    labels=''.join('E' if s>0 else 'M' for s in z)
    def energies(t):
        u=np.exp(np.r_[t,0.])
        return .01*u/u.sum()
    def fun(t):
        r=pair(base,arr,64,centers,energies(t),labels)
        return np.array([r['aw'],r['jerk']*.001])
    res=root(fun,np.log(abs(z[:2]/z[2])),options={'eps':1e-7,'xtol':2e-6})
    E=energies(res.x)
    print(X,z,res.fun,labels,E)
    logs=[]
    for n in [48,64,80]:
        arr=basis(n)
        for case,raw in start.items():
            for h in (3.2e-5,1.6e-5,8e-6):
                base=prepare(raw,0.,arr)
                r=pair(base,arr,n,centers,E,labels,h=h)
                logs.append(dict(case=case,n=n,h=h,labels=labels,E1=E[0],E2=E[1],E3=E[2],**r))
                if n==64 and h==1.6e-5:print(case,r)
    write('mixed',logs)
if __name__=='__main__':main()
