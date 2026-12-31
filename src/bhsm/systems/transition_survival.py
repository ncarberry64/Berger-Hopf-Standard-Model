"""One prepared state and its complementary channels. No physical lifetime fit."""
from fractions import Fraction as Q

import numpy as np

from .gap_metric import require
from .transition_shells import multiplicity


def projected_hamiltonian(energy, source, daughters):
    """Finite star projection. The daughter block may include mutual interactions."""
    g, d = np.asarray(source, complex), np.asarray(daughters, complex)
    require(np.isscalar(energy) and np.isreal(energy) and np.isfinite(energy)
            and g.ndim == 1 and g.size > 0 and d.shape == (len(g), len(g))
            and np.isfinite(g).all() and np.isfinite(d).all()
            and np.allclose(d, d.conj().T, rtol=0, atol=1.e-14), "unitary projection")
    return np.block([[np.array([[energy]]), g.conj()[None, :]], [g[:, None], d]])


def resolvent(energy, source, daughters, z):
    """Parent entry of (z-H)^(-1). Positive imaginary argument for the retarded limit."""
    h = projected_hamiltonian(energy, source, daughters)
    require(np.isfinite(z) and z.imag > 0, "upper half plane required")
    d, g = h[1:, 1:], h[1:, 0]
    return 1/(z-energy-np.vdot(g, np.linalg.solve(z*np.eye(len(d))-d, g)))


def weighted_sum(parent, cutoff):
    """Sum all final spin multiplicities against inverse excess-energy bounds."""
    require(type(cutoff) is int and cutoff >= 0, "nonnegative cutoff")
    return sum(Q(sum(multiplicity(parent, s, b, k-b)
                     for b in range(k+1) for s in (-1, 1)), k+2) for k in range(cutoff+1))


def loss_bound(coupling, channels, weight):
    """Upper bound for any time, assuming half the free gap remains as a form."""
    require(coupling > 0 and weight >= 0 and channels >= 1, "positive inputs")
    # 1 - Z <= 2 * sum |R g|^2/(2 + total). Also P_out <= 4(1-Z).
    return 2*channels*coupling**2*weight/Q("3.14")**4


def audit(weak):
    rows = weak["results"]
    rates = rows["rates"]["channels"]
    counts = {"mu": 1, "tau": 2}
    strengths = set()
    lifetime_scales = {}
    for parent, number in counts.items():
        names = [key for key in rates if key.startswith(parent+"_")]
        require(len(names) == number, "charged daughter inventory")
        widths = []
        for key in names:
            size = Q(rows["levels"]["channels"][key]["initial_MR"])
            require(0 < size <= Q("1.5") and size**2+Q(9, 4) < Q("2.5")**2,
                    "initial gap")
            strengths.add(Q(rates[key]["C_times_M_squared"])/size**2)
            widths.append(Q(rates[key]["partial_width_over_M"]))
        lifetime_scales[parent] = format(float(1/sum(widths)), ".9g")
    require(len(strengths) == 1, "inconsistent initial contact across families")
    strength = strengths.pop()
    results = {}
    for cutoff in (4, 12, 32, 64):
        weight = [weighted_sum(h, cutoff) for h in (1, -1)]
        row = {}
        for parent, number in counts.items():
            bounds = [loss_bound(strength, number, w) for w in weight]
            require(max(bounds) < Q(".000105"), "projected survival bound")
            row[parent] = [str(b) for b in bounds]
        results[str(cutoff)] = row
    return {
        "scope": "frozen reference projection, one occupied initial state per calculation",
        "assumptions": ["only the indicated leptonic daughters through total level cutoff",
                        "contact off-diagonal coupling, unitary time evolution",
                        "daughter energy minus parent remains above half the free gap as a form"],
        "C_over_R_squared": str(strength), "axes": "total level cutoff, parent family, signs + then -",
        "uniform_upper_bound_loss_and_optimal_formation": results,
        "inverse_of_summed_continuum_partial_widths_in_mass_units": lifetime_scales,
        "survival_prob_at_cutoff_64_above": "0.999895",
        "infinite_cutoff_at_fixed_contact_authorized": False, "physical_prediction": False,
        "empirical_reference": None, "relative_error": None,
    }
