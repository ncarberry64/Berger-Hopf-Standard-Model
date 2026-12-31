"""Resolve the existing relative transition across a cut before reading spin or charge."""
import numpy as np
from scipy.interpolate import CubicSpline

from . import differential_charge as dc, mixed_induction as mi, return_contact as rc
from .gap_metric import require


def sectors(sol):
    pat = sol.contact
    q = rc.unpack(pat.pose)[0]
    eigen, vectors = np.linalg.eigh(q)
    u, v = vectors[:, -1], vectors[:, 0]
    require(np.linalg.norm(eigen-[-1, 0, 0, 1]) < 1.e-9, "single signed transition")
    X = np.outer(u, v.conj())
    # Local representation on a kernel with either, both or neither endpoint inside.
    out = {}
    for a, b, key in [(0, 0, "outside"), (1, 0, "arrival"), (0, 1, "departure"), (1, 1, "inside")]:
        spin = (a*mi.S@X-b*X@mi.S)/2
        charge = b-a
        casimir = np.sum(abs(spin)**2)
        if a != b:
            require(abs(casimir-.75) < 1.e-12, "one endpoint")
        turn = (-1)**(a+b)
        require(turn == (-1)**charge, "central character")
        out[key] = dict(charge=charge, rotation_2pi=turn, spin_squared_mean=round(casimir, 10),
                        axial_mean=round(float(np.vdot(X, spin[2]).real), 10))
    return out


def readout(sol):
    c = sol.contact
    m = sol.material
    x = c.caps.x
    zeta = c.ratio
    N = rc.radial.CAP*zeta*c.r
    mass = dc.mass(m.F)
    outside = dc.remainder(m.F)
    cross = mass*outside
    a, b = np.pi/8, np.pi/4
    p = float(CubicSpline(x, mass)(a))
    farther = float(CubicSpline(x, outside)(b))
    # Conditional monopole flux for each ordered transition endpoint pair.
    factor = .5/(N*zeta*m.lam*np.cos(x)**3)
    cost = sol.dx@(factor*2*cross)
    require(0 < cost and 0 < p < 1 and abs(sol.dx@m.P-1) < 1.e-10, "radial norm")
    return dict(cut_mass=round(p, 10), straddling_each_way=round(p*(1-p), 10),
                straddling_either_way=round(2*p*(1-p), 10),
                across_collar_each_way=round(p*farther, 10),
                conditional_minimum_radial_energy=round(cost, 11))


def audit(renewal, sol, base):
    branches = sectors(sol)
    coarse, fine = readout(base), readout(sol)
    require(abs(coarse["conditional_minimum_radial_energy"]-fine["conditional_minimum_radial_energy"])
            < 2.e-9 and abs(coarse["cut_mass"]-fine["cut_mass"]) < 1.e-7, "refined flux")
    energy = max(row["energy"] for row in renewal["results"]["profile"]["impulses"])
    ratio = fine["conditional_minimum_radial_energy"]/energy
    require(2.7 < ratio < 2.9, "energy test")
    return dict(assumptions=["rank-one transition from the removed leg to the added leg",
                             "shared material distribution, one electric generator and its dual",
                             "energy test only if endpoints are physical sectors obeying radial Gauss law"],
                status="conditional local symmetry and Gauss test in the assigned representation",
                branches=branches, readout=fine, ratio_to_larger_disturbance=round(ratio, 7),
                physical_sector_weights_derived=False, wave_charge_generated=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
