"""Time-dependent mean and second harmonic in the original unscaled basis.

For a carrier K write D = K + i d/dt. The stored state is (x, D x, y, m),
where x is the field column, y the four signed matter sidebands and m_l the
induced optical force at flight harmonic l. The imposed pair multiplies
the original direct quadratic sources. Only the induced optical terms
enter the pole states. Extra stress enters as a separate sky load.
"""
import numpy as np
from scipy import linalg as la

from . import deformation_matter as dm
from .gap_metric import require


class EvenBlock:
    """One retained quadratic pair, with the diagonal implicit solve cached."""

    def __init__(self, run, case, mat, direct, blocks, k, carrier, dt):
        require(dt > 0, "positive even-sector stage step")
        self.dt, self.carrier, self.frequency = dt, carrier, case.z
        b = self.b = 1j/dt
        z = self.z = carrier+b
        t = case.test
        sky = self.sky = slice(t.ix.h.start,t.ix.m)
        use = self.use = t.keep
        self.poles = np.asarray(k)
        # The integrated residue is symmetric by construction. Match the
        # symmetrization in triad.driven without moving the pole locations.
        self.blocks = blocks if hasattr(t,"symmetric_blocks") else (blocks+blocks.swapaxes(1,2))*.5
        self.weight = 1/(z-self.poles)
        self.reference = (case.wave,case.matter)
        plus, minus, zero = mat(1.), mat(-1.), mat(0.)
        B, C = (plus-minus)*.5, (plus+minus)*.5-zero
        self.history = b*np.hstack((B+z*C,C))[use]
        # diag_j(D) = sign_owner * (ev - sign_owner E - side D).
        trans = case.trans
        slope = np.empty(len(trans.diag))
        for slot, sign in zip(trans.slices,(-1.,1.,1.,-1.),strict=True):
            slope[slot] = sign
        diag = trans.diag+slope*(z-case.z)
        self.matter_old = b*slope/diag
        self.matter_pair = -case.charge/diag
        vertex = t.full_vertex if hasattr(t,"full_vertex") else dm.vertex(run.bg,t,trans)
        self.matter_field = -(vertex[:,use]/diag[:,None])
        self.back = vertex[:,use].conj().T.copy()
        self.source = case.loads.sum(axis=0).astype(complex)
        self.source[sky] += case.optical

        op = np.asarray(mat(z),complex).copy()
        op[sky,sky] += .5*(direct+direct.T)+np.einsum("k,kij->ij",self.weight,self.blocks)
        reduced = op[np.ix_(use,use)]+self.back@self.matter_field
        self.scale = np.maximum(np.max(abs(reduced),axis=1),1.)**-.5
        self.factor = la.lu_factor(reduced*np.outer(self.scale,self.scale))

    def initial(self, amplitude):
        """Retarded quadratic preparation at the original complex frequency."""
        x, y = (amplitude*a for a in self.reference)
        m = (self.blocks@x[self.sky])/(self.frequency-self.poles)[:,None]
        return x, self.frequency*x, y, m

    def stage(self, initial, amplitude, extra):
        """Solve a simultaneous diagonal stage. Extra has the sign of the load."""
        x0, v0, y0, m0 = initial
        b = self.b
        y = self.matter_old*y0+self.matter_pair*amplitude
        rhs = -amplitude*self.source
        rhs[self.sky] -= extra+b*(self.weight@m0)
        retained = rhs[self.use]+self.history@np.concatenate((x0,v0))-self.back@y
        x = np.zeros_like(rhs)
        u = self.scale*la.lu_solve(self.factor,self.scale*retained)
        x[self.use] = u
        y += self.matter_field@u
        m = self.weight[:,None]*(self.blocks@x[self.sky]+b*m0)
        return x, self.z*x-b*x0, y, m

    def check(self):
        """Largest relative norm defect over the four harmonic-state columns."""
        ref = self.initial(1.)
        factor = 1+1j*self.dt*(self.frequency-self.carrier)
        actual = self.stage(tuple(factor*x for x in ref),1.,0.)
        return max(la.norm(x-y)/max(la.norm(y),1.e-30)
                   for x,y in zip(actual,ref,strict=True))
