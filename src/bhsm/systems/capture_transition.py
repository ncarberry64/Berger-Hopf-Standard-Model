"""Reference occupation, reciprocal electromagnetic conversion and a finite optical test."""
from math import atan, pi
import numpy as np

from .gap_metric import require
from .loop_launch import Overlap, energy_phase
from .selection_modes import products, radial, rows, vacancy


def precursor(electron, release):
    """Test the earlier overlapping preparation against a filled negative free subspace."""
    r = Overlap(electron, 12)
    a = r.a
    x, y, _, _ = r.unpack(r.initial(energy_phase(release)))
    vals, vecs = np.linalg.eigh(a.free)
    negative = np.linalg.norm(vecs[:, vals < 0].T@(x+1j*y))**2
    gap = np.hypot(7.5, a.mu)-a.energy
    threshold = 2*a.energy+gap*(1-np.sqrt(63)/32)
    beta = atan(a.mu/6.5)
    time = (pi/2-beta)/(2*pi*a.mu)
    require(.15 < negative < .16 and threshold > release, "occupied reference constraint")
    return dict(negative_weight=round(float(negative), 12),
                occupancy_violation=round(float(np.sqrt(negative)), 12),
                equal_density_energy_floor=round(float(threshold), 10),
                free_ground_pair=round(float(2*a.energy), 12),
                unit_clock_minimum_cycles_for_one_orbital=round(time, 7),
                eight_cycle_bound=round(float(np.sin(beta+16*pi*a.mu)**2), 11))


def spectrum(a, col, level, count=26):
    """Off-diagonal current between the two stationary columns at angular numbers (5,-5)."""
    y, w = a.y, a.w
    x, z = np.sqrt(y), np.sqrt(1-y)
    h = x*z
    child = rows(a, col)
    rho, jr, j1, j2 = products(x, z, vacancy(child), child)
    f, df = radial(y, a.n, -a.n, count)
    ell = 2*(a.n+np.arange(count))
    L = ell*(ell+2)
    density = f.T@(w*rho)
    along = f.T@(w*(x*j1+z*j2))
    side = a.n*f.T@(w*jr/h)+df.T@(w*2*h*(-z*j1+x*j2))
    gradient = -a.n*f.T@(w*(j1/x-j2/z))+df.T@(w*2*h*jr)
    square = w@(jr**2+j1**2+j2**2)
    sigma = np.stack([-ell, ell+2], axis=1)
    proj = (sigma*along[:, None]+side[:, None])/np.sqrt(sigma**2+L[:, None])
    require(np.max(abs(gradient+2*level*density)) < 1.e-11, "transition continuity")
    require(abs(np.sum(proj**2)+np.sum(gradient**2/L)-square) < 1.e-20, "current projection")
    return sigma.ravel(), proj.ravel(), float(square)


def endpoint(a, together):
    """Analytic free overlap at equal densities for the two directions of passage."""
    leg = a.mu/a.energy
    if together:
        return np.array([12]), np.array([leg*6*np.sqrt(2/11)])
    m = np.arange(6)
    c = a.v[:, :6].T@(a.w*6*a.y**5)
    # At k=0 only the positive Killing mode remains.
    omega = np.stack([-2*m, 2*m+2], axis=1)
    amplitude = leg*c[:, None]*np.sqrt(abs(omega)/(4*m[:, None]+2))
    return omega.ravel()[1:], amplitude.ravel()[1:]


def coupling(alpha, omega, b):
    return np.sqrt(alpha/(np.pi*abs(omega)))*b


def one_quantum(alpha, energy, sigma, amp, square):
    """One charged pair versus single transverse quanta, no parent change."""
    omega = abs(sigma)
    g = coupling(alpha, omega, amp)
    gap = float(np.min(abs(omega-energy)))
    g2 = float(g@g)
    bessel = alpha*square/(pi*min(omega))
    bound = 4*bessel/gap**2
    require(0 < g2 <= bessel*(1+1.e-12) and gap > .99, "off-resonance comparison")
    def sci(v):
        return float(f"{v:.10g}")
    return dict(gap=round(gap, 11), norm_squared=sci(square),
                modes=[dict(curl=int(s), current=sci(coef), coupling=sci(abs(v)))
                       for s, coef, v in zip(sigma, amp, g) if abs(coef) > 1.e-13],
                coupling_squared=sci(g2), probability_bound_estimate=sci(bound))


def audit(a, old):
    alpha = a.lam*pi/2
    c, e, _ = a.solve()
    require(abs(old["level"]-e) < 1.e-10, "stationary level")
    sig, b, size = spectrum(a, c, e)
    fsig, fb, _ = spectrum(a, a.seed, a.energy)
    free = -6*a.mu/(a.energy*np.sqrt(2772))
    require(max(abs(fb[2:])) < 1.e-15 and abs(fb@fb-free**2) < 1.e-20,
            "free transition coefficient")
    # A separate charge cutoff and quadrature, same stationary target.
    from .circulation_moving import Linked
    other = Linked(a.electron, 5, order=20, grid=176)
    u, ee, _ = other.solve()
    _, fine, area = spectrum(other, u, ee, 36)
    require(abs(area-size) < 1.e-20 and max(abs(fine[:len(b)]-b)) < 1.e-14,
            "transition resolution")
    results = dict(stationary=one_quantum(alpha, old["pair_energy"], sig, b, size),
                   stationary_level_gap=one_quantum(alpha, 2*e, sig, b, size),
                   free_linked=one_quantum(alpha, 2*a.energy, fsig, fb, free**2),
                   scale_matrix_element=round(abs(free)*6.5, 14))
    for together in (True, False):
        sigma, amplitudes = endpoint(a, together)
        label = "free_together" if together else "free_opposed"
        results[label] = one_quantum(alpha, 2*a.energy, sigma, amplitudes, amplitudes@amplitudes)
    together = results["free_together"]
    g2 = together["coupling_squared"]
    together["two_state_maximum"] = float(f"{4*g2/(together['gap']**2+4*g2):.10g}")
    together["current_gain_squared_over_linked"] = 504
    results["missing_after_frequency_twelve"] = round(old["pair_energy"]-12, 11)
    results["continuous_actions_for_12_and_14"] = [
        round((14-old["pair_energy"])/2, 12), round((old["pair_energy"]-12)/2, 12)]
    return results
