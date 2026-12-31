"""A reciprocal first-order contact test about the neutral unit optical reference."""
from math import pi, sqrt
import numpy as np
from scipy.linalg import block_diag, expm
from .gap_metric import require


class Contact:
    """One reference transition, both Maxwell frequency signs and the matching scalar sky."""
    def __init__(self, a):
        self.energy = 2*a.energy
        self.gamma = gamma = a.lam/3
        self.b, self.D, self.K = 6/gamma, 240/gamma, 6*118/gamma
        current = -6*a.mu/(a.energy*sqrt(2772))
        self.mass = -6.5*current
        self.omega = np.array([10., 12., -10., -12.])
        # Curl polarization projection and oscillator normalization cancel the frequency factor.
        self.g = current*sqrt(a.lam/44)*np.array([-1., 1., -1., 1.])
        self.k = np.r_[np.arange(-10., 0, 2), np.arange(2., 11, 2)]
        self.B = 4*(1.5/gamma)*self.k/11
        self.C = np.sqrt(abs(self.B))
        self.u = self.C/self.D
        self.y = self.k*self.u
        self.denom = self.D**2-self.b*(self.k@self.B)
        require(self.denom > 0, "regular projected clock")
        self.A = np.stack([self.apply(z) for z in np.eye(15)]).T
        self.G = np.diag(np.r_[1., np.sign(self.omega), np.sign(self.k)])
        self.G[5:, 5:] -= self.b*(np.outer(self.u, self.y)+np.outer(self.y, self.u))
        self.H = self.G@self.A

    def clock(self, z):
        r = z[5:]
        return (self.D*(self.mass*z[0]-self.K*(self.u@r))
                +self.b*((self.C*self.k**2)@r))/self.denom

    def apply(self, z):
        """Return i times the optical derivative after eliminating the two constraints."""
        c, light, r = z[0], z[1:5], z[5:]
        return np.r_[self.energy*c-self.g@light+self.mass*(self.u@r),
                     self.omega*light-np.sign(self.omega)*self.g*c,
                     self.k*r+np.sign(self.k)*self.C*self.clock(z)]

    def independent_energy(self):
        """Quadratic work calculated before eliminating the scale."""
        h = block_diag(self.energy, np.diag(abs(self.omega)), np.diag(abs(self.k)))
        h[0, 1:5] = h[1:5, 0] = -self.g
        h[0, 5:] = h[5:, 0] = self.mass*self.u
        h[5:, 5:] -= self.K*np.outer(self.u, self.u)+self.b*np.outer(self.y, self.y)
        return h

    def energy_bound(self):
        """All-time bound on the transition from a state with zero reference coherence."""
        m, h, op = self.energy, self.H, self.A
        # For capture use reciprocity of the propagator in G. For release start in e0.
        # The spectator block of (A-M)z controls its norm via its smallest singular value.
        low = np.linalg.eigvalsh(h)[0]
        gap = np.linalg.svd(op[1:, 1:]-m*np.eye(14), compute_uv=False)[-1]
        source = op[:, 0].copy()
        source[0] -= m
        r = sqrt(source@h@source/low)
        raw = (r+np.linalg.norm(source)*sqrt(m/low))/gap
        return low, gap, raw**2


def audit(a):
    d = Contact(a)
    require(np.max(abs(d.independent_energy()-d.H)) < 1.e-10, "constrained work")
    low, gap, limit = d.energy_bound()
    require(low > 1.9 and gap > .99, "positive energy and reference separation")
    t = pi
    flow = expm(-1j*t*d.A)
    for form in (d.G, d.H):
        require(np.max(abs(flow.conj().T@form@flow-form)) < 1.e-10, "energy or angular work")
    require(np.max(abs(flow.T@d.G-d.G@flow)) < 1.e-11, "reciprocal transfer")
    capture = abs(flow[0, 2])**2
    release = abs(flow[2, 0])**2
    require(abs(capture-release) < 1.e-23 and 0 < capture < limit, "reverse channel")
    roots = np.linalg.eigvals(d.A)
    require(max(abs(roots.imag)) < 1.e-10, "real constrained spectrum")
    def sci(v):
        return float(f"{v:.7g}")
    return dict(reference="isotropic neutral optical comparison, linear occupied orbital",
                dimension=len(d.A), positive_work_floor=round(float(low), 9),
                spectator_singular_gap=round(float(gap), 9),
                absolute_spectator_norm_squared_bound_estimate=sci(limit),
                paired_frequencies=np.sort(roots.real).round(8).tolist(),
                unit_incident_12_at_pi=sci(capture), reverse_12_at_pi=sci(release),
                unit_incident_12_at_two_pi=sci(abs((flow@flow)[0, 2])**2),
                reverse_ray_norm_squared_at_pi=sci(np.linalg.norm(flow[5:, 0])**2),
                reverse_scale_amplitude_at_pi=sci(abs(d.u@flow[5:, 0])),
                reverse_lapse_amplitude_at_pi=sci(abs(d.clock(flow[:, 0]))))
