"""Can two scalar work components be defined independently of a lift?"""
from packets import *
def main():
    rows=[]
    for n in (48,64,80):
        arr=basis(n)
        for case,raw in start.items():
            x=prepare(raw,0.,arr)
            _,_,g,H=evaluate(x,0.,arr)
            v=x[10:20];J=trace(x)[4];R=np.vstack((J,np.eye(10)[0]-J))
            C=H[20:,:10];D=v@H[10:20,:10]-g[:10]
            full=np.vstack((R,C,D))
            U=null_space(full)
            assert U.shape==(10,1)
            u=U[:,0]
            if u[np.argmax(abs(u))]<0:u=-u
            def lift(constraints):
                Y=np.vstack((R,constraints))
                A=np.linalg.solve(H[:10,:10],Y.T)
                return A@np.linalg.solve(Y@A,np.eye(len(Y))[:,:2])
            L0=lift(C)
            L1=lift(np.vstack((C,D)))
            for key,W in [('canonical',chart()),('alternate',chart(-np.eye(3)[0])),
                             ('archive',L0[:,[1,0]]@np.array([[1.,-1.],[0.,1.]])),
                             ('energy',L1[:,[1,0]]@np.array([[1.,-1.],[0.,1.]]))]:
                assert np.max(np.abs(R@W-np.array([[0.,1.],[1.,-1.]])))<1.e-9
                snap=wave(x,np.pi/8,.042*np.pi/4,n,.01)
                # At zero field in the parent, test leading perturbing work
                # normalized to 0.01. No packet-dependent velocity adjustment here.
                for sector,force in [('carrier',g[:10]),('E',snap['E']['load']),('M',snap['M']['load'])]:
                    A,B=force@W
                    rows.append(dict(case=case,n=n,chart=key,sector=sector,A=A,B=B,
                                con=max(abs(C@W).ravel()),energy_c=D@W[:,0],energy_w=D@W[:,1],
                                energy_common=D@W.sum(1),kernel_work=force@u,
                                **{'axis'+str(i+1):r for i,r in enumerate(traces(x)@W[:,0])}))
            assert abs(snap['E']['load']@u)>1.e-6
    write('projections',rows)
if __name__=='__main__':main()
