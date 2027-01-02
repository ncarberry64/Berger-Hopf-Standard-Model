"""Optional direct comparison to local BHSM v17.60. Run with checkout as first argument."""
from cap import *
import sys
root=Path(sys.argv[1])
sys.path[:0]=[str(root),str(root/'src')]
from bhsm.interface.aether_n3_exact_full_local_action_jet_v17_60 import exact_full_action_jet_at_state as old
out=[]
for n in [48,64,80]:
    for case,raw in start.items():
        x=prepare(raw,0.,basis(n))
        O=old(3,x[:10],x[10:20],x[20:],points=n)
        V,g,H=map(np.asarray,jet(x,0.,basis(n)))
        d=dict(n=n,case=case,dL=abs(V-float(O.value)),dg=np.max(abs(g-np.asarray(O.gradient,dtype=float))),
                dH=np.max(abs(H-np.asarray(O.hessian,dtype=float))))
        print(d,flush=True);out.append(d)
        assert max(d['dL'],d['dg'],d['dH'])<1e-7
write('archive_check',out)
