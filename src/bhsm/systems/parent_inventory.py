"""Free lowest-level preparation costs relative to the filled negative subspace."""
from fractions import Fraction as Q

import numpy as np

from .gap_metric import fmt, require

X = np.array([[0., 1.], [1., 0.]])
Z = np.diag([1., -1.])
J = Z@X
K = 1.5


def prepare(alpha, mu, d, angle):
    """One spin sector, signed reference, and its least-energy common complement."""
    require(abs(np.vdot(alpha, alpha)-1) < 1.e-10 and -1 < d < 1, "weights")
    b = X@alpha.conjugate()
    r, s = np.sqrt((1+d)/2), np.sqrt((1-d)/2)
    c, f = J@alpha.conjugate(), np.exp(1j*angle)*(J@b.conjugate())
    add, remove = np.r_[r*alpha, s*b], np.r_[r*c, s*f]
    other = np.column_stack([np.r_[s*alpha, -r*b], np.r_[s*c, -r*f]])
    H = K*np.kron(Z, X)+mu*np.kron(np.eye(2), Z)
    ev, vectors = np.linalg.eigh(other.conj().T@H@other)
    occ = other@vectors[:, ev < 0]
    common = occ@occ.conj().T
    return H, common+np.outer(remove, remove.conj()), common+np.outer(add, add.conj())


def costs(alpha, mu, d, angle):
    """Analytic minima for the same reference before and after the swap."""
    b = X@alpha.conjugate()
    plus, minus = K*X+mu*Z, -K*X+mu*Z
    h = np.vdot(alpha, plus@alpha).real
    u = np.vdot(alpha, plus@(J@alpha.conjugate()))
    v = np.vdot(b, minus@(J@b.conjugate()))
    mixed = ((1-d)*u+(1+d)*v*np.exp(1j*angle))/2
    baseline = 2*np.hypot(K, mu)-np.hypot(d*h, abs(mixed))
    return baseline-d*h, baseline+d*h


def audit(finite, recoil):
    state = finite["results"]["screened"]
    mu = Q(state["mu0"])
    require(Q(".00044") < mu < Q(".00045") and
            recoil["double"]["occupied"] == recoil["double"]["subtracted"] == 2
            and recoil["slip"]["offset_ceiling"] == "1/10000", "initial inventory")
    # At launch the axis displacement is <= mu*epsilon/sin(E0).
    emax = Q(1501, 1000)
    require(Q(9, 4)+mu**2 < emax**2 and emax/(8*Q(".99")) < Q(".19"),
            "transverse rest energy")
    require(Q(1, 4)+Q(".19")**2 < Q(".54")**2, "common compression")
    lower = 6-2*Q("1.04")*mu
    increment = 2*mu
    require(lower > Q("5.999") and lower-8*mu > Q("5.995") and lower > 6600*increment,
            "relative cost bound")
    return {
        "status": "conditional free preparation bound at launch",
        "assumptions": ["round lowest modes, instantaneous free spectral splitting",
                        "reference measured from filled negative subspace within this block",
                        "Pauli occupations, spin-balanced swap, empty targets and filled deficits",
                        "no independent accounting for the energy outside this finite block"],
        "single_energy_sign_has_nonzero_relative_degree": False,
        "two_spin_preparation_R_energy_above": "5.999",
        "two_spin_preparation_R_pressure_trace_above": "5.995",
        "swap_R_free_energy_at_most": fmt(float(increment)),
        "preparation_to_positive_free_swap_ratio_above": 6600,
        "physical_vacuum_selected": False, "binding_energy_inferred": False,
        "empirical_reference": None, "relative_error": None, "physical_prediction": False,
    }
