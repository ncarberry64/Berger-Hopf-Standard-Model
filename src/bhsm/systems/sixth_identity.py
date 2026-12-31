"""Independent compatibility of the mean lapse and the two rigid shifts.

With A the full mean field operator, S the matter vertex adjoint and L the
two number rows, the masked rows i satisfy A_i = Q A_V and
S_i = Q S_V + D L up to discretization errors. V denotes the potential
test (Gauss law). Determine Q on the longitudinal electric columns alone.
The identities on the remaining columns are then independent checks.
"""
import numpy as np
from scipy import linalg as la

from . import triad as tr
from .gap_metric import require


class Identity:
    """Check constrained mean rows without solving for a compensating rate."""

    def __init__(self,t,sky):
        self.t=t
        ix=self.ix=t.test.ix
        i=self.indices=np.flatnonzero(~t.test.keep)
        require(len(i)==3 and i[0]==ix.h.start and
                all(ix.b.start<=k<ix.b.stop for k in i[1:]),"mean masks")
        self.slot=slice(ix.h.start,ix.m)
        require(sky["direct"].shape==(ix.m-ix.h.start,)*2,"optical block size")
        # Neither potential nor longitudinal displacement is an optical field.
        A=t.mat(0.)
        self.Q=la.solve(A[ix.V,ix.L].T,A[i,ix.L].T).T
        S=self.S=t.c.conj().T
        U=S[i]-self.Q@S[ix.V]
        L=t.left
        require(np.linalg.matrix_rank(L)==2,"independent population rows")
        self.D=U@la.pinv(L)
        self.B=U-self.D@L
        self.signed=L*t.slope
        self.stationary=self.signed*t.zero.diag
        self.coupling=self.signed@t.c

    def predict(self,z,action,sky,j,interference):
        """Return complex signed terms using only drives and lower products.

        The two population predictions follow from distinct inputs. One
        projects the signed matter drive at the actual composite frequency.
        The second uses cancellation of all lower-order number products.
        """
        t=self.t
        require(z.imag>0,"past-decaying composite")
        outside=np.asarray(interference)
        require(outside.shape==(2,),"two population interference sums")
        f=action[f"loads_{j}"].sum(axis=0)
        c=action[f"charge_{j}"]
        i=self.indices
        local=f[i]
        optical=sky["load"][j][i-self.slot.start]
        gauss=-self.Q@f[self.ix.V]
        number_source=self.D@(-(t.left@(c*t.slope))/z)
        number_conserved=-self.D@outside
        base=local+optical+gauss
        return dict(local=local,optical=optical,gauss=gauss,
                    number_source=number_source,number_conserved=number_conserved,
                    predicted_source=base+number_source,
                    predicted_number=base+number_conserved)

    def verify(self,row,action,sky,j,interference):
        """Resolve deviations of the solved omitted rows from both predictions.

        All terms are signed so predicted_source plus field_error,
        matter_error, source_error and gauss_error reconstructs row.omitted.
        Scale is a sum of absolute projected contributions without a unit floor.
        """
        t,i,V=self.t,self.indices,self.ix.V
        parts=self.predict(row.z,action,sky,j,interference)
        A=t.mat(row.z)
        M=A[i]-self.Q@A[V]
        k=i-self.slot.start
        poles=1/(row.z-sky["k"])
        M[:,self.slot]+=sky["direct"][k]+np.einsum("k,kij->ij",poles,sky["blocks"][:,k])
        f=action[f"loads_{j}"].sum(axis=0)
        gauss_res=A[V]@row.x+self.S[V]@row.y+f[V]
        # These are operator/solver defects, independent of how small the
        # actual omitted rows happen to be on the chosen physical section.
        field_error=M@row.x
        matter_error=self.B@row.y
        source_error=self.D@(t.left@row.y)-parts["number_source"]
        gauss_error=self.Q@gauss_res
        # Project the matter equation once more. An imperfect stationary
        # null direction is amplified when the beat frequency is tiny.
        matter_res=(t.zero.diag+row.z*t.slope)*row.y+t.c@row.x+action[f"charge_{j}"]
        stationarity_error=-self.D@(self.stationary@row.y)/row.z
        vertex_error=-self.D@(self.coupling@row.x)/row.z
        equation_error=self.D@(self.signed@matter_res)/row.z
        source_roundoff=source_error-(stationarity_error+vertex_error+equation_error)
        source=parts["predicted_source"]
        number=parts["predicted_number"]
        total=source+field_error+matter_error+source_error+gauss_error
        diff=row.omitted-total
        parts.update(field_error=field_error,matter_error=matter_error,
                     source_error=source_error,gauss_error=gauss_error,
                     stationarity_error=stationarity_error,vertex_error=vertex_error,
                     equation_error=equation_error,source_roundoff=source_roundoff,
                     number_error=source-number,reconstruction_error=diff)
        size=sum(abs(parts[k]) for k in ("local","optical","gauss"))
        size+=np.maximum(abs(parts["number_source"]),abs(parts["number_conserved"]))
        den=np.maximum(size,1.e-40)
        result={k:tr.timing_series.pair(x) for k,x in parts.items()}
        result.update(field_operator_norm=la.norm(M,axis=1),
                      matter_operator_norm=la.norm(self.B,axis=1),scale=size,
                      relative_source=abs(source)/den,relative_number=abs(number)/den,
                      relative_reconstruction=abs(diff)/den,
                     relative_roundoff=abs(source_roundoff)/den)
        return result
