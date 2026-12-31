"""Restoring radius versus the signed matter direction when charge and fields evolve."""
import numpy as np

from .gap_metric import require
from .lepton_pressure import K, mode


def matrices(r, mass, d, rate=1.):
    """Variables in crossing time: log dilation, speed, fractional amount, two spin,
    connection and its conformal speed. Hessian is of R0 times the stored energy.
    """
    require(rate > 0 and mass > 0 and d > 0 and r > 0, "positive screened mobile state")
    x = mass*r
    row = mode(x, d)
    z, s = row["z"], row["scalar"]/2
    energy = np.hypot(K-d*z, x)
    a, c = 4*np.pi*r**3, r
    linear = 6*a+4*a*r
    op = np.zeros((7, 7))
    op[0, 1] = 1.
    op[1, [0, 2, 3]] = [-linear/a, c/a, -2*x*z/a]
    op[2, :3] = rate, 0., -rate
    op[3, 4] = -2*energy
    op[4, [0, 3, 5]] = -2*x*z, 2*energy, 2*s
    op[5, 6] = 1.
    op[6, [3, 5]] = 4*d*s, -4.
    form = np.diag([linear, a, c, -2*energy, -2*energy, 2/d, .5/d])
    form[0, 2] = form[2, 0] = -c
    form[0, 3] = form[3, 0] = 2*x*z
    form[3, 5] = form[5, 3] = -2*s
    return op, form


def growth(r, mass, d, rate=1.):
    """Recover the real parts from dissipation, avoiding roundoff near imaginary roots."""
    matrix, form = matrices(r, mass, d, rate)
    diff = np.eye(7)[0]-np.eye(7)[2]
    residual = form@matrix+matrix.T@form+2*r*rate*np.outer(diff, diff)
    require(np.max(abs(residual)) < 1.e-11 and np.sum(np.linalg.eigvalsh(form) < 0) == 2,
            "signed energy and dissipation")
    values, v = np.linalg.eig(matrix)
    quadratic = (v.conj()*(form@v)).real.sum(axis=0)
    real = -r*rate*np.abs(diff@v)**2/quadratic
    require(max(abs(real-values.real)) < 1.e-11 and np.sum(real > 0) == 2,
            "two expanding spin directions")
    idx = int(np.argmax(real))
    return dict(positive_real_part=float(f"{real[idx]:.7g}"),
                frequency=float(f"{abs(values[idx].imag):.9g}"),
                per_parent_time=float(f"{real[idx]/r:.7g}"),
                growing_dimensions=2, decaying_dimensions=5)


def audit(saved, muon, d):
    """Lift the earlier reduced stability test to the full seven-dimensional linearization."""
    weights = muon["family"]
    masses = dict(e=float(weights["e_tau"]), mu=float(weights["mu_tau"]), tau=1.)
    cases = {}
    for name, mass in masses.items():
        row = saved["results"]["pressure"]["renewed"]["rows"][name]
        radius = row["r"]
        require(abs(4*np.pi*radius**3*(2+radius)-radius-mode(radius*mass, d)["load"])
                < 1.e-9 and row["largest_real_part"] < 0, "old radial branch")
        cases[name] = dict(radial_only=row["largest_real_part"], **growth(radius, mass, d))
    return dict(status="conditional linear instability of the unrestricted signed pair",
                assumptions=["lowest screened connection, common clock and unit renewal",
                             "Bloch vector allowed to rotate toward the negative-energy mode",
                             "no Pauli blocking, independent scalar, weak difference or delayed return"],
                cases=cases, physical_prediction=False, empirical_reference=None, relative_error=None,
                physical_decay_derived=False, instability_rate_is_width=False)
