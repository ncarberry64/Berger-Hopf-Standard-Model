"""Work and current required to release the selected optical field."""
import numpy as np

from .circulation_moving import Linked
from .circulation_stress import tensor
from .gap_metric import require
from .release_packet import M, grid, fields
from .release_propagation import modes, project
from .selection_modes import products, rows, vacancy


def old_ledger(electron, old, capture):
    """Recover just the missing angular field integral and test reflection in the old columns."""
    a = Linked(electron, M, 12, 144)
    col, eigen, _ = a.solve()
    stress = tensor(a, col, eigen)
    stored = a.w@stress["field"]
    x, z = np.sqrt(a.y), np.sqrt(1-a.y)
    j1 = -a.w@(x*stress["electric"]*stress["b2"])/a.lam
    j2 = a.w@(z*stress["electric"]*stress["b1"])/a.lam
    child = rows(a, col)
    rho, jr, u, v = products(x, z, vacancy(child), child)
    for row, sign in ((rho, -1), (jr, 1), (z*u-x*v, -1), (x*u+z*v, 1)):
        require(np.max(abs(row-sign*row[::-1])) < 1.e-12, "current parity")
    require(abs(stored-old["electric"]-old["magnetic"]) < 2.e-12 and
            abs(j1+j2) < 1.e-12 and abs(eigen-old["level"]) < 1.e-10, "old field")
    norm = capture["transition"]["stationary"]["norm_squared"]
    require(abs(a.w@(jr**2+u**2+v**2)-norm) < 1.e-19, "transition norm")
    return a.lam, dict(initial_energy=stored, initial_angular=[j1, j2],
                       required_work=old["pair_energy"]-stored,
                       required_angular=[M-j1, -M-j2], transition_norm_squared=norm)


def dual(params, lam):
    """One odd curl probe bounds the time-integrated absolute current."""
    y, w = grid(params["width"], 112)
    sigma, basis = modes(y, 2)
    E, B, _ = fields(y, params)
    # Q = (2y-1)(4y(1-y))^(5/2). Undo mode and scalar normalizations by matching
    # its Hopf component at an interior node.
    j = np.argmin(abs(y-.7))
    Q = (2*y[j]-1)*(4*y[j]*(1-y[j]))**2.5
    require(sigma[2] == -12, "odd probe")
    factor = sigma[2]*Q/basis[2, j, 2].real
    e, b = (factor*project(basis, w, F)[2] for F in (E, B))
    supremum = np.sqrt(20)*(5/6)**2
    impulse = max(abs(e+1j*b), abs(e-1j*b))/(2*lam*supremum)
    return dict(curl=-12, real_supremum=supremum, absolute_current_time_floor=impulse,
                cycles_if_two_units=impulse/(4*np.pi))


def source(sigma, e, b, t, duration, lam):
    """Minimum integrated squared transverse current, duration a multiple of pi."""
    phase = sigma*(t-duration)
    return -2*(np.cos(phase)*e+np.sin(phase)*b)/(lam*duration)


def audit(ledger, params, energy, lam):
    norm = ledger["transition_norm_squared"]
    y, w = grid(params["width"], 112)
    E, B, _ = fields(y, params)
    end_load = 2*w@(M*abs(B[2])/np.sqrt(y*(1-y)))/(np.pi*lam)
    # A real scalar mask in [0,1] has odd amplitude <= 1/2.
    odd_time = np.sqrt(8*energy/(lam*norm))
    cycles = odd_time/(2*np.pi)
    duration = np.pi*np.ceil(np.sqrt(2*energy/lam)/np.pi)
    require(end_load > 2 and duration > 0, "source comparisons")
    return dict(odd_energy_required=energy/2, frozen_odd_energy=0.,
                masked_cycles_lower=cycles, masked_integer_pi_cycles_lower=cycles*np.sqrt(2),
                odd_probe=dual(params, lam), local_terminal_current_floor=end_load,
                distributed_duration_over_pi=round(duration/np.pi),
                distributed_peak_l1_cap=2*np.sqrt(2*energy/lam)/duration,
                distributed_min_integrated_squared=4*energy/(lam*duration),
                transverse_current_prescribed=True, collision_source_selected=False)
