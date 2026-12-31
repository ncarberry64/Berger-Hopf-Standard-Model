"""Uniform excess layer on the optical meridian. Physical layer parameters are open."""
import numpy as np
from scipy.special import eval_jacobi

from .gap_metric import require


def basis(y, degree):
    """Rows of orthonormal displacements and angular profiles at a latitude."""
    l = np.arange(degree+1)
    z = (2*np.asarray(y)-1)[..., None]
    e = np.sqrt((4*l+3)/3)*eval_jacobi(l, 0, .5, z)
    k = np.sqrt(2*(l[1:]+1))*eval_jacobi(l[1:], 0, 1, z)
    return e, k


def _projected_gram(m, flux):
    """Project onto every local velocity, including latitudes outside the sheet span."""
    # In the cut measure dr d(s^2) d(az)/(2 pi), sqrt(2)*s has conditional norm one.
    degree = len(m.a)
    x, w = np.polynomial.legendre.leggauss(36)
    t, v = np.polynomial.legendre.leggauss(20)
    r = (1+x)/2
    y = r[:, None, None]**2
    s2 = (1+t[None, :, None])/2
    angle = 2*np.pi*(np.arange(24)+.5)/24
    base = y*s2-(1-y)*(1-s2)*np.cos(angle)**2
    co = 2*y-1-base
    si = 2*np.sqrt(y*(1-y)*(1-s2))*np.sin(angle)
    weight = np.sqrt(2*y)*s2*v[None, :, None]/48
    columns = [r/np.sqrt(2), np.zeros_like(r)]
    if flux is not None:
        columns[1] = -24*(weight*flux.odd(y*s2)).sum(axis=(1, 2))/m.scale
    times = 2*np.pi*np.arange(2*degree+1)/(2*degree+1)
    latitude = [base+co*np.cos(a)+si*np.sin(a) for a in times]
    for j in range(1, degree+1):
        values = np.array([(weight*eval_jacobi(j, 0, 1, z)).sum(axis=(1, 2))
                           for z in latitude])
        coeff = np.sqrt(2*(j+1))*np.fft.rfft(values, axis=0)/len(times)
        columns.append(coeff[0].real)
        for index in range(1, j+1):
            columns.extend([2*coeff[index].real, -2*coeff[index].imag])
    a = np.stack(columns)
    return (a*(w/2))@a.T


class Skin:
    """Normalized displacement, Doppler and stress shapes of a single material layer."""
    def __init__(self, m, flux=None):
        self.m = m
        l = np.arange(len(m.a)+1)
        self.k2 = 4*l*(l+1.5)
        x, w = np.polynomial.legendre.leggauss(2*len(l)+3)
        y = ((1+x)/2)**2
        e, k = basis(y, len(m.a))
        self.c = (e.T*(1.5*y*w))@k
        change = np.column_stack((np.eye(len(l))[0], self.c))
        u = np.column_stack((np.eye(len(m.q))[0], m.k))
        self.u = np.linalg.solve(change.T, u.T).T
        # The inherited sky column requires the original polynomial to condition on r.
        self.has_flux = flux is not None
        residual = m.q-_projected_gram(m, flux)
        if not self.has_flux:
            residual[1, :] = residual[:, 1] = 0.
        self.residual = (residual+residual.T)/2
        require(np.linalg.eigvalsh(self.residual)[0] > -1.e-10, "nonnegative angular variance")
        require(np.max(abs(self.residual@self.u)) < 1.e-10, "local velocity projection")

    def floor(self, incoming):
        """Minimum of the unscaled squared mismatch over all pointwise speeds."""
        a = np.asarray(incoming)
        require(a.shape == (len(self.m.q),), "incoming coefficients")
        require(self.has_flux or a[1] == 0, "inherited sky needs the original flux")
        return max(float(a@self.residual@a), 0.)

    def steady(self, B, mass, inventory):
        """First angular shift, local relative rates and uniform coordinate rate."""
        require(0 < mass < np.inf and np.isfinite(inventory), "inertia and angular inventory")
        m, c = self.m, self.c
        mat = np.diag(1/m.a+1/3)+mass*c.T@c
        cross = -mass*c[0, :, None]
        matrix = np.block([[mat, cross], [cross.T, np.array([[mass+1/6]])]])
        solution = np.linalg.solve(matrix, np.r_[B, inventory])
        first, s = solution[:-1], solution[-1]
        v = -c@first
        v[0] += s
        return first, v, s


def audit(electron):
    """Launch projection and equilibrium at fixed charged moment, not a coupled history."""
    from .recirc_loop import model
    from .transfer_rays import stationary

    flux, gamma = stationary(electron)
    m = model(flux, gamma, 9)
    skin = Skin(m, flux)
    basis_gram = skin.u.T@m.q@skin.u
    require(np.max(abs(6*basis_gram-np.eye(10))) < 1.e-11, "contact normalization")
    u, sky = np.eye(len(m.q))[:2]
    B = -m.k.T@m.bulk[:, 1]
    mass, inventory = 1/6, -5/m.scale
    first, v, speed = skin.steady(B, mass, inventory)
    require(abs(speed/6+mass*v[0]-inventory) < 1.e-12, "layer angular budget")
    require(max(abs(first/m.a+first/3-B-mass*skin.c.T@v)) < 1.e-12, "stationary shift")
    require(max(abs(v+skin.c@first-speed*np.eye(10)[0])) < 1.e-12, "stationary velocity")

    def measure(a):
        raw = a@m.q@a
        optimum = 6*(skin.u.T@m.q@a)
        g = a-skin.u@optimum
        best = g@m.q@g
        exact = skin.floor(a)
        require(exact-1.e-11 <= best <= raw+1.e-11, "conditional velocity bound")
        return dict(zero_relative_rate=round(float(raw), 11),
                    unrestricted_floor=round(exact, 11), modal_floor=round(float(best), 11),
                    residual_fraction=round(float(exact/raw), 10))

    inherited, rigid = measure(sky), measure(-30*u/m.scale)
    require(inherited["unrestricted_floor"] > .06 and rigid["unrestricted_floor"] == 0.,
            "distinct incident preparations")
    return dict(
        status="conditional optical material comparison",
        assumptions=["constant excess stress with equal tension and rest density",
                     "quadratic displacement at a single meridian, free endpoints",
                     "reference angular sky or pure rigid inventory",
                     "frozen reference charged moment for the equilibrium check"],
        degrees=list(range(len(skin.k2))), frequencies_squared=skin.k2.tolist(),
        contact_gram_error_below=1.e-11, rigid_launch=rigid, inherited_launch=inherited,
        equilibrium=dict(inertia=mass, first_signal=round(float(m.read@first/m.scale), 12),
                         speed=round(float(speed/m.scale), 12),
                         layer_angular_momentum=round(float(mass*v[0]*m.scale), 10),
                         ray_angular_momentum=round(float(speed*m.scale/6), 10)),
        layer_to_isotropic_rest_energy=12*mass, sky_alone_inertia_ceiling=1/12,
        physical_layer_selected=False, rest_energy_included_in_parent=False,
        empirical_reference=None, relative_error=None, physical_prediction=False)
