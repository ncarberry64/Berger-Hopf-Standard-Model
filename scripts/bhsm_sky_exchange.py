"""Rebuild canonical momentum, radial stress and torque on the full optical histories."""
from contextlib import ExitStack
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts import bhsm_passing_regions as calc
from bhsm.systems import sky_exchange as se
b=calc.b


def main():
    grids={50:72,62:104,70:116}
    a=b.arguments(__doc__,grids)
    n,k=a.primary,a.order
    s=calc.inputs(n)
    g=b.tr.kin.Orbits(s.r.response,k,grids[k])
    with TemporaryDirectory(prefix="bhsm_torque_") as folder,ExitStack() as stack:
        def allocate(tag,shape):
            return calc.old.cached(stack,Path(folder),tag,shape)
        x=se.integrate(s,g,allocate)
    info=dict(grid=[k,g.steps],linear_grid=s.r.orders[2:],columns=se.FIELDS,
          max_stationary_flux=np.max(abs(x[:,0,2:4])),
          max_split_error=np.max(abs(x[:,:,4]-x[:,:,5:8].sum(axis=2)))/np.max(abs(x[:,:,4])),
          degree=4,checkpoint_parent="0717e8fd",physical_prediction=False)
    print(info,flush=True)
    b.save("torque"+str(k),s.digest,dict(profiles=x),[dict(key=p) for p in se.KEYS],info,a.write,n)


if __name__=="__main__":
    main()
