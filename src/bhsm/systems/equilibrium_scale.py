"""Symmetric change in the size of the parent with the contact in place."""
import numpy as np
from scipy.optimize import brentq
from scipy.special import eval_legendre

from . import encapsulation_contact as ec
from .equilibrium_bend import shell, sky_rate
from .gap_metric import require


def profiles(y, n):
    k = 2*np.arange(1, n+1)
    return np.sqrt(1+2*k)*eval_legendre(k, 2*y[..., None]-1)


def fourier(y, x, normal, n):
    """Along each orbit y is a constant plus a frequency-two sinusoid."""
    width = 4*n+1
    t = np.arange(width)*np.pi/width
    b = [profiles((np.sqrt(y)*np.cos(p)+np.sqrt(1-y)*normal*np.sin(p))**2+
                  (x*np.sin(p))**2, n) for p in t]
    return np.fft.fft(b, axis=0)/width


class RadialSky:
    def __init__(self, m, n, order, body):
        self.n = n
        # Both sides give identical integrated responses by exchange and velocity reversal.
        self.free = np.zeros((2*n, n, n))
        for y, u, v, mu, weight, high in shell(body):
            Z, _ = sky_rate(m.flux, np.sqrt(y)*u, np.sqrt(1-y)*v, False, high)
            field = fourier(y, u, mu, n)
            cols = np.einsum("ij,kijl->kl", weight*Z, field[1:2*n+1].real)
            self.free += 4*cols[:, None, :]*profiles(y, n)[None, :, None]
        mu, u, v, weight = ec.directions(order)
        Z, _ = sky_rate(m.flux, u/np.sqrt(2), v/np.sqrt(2), False)
        self.measure = 2*mu*weight*Z
        self.T = ec.flight(.5, mu, u, v)[1][0]
        self.wave = fourier(.5, u, mu, n)

    def evaluate(self, z):
        k = 2*np.arange(1, 2*self.n+1)
        a = -np.einsum("k,kij->ij", k*k/(z*z+k*k), self.free)
        # At the beginning of the leg, backward and forward free responses.
        w = self.wave
        rev = w[0].real/z
        jump = np.zeros_like(rev)
        for i, j in enumerate(k, 1):
            rev = rev+2*z*w[i].real/(z*z+j*j)
            jump += -4*j*w[i].imag/(z*z+j*j)
        # other - own = jump. Integrate the transported correction along this leg.
        factor = 1/np.tanh(z*self.T/2)
        adjoint = rev+.5*factor[..., None]*jump
        return a+np.einsum("ij,ijk,ijl->kl", z*self.measure, adjoint, jump)


class Scale:
    def __init__(self, model, n, spin, photon):
        a = model.a
        s, y, w = model.scale, a.y, model.w
        self.model, self.n = model, n
        ds = np.sign(y-.5)*model.s.deriv()(np.maximum(y, 1-y))
        f, df = [v[:, ::2] for v in ec.sm.radial(y, 0, 0, 2*n+1)]
        face = ec.sm.radial(np.array([.5]), 0, 0, 2*n+1)[0][0, ::2]
        # [U_x] = -w U/s0². S² times any smooth even perturbation satisfies this exactly.
        u = self.u = s[:, None]**2*f
        du = (2*s*ds)[:, None]*f+s[:, None]**2*df
        self.wall = model.center**2*face

        def dot(x, v, g):
            return x.T@((a.w*v)[:, None]*g)

        grad = 4*y*(1-y)
        self.mass = dot(u, 1., u)
        self.stiff = (-6*dot(du, grad, du)-dot(u, 6-12*model.ell*s*s, u)
                      +6*w/model.center**2*np.outer(self.wall, self.wall))
        self.mixed = -2*dot(du, grad*s, df)+4*dot(u, grad*ds, df)
        # At m=0 the constant scalar mode is the total charge constraint.
        state = (model.fields, ((s-1)/model.gamma,), None, None, model.c)
        mode = self.mode = ec.sm.Spectrum(a, state, 0, spin, photon)
        mode.L[0] = 1.
        mode.R[0] = 0.
        self.A = mode.matrix()
        h, _, b, d = [np.array(x).T for x in zip(*(ec.vertices(mode, state, row) for row in f.T))]
        g = np.column_stack([ec.vertices(mode, state, row)[1] for row in u.T])
        j, k = len(mode.D), len(mode.omega)
        self.V = np.zeros((j+2*k, 2*n+2))
        self.V[:j, :n+1] = g
        self.V[:, n+1:] = np.vstack((h, b, d))
        self.source = self.V.copy()
        self.source[:j] *= mode.sign[:, None]
        self.source[j:] = a.lam*np.roll(self.V[j:], k, axis=0)

    def pencil(self, z, sky):
        n = self.n
        m = np.zeros((2*n+2, 2*n+2), complex)
        m[:n+1, :n+1] = self.stiff-6*z*z*self.mass
        m[:n+1, n+1:] = self.mixed
        m[n+1:, :n+1] = self.mixed.T
        m[-n:, -n:] = sky.evaluate(z)
        x = np.linalg.solve(1j*z*np.eye(len(self.A))-self.A, self.source)
        m += self.model.gamma*self.V.T@x
        return m, x

    def direction(self, z, sky):
        m, x = self.pencil(z, sky)
        n = self.n
        keep = np.r_[1:n+1, n+2:2*n+2]
        v = np.ones(2*n+2, complex)
        v[n+1] = 0.
        v[keep] = np.linalg.solve(m[np.ix_(keep, keep)], -m[keep, 0])
        return m@v, v, x@v, m

    def solve(self, sky):
        return brentq(lambda z: self.direction(z, sky)[0][0].real, .55, 2.)

def scale_balance(system, v, x, rate):
    """Project the residual on u=S^2 and eliminate the tension via the static trace."""
    m = system.model
    a, s = m.a, m.scale
    n = system.n+1
    ds = m.s.deriv()(np.maximum(a.y, 1-a.y))
    grad2 = 4*a.y*(1-a.y)*ds**2
    inertia = 6*(a.w@s**4)
    gradient = 12*(a.w@(s**2*grad2))
    cosmological = 4*m.ell*(a.w@s**6)
    trace = -2*m.gamma*a.mu*(a.w@(s**3*m.fields["scalar"]))
    drive = inertia+gradient+cosmological+trace
    direct = system.stiff[0, 0]
    other = (system.stiff[0, 1:]-6*rate**2*system.mass[0, 1:])@v[1:n]
    lapse = system.mixed[0]@v[n:]
    charged = m.gamma*system.V[:, 0]@x
    feedback = other+lapse+charged
    err = max(abs(direct-drive), abs(inertia-6*system.mass[0, 0]),
              abs(drive+feedback-rate**2*inertia))
    require(err < 1.e-8, "scale projection and integrated stationary trace")
    return dict(inertia=inertia, gradient=gradient, cosmological=cosmological,
                signed_mass_trace=trace, drive=drive, projected_rate=np.sqrt(drive/inertia),
                other_scale=other.real, lapse=lapse.real, charged=charged.real,
                response=feedback.real, fractional_response=feedback.real/drive, residual=err)



def measure_scale(model, n, spin, photon, order, body):
    rays = RadialSky(model, n, order, body)
    scale = Scale(model, n, spin, photon)
    rate = scale.solve(rays)
    residual, v, x, m = scale.direction(rate, rays)
    u = scale.u@v[:n+1]
    s, a = model.scale, model.a
    bulk = (a.w@(s**2*u))/(a.w@s**3)
    contact = scale.wall@v[:n+1]/model.center
    j, k = len(scale.mode.D), len(scale.mode.omega)
    charge = scale.mode.R@x[:j]
    err = dict(equation=max(abs(residual)), constraint=abs(residual[n+1]),
               reciprocal=np.max(abs(m-m.T)), phase=max(abs(v.imag)),
               charged=max(abs(1j*rate*x-scale.A@x-scale.source@v)))
    require(max(err.values()) < 1.e-7 and abs(bulk) > .5, "radial equations and nonzero volume")
    return dict(orders=[n, spin, photon, order, body], growth=rate, doubling=np.log(2.)/rate,
                balance=scale_balance(scale, v, x, rate),
                contact_per_parent=(contact/bulk).real, relative_change=(contact/bulk).real-1.,
                charge_norm=np.linalg.norm(charge)/abs(bulk),
                vector_potential_norm=np.linalg.norm(x[j:j+k])/abs(bulk),
                scale_coefficients=(v[:n+1]/bulk).real, lapse_coefficients=(v[n+1:]/bulk).real,
                residuals=err)


def audit(models, stationary):
    rows = []
    for model in models:
        record, = [r for r in stationary["cases"] if r["load"] == model.load]
        for k in record["positive"]:
            model.flux.low = model.flux.family[k-1]
            base = measure_scale(model, 2, 15, 38, 32, 16)
            fine = measure_scale(model, 4, 19, 45, 44, 20)
            error = abs(base["growth"]-fine["growth"])
            require(error < 1.e-6, "radial growth sensitivity")
            rows.append(dict(load=model.load, power=k, base=base, refined=fine,
                             growth_change=error, ratio_change=abs(base["relative_change"]-
                                                                  fine["relative_change"])))
    return dict(cases=rows, order_names=["even nonconstant profiles", "spin", "Maxwell", "surface", "body"],
                normalization="unit fractional change in cube root of proper volume",
                homogeneous_parent_held_fixed=False, full_instability_proved=False)
