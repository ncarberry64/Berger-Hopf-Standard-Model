"""Independent local derivatives of the regular action and unforced evolution."""
from cap import *
from scipy.optimize import root_scalar
def timed(x,E,arr):
    v=x[10:20];H=jax.hessian(lag)(x,E,arr);g=jax.grad(lag)(x,E,arr)
    N=j.exp(s@x[20:23])
    y=j.linalg.solve(H[10:,10:],j.concatenate([g[:10],j.zeros(6)])-H[10:,:10]@v)
    return j.concatenate([v,y])/N
def read(x):
    return x[0]+s@x[1:4]-.5*j.log(j.cosh(2*(s@x[7:10])))
def speed(x):
    return jax.jvp(read,(x,),(j.concatenate([x[10:20],j.zeros(16)]),))[1]/j.exp(s@x[20:23])
def acc(x,E,arr):
    return jax.jvp(speed,(x,),(timed(x,E,arr),))[1]
@jax.jit
def jerk(x,E,arr):
    return jax.jvp(lambda y:acc(y,E,arr),(x,),(timed(x,E,arr),))[1]
def physical(x,E,arr):
    r=obs(x,E,arr)
    return np.array([r['aw'],float(jerk(x,float(E),arr)),r['ad']])
def energy_increment(base,E,arr,z):
    return physical(prepare(base,E,arr,z),E,arr)
def main():
    logs=[];time=[];rank=[];runs=[];geometry=[]
    for n in [48,64,80]:
        arr=basis(n)
        for key,raw in start.items():
            x0=prepare(raw,0.,arr)
            ini=physical(x0,0.,arr)
            for delta in [.001,.0005,.00025]:
                # Signed continuation of a coefficient only to center the derivative at zero.
                f=lambda E,z:energy_increment(x0,E,arr,z)
                D=np.column_stack([(f(delta,0)-f(-delta,0))/(2*delta),(f(0,delta)-f(0,-delta))/(2*delta)])
                det=np.linalg.det(D[:2])
                rank.append(dict(case=key,n=n,step=delta,acc_E=D[0,0],acc_z=D[0,1],jerk_E=D[1,0],jerk_z=D[1,1],
                     det=det,cancel_slope=-D[0,0]/D[0,1],jerk_along=-det/D[0,1],
                     depth_acc_along=D[2,0]-D[2,1]*D[0,0]/D[0,1]))
            print(n,key,rank[-1],flush=True)
            for E in (0.,.001,.01,.1):
                fun=lambda z:obs(prepare(x0,E,arr,z),E,arr)['aw']-ini[0]
                opt=root_scalar(fun,x0=0.,x1=.05*E,xtol=4e-11).root if E else 0.
                for mode,z in ([('plain',0.),('matched',opt)] if E else [('reference',0.)]):
                    x=prepare(x0,E,arr,z)
                    out=obs(x,E,arr);delta=physical(x,E,arr)-ini
                    logs.append(dict(case=key,n=n,E=E,mode=mode,z=z,hidden_rate_change=np.linalg.norm(x-x0),
                          delta_aw=delta[0],delta_jerk=delta[1],delta_ad=delta[2],**out))
                    if n==64:
                        geometry.append(dict(case=key,E=E,mode=mode,**{f'x{i}':v for i,v in enumerate(x)}))
                    if E not in (0.,.01):continue
                    for div in ([8,16] if n==64 else [8]):
                        t=trajectory(x,E,arr,end=.00015,div=div)
                        stats={k:max(abs(r[k]) for r in t) for k in ['con','balance_c','balance_w','condition']}
                        runs.append(dict(case=key,n=n,div=div,E=E,mode=mode,end_d=t[-1]['d'],end_w=t[-1]['w'],
                                     end_aw=t[-1]['aw'],end_ad=t[-1]['ad'],**stats))
                        assert stats['con']<3e-10 and max(stats['balance_c'],stats['balance_w'])<1e-9
                        if n==64 and div==16:
                            for rec in t:time.append(dict(case=key,E=E,mode=mode,**rec))
    write('starts',logs);write('evolution',time);write('sensitivity',rank);write('resolution',runs);write('states',geometry)
    assert min(abs(r['det']) for r in rank)>1
if __name__=='__main__':main()
