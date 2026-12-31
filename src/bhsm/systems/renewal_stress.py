"""Nonlinear mean axial strain of a rotating differential at fixed volume."""
from dataclasses import dataclass
import numpy as np
from scipy.linalg import eigh
from scipy.optimize import root

from . import axial_response as ar, axial_tensor as at, mixed_induction as mi
from . import return_contact as rc, support_formation as sf
from .gap_metric import require


AXIS = np.array([-1., -1., 2.])
CAPS = (rc.radial.CAP, 5*np.pi**2)


@dataclass
class Pattern:
    caps: rc.Caps
    r: float
    layer: np.ndarray
    strain: np.ndarray
    pose: np.ndarray
    omega: float

    @property
    def ratio(self):
        return self.caps.weight@(self.layer/np.cos(self.caps.x))

    def samples(self):
        """Principal frame, spin-connection scalar and two gauge readings."""
        h = np.exp(self.strain[:, None]*AXIS)
        c = self.caps
        beta = c.weight*self.layer/np.cos(c.x)/self.ratio
        k = beta@(h*h).sum(axis=1)/2
        g = c.basis@(beta[:, None]/h)/(self.ratio*np.sqrt(self.r))
        return h, k, [g/np.sqrt(cap) for cap in CAPS]

    def geometry(self, count):
        """Even energy-domain tensor basis. Turn the pole derivative toward x."""
        c = self.caps
        lam = (np.pi-2*c.x-np.sin(2*c.x))/np.pi
        lam *= 2-lam
        _, f, grad = at.modes(np.sin(c.x), c.weight/lam, lam, count*2)
        return f[:, ::2], -grad[:, ::2]


def response(pat):
    """Canonical transverse modes and axial static response on the same caps."""
    c, zeta = pat.caps, pat.ratio
    h, k, read = pat.samples()
    mass = (c.basis*(c.weight*h[:, 0]**2))@c.basis.T

    def stiffness(a):
        e = c.weight*a*a/np.cos(c.x)**2
        d = c.weight/(a*a)
        return ((c.slope*d)@c.slope.T+4*(c.basis*e)@c.basis.T)/zeta**2

    chol = np.linalg.cholesky(mass)
    freq2, axes = eigh(chol.T@stiffness(h[:, 0])@chol)
    trans = chol@axes
    dual = np.linalg.solve(chol.T, axes)
    axial = np.linalg.solve(stiffness(h[:, 2]), read[0][:, 2])
    common = trans.T@read[0][:, 0]
    seed = rc.radial.rotation(c.mu, freq2, common)
    scale = np.sqrt(CAPS[0]/CAPS[1])

    def equations(data, full=False):
        ax, az, bx, bz, ell, scalar, omega = data
        a, b = np.array([ax, 0., az]), np.array([bx, 0., bz])
        rho = scalar/rc.SCALE
        ham = rc.hamiltonian(c, ell, rho, a, b)+(k-mi.K)*mi.T-omega*mi.S[2]/2
        _, vec = np.linalg.eigh(ham)
        q = (vec*[-1., 0., 0., 1.])@vec.conj().T
        g = common/(freq2-omega**2)
        y = np.column_stack((trans@g, np.zeros_like(g), axial))
        j, jn = -mi.expect(q, mi.Q), mi.expect(q, rc.NEUTRAL)
        chi = np.sum(y*read[0], axis=0)*scale**2
        jn /= 1+c.inertia*(1+rho)**2*chi/4
        z = y*(jn*scale)
        y *= j
        vel = omega*(dual@g)
        v, w = np.zeros_like(y), np.zeros_like(z)
        v[:, 1], w[:, 1] = vel*j[0], vel*scale*jn[0]
        if full:
            return rc.pack(q, y, v, z, w, scalar, 0.), omega
        return np.r_[(a-(read[0]*y).sum(axis=0))[[0, 2]],
                     1.e6*(b-(read[1]*z).sum(axis=0))[[0, 2]], ell-mi.expect(q, mi.T)/2,
                     rc.acceleration(c, q, ell, rho, b)*rc.SCALE/(2*c.stiffness),
                     mi.expect(q, mi.S[2])/2+y[:, 0]@v[:, 1]+z[:, 0]@w[:, 1]]

    start = [common@seed.position, 0., 0., -2/c.inertia, 1., 0., seed.omega]
    answer = root(equations, start, tol=1.e-12)
    require(np.linalg.norm(equations(answer.x)) < 1.e-9, "rotating response")
    return equations(answer.x, True)


def pressure(pat):
    """H at fixed rotation data and its derivative per Lambda cos(x)."""
    c, zeta = pat.caps, pat.ratio
    h, k, read = pat.samples()
    s = np.cos(c.x)
    q, y, v, z, w, scalar, _ = rc.unpack(pat.pose)
    a, b = (read[0]*y).sum(axis=0), (read[1]*z).sum(axis=0)
    rho = scalar/rc.SCALE
    t = mi.expect(q, mi.T)
    matter = mi.expect(q, rc.hamiltonian(c, 0., rho, a, b))+(k-mi.K)*t
    scalar_part = (t*t/(8*c.inertia*(1+rho)**2)+c.inertia*
                   (c.stiffness*(rho*(2+rho))**2/4+(1+rho)**2*(b@b)/8))
    j = -mi.expect(q, mi.Q)
    jn = mi.expect(q, rc.NEUTRAL)-c.inertia*(1+rho)**2*b/4
    beta = pat.layer/s/zeta
    derivative = t*h*h*beta[:, None]
    wave = 0.
    momentum = pat.layer[:, None]*mi.expect(q, mi.S)/2
    for field, speed, current, cap in ((y, v, j, CAPS[0]), (z, w, jn, CAPS[1])):
        u, vel, grad = c.basis.T@field, c.basis.T@speed, c.slope.T@field
        momentum += np.cross(u, vel)
        electric = h*h*(vel*vel+(2*u/(zeta*s[:, None]))**2)
        radial = (grad/(zeta*h))**2
        derivative += electric-radial+(beta[:, None]*u*current)/(h*zeta*np.sqrt(cap*pat.r))
        wave += c.weight@(electric+radial).sum(axis=1)/2
    return matter+scalar_part+wave, derivative, momentum


def shear(pat, f, df, coeff):
    """Nonlinear curvature energy, generalized gradient and tangent stiffness."""
    weight = np.pi**2*pat.r*pat.caps.weight
    a = weight*np.cos(pat.caps.x)**2
    q, dq = f@coeff, df@coeff
    u, v = np.expm1(2*q), np.expm1(8*q)
    energy = 6*(a@(dq*dq))+weight@(2*v-8*u)
    grad = 12*df.T@(a*dq)+16*f.T@(weight*(v-u))
    stiff = 12*df.T@(a[:, None]*df)+32*f.T@((weight*(3+4*v-u))[:, None]*f)
    return energy, grad, stiff


def solve(branch, r, count=16, update=True):
    """Alternate the angular inverse, circular equations and mean pressure solve."""
    c = branch.caps
    pat = Pattern(c, r, branch.layer, np.zeros_like(c.x), branch.state, branch.omega)
    f, df = pat.geometry(count)
    coeff = np.zeros(count)
    for _ in range(32):
        _, d, momentum = pressure(pat)
        _, grad, hess = shear(pat, f, df, coeff)
        source = d@AXIS
        force = f.T@(c.weight*source)
        err = np.linalg.norm(grad+force)
        shift = momentum[:, 2]
        if err < 2.e-10 and (not update or max(abs(shift)) < 1.e-9):
            break
        coeff -= np.linalg.solve(hess, force+grad)
        pat.strain = f@coeff
        if update:
            j = -mi.expect(rc.unpack(pat.pose)[0], mi.S)[2]/2
            layer = pat.layer+shift/j
            pat.layer = layer/(c.weight@layer)
            pat.pose, pat.omega = response(pat)
    else:
        raise ValueError("mean pressure iteration did not converge")
    return pat, coeff


def redistribution(pat):
    """A signed material test with fixed normalization and inverse length."""
    c = pat.caps
    h, _, read = pat.samples()
    q, y, _, z, _, scalar, _ = rc.unpack(pat.pose)
    s = np.cos(c.x)
    wgt = c.weight*pat.layer
    b = (read[1]*z).sum(axis=0)
    jn = mi.expect(q, rc.NEUTRAL)-c.inertia*(1+scalar/rc.SCALE)**2*b/4
    source = mi.expect(q, mi.T)*(h*h).sum(axis=1)/2
    for field, current, cap in ((y, -mi.expect(q, mi.Q), CAPS[0]), (z, jn, CAPS[1])):
        source -= ((c.basis.T@field/h)@current)/(pat.ratio*np.sqrt(cap*pat.r))
    source /= pat.ratio*s
    constraints = np.stack([wgt, wgt/s])
    basis = np.column_stack([s**2, s**4])
    a, b = np.linalg.solve(constraints@basis, constraints@s**6)
    f = (s**6-basis@[a, b])/(1+abs(a)+abs(b))
    require(max(abs(constraints@f)) < 1.e-12, "fixed normalization and inverse length")
    return f, wgt@(source*f)


def measurements(pat, coeff):
    """Check pressure in independent test functions as well as in the chosen basis."""
    c = pat.caps
    f, df = pat.geometry(len(coeff))
    energy, d, momentum = pressure(pat)
    cost, grad, _ = shear(pat, f, df, coeff)
    q, dq = f@coeff, df@coeff
    s = np.cos(c.x)
    raw = d@AXIS
    a = np.pi**2*pat.r
    total = raw+16*a*(np.exp(8*q)-np.exp(2*q))
    constant = c.weight@total/2
    central = c.weight@(s*s*total-24*a*s**3*np.sin(c.x)*dq)/2
    plane = c.weight@(s*s*(d[:, 0]-d[:, 1]))/2
    k, trans = rc.harmonics(c)
    slope = ((-1.)**np.arange(len(k))*k)@trans
    _, y, _, z, *_ = rc.unpack(pat.pose)
    polar = 3*((slope@y)**2+(slope@z)**2)@AXIS/pat.ratio**2
    _, work = redistribution(pat)
    require(np.linalg.norm(grad+f.T@(c.weight*raw)) < 2.e-10 and
            max(abs(momentum[:, 2])) < 1.e-9 and min(pat.layer) > 0., "mean inverse")
    require(abs(plane) > .1 and polar < -2.8 and work < -2.e-8, "remaining forces")
    return dict(wave_count=len(c.d), shape_count=len(coeff),
                strain_energy=round(cost, 10), source_energy=round(energy, 10),
                total_energy=round(energy+cost, 10), radius_ratio=round(pat.ratio, 10),
                omega=round(pat.omega, 10), peak_axis_stretch=round(np.expm1(2*max(q)), 10),
                peak_transverse_compression=round(-np.expm1(-max(q)), 10),
                source_gap=round(-c.weight@raw/2, 9),
                constant_residual=round(constant, 11), smooth_test_residual=round(central, 11),
                planar_smooth_test=round(plane, 9), polar_source_coefficient=round(polar, 6),
                redistribution_derivative=round(work, 14))


def audit(support, parent, mixed, path, coupled):
    """Weighted geometry at two resolutions. No previous disturbance is evolved."""
    saved = support["results"]["formation"]["formed"]

    def build(waves, shapes):
        c, r, state, _ = ar.inputs(parent, mixed, path, coupled, count=waves)
        branch = sf.form(c, r, state)
        require(abs(sf.gap(branch, branch.state)-saved["axial_gap"]) < 1.e-7,
                "same stationary reference")
        pat, coeff = solve(branch, r, shapes)
        return measurements(pat, coeff)

    base, fine = build(32, 16), build(40, 32)
    require(abs(fine["constant_residual"]) < 1.e-7 and
            abs(fine["smooth_test_residual"]) < 1.e-9, "weak pressure comparison")
    require(all(abs(fine[k]-base[k]) < 2.e-7 for k in
                ("total_energy", "radius_ratio", "omega", "source_gap")), "refinement")
    decrease = saved["energy"]-fine["total_energy"]
    require(.014 < decrease < .015, "unspecified work outside the projection")
    return dict(scope="mean axial balance in the weighted angular geometry",
                status="conditional", unit="rH", original_axial_gap=saved["axial_gap"],
                assumptions=["fixed intrinsic radius, mass, lapse and carrier",
                             "stationary axisymmetric strain with unit angular determinant",
                             "inverse angular cancellation with the same projected matter and waves"],
                base=base, refined=fine, projected_energy_decrease=round(decrease, 9),
                mean_axial_balance_in_projection=True, instantaneous_pressure_balanced=False,
                free_layer_stationary=False, smooth_tip_demonstrated=False,
                physical_prediction=False, restoration_established=False,
                empirical_reference=None, relative_error=None)
