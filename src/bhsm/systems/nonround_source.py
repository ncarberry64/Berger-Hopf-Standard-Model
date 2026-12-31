"""Charged flux, signed currents and scalar coupled to the finite N12 cap.

Use real and imaginary columns so directional variations can be checked by
complex step. The local charged contact is already in the canonical matrix.
"""
from math import pi, sqrt

import numpy as np
from scipy.linalg import eigh

from .gap_metric import require
from .nonround_action import boundary, grid, response, edge, R0
from .nonround_field import assemble, basis
from .passage_modes import Path


def minus_i(a):
    return a[..., ::-1]*[1., -1.]


def square(a):
    return (a*a).sum(axis=-1)


def signed(q, p):
    return 2*(q[:, 1]@p[:, 0]-q[:, 0]@p[:, 1])


def reference(radial, radius, a):
    """Real normal basis of the saved round convention at the reference clock."""
    s = np.sin(2*radial.chi)
    carrier = grid(len(s))[3]
    block = assemble(radial, radius, 0., 2*radius, radius*s,
                     128*pi*pi*radius**5*carrier, radius, a*a/4, radius)
    eig, phi = eigh(block.stiffness, block.mass)
    phi *= np.sign(radial.trace@phi)
    f = np.sqrt(eig)
    # Minus sign implements the positive round heavy vertex convention.
    return f, -phi/np.sqrt(2*f), -(block.mass@phi)*np.sqrt(f/2)


class Source:
    """One projected matter copy. The common scalar energy is halved for a pair."""
    def __init__(self, initial, weak, passage, family, preparation, order=12, points=96,
                 legendre=False, proper=False):
        self.radius = float(boundary(initial)[0])
        path = Path.saved(weak, family, 1.)
        self.yukawa = np.array(path.y)
        self.n = n = len(self.yukawa)
        self.sign = np.r_[1., -np.ones(n-1)]
        self.radial = basis(order, points)
        self.legendre = legendre
        self.proper = proper
        self.o, self.points = order, points
        self.order = slots = (len(initial)-2)//8
        j = 6*slots+2
        self.edge = edge(slots)
        chi, w, mat, carrier = grid(points, slots)
        self.mat, self.carrier = mat[[0, 1, 2, 9, 11]], carrier
        self.cn, self.sn = np.cos(chi), np.sin(chi)
        self.wall = self.edge[2, j:]
        self.lapse_map = np.vstack((self.mat[3, :, j:j+slots], self.wall[:slots]))
        self.shift_map = self.mat[4, :, j+slots:]
        self.run = passage["results"]["cycle"]["runs"][family+"_1"]
        if preparation == "empty":
            self.a0 = path.initial
            prepared = np.r_[1., np.zeros(n+2)].astype(complex)
        else:
            prefix = {"delayed": "pause_path_after_turn", "immediate": "no_pause_path"}[preparation]
            saved = self.run[prefix]["inward_field"]
            self.a0 = float(saved["vR"])
            prepared = np.array(saved["amplitudes"], float)@np.array([1., 1j])
        self.W, self.k = 2*pi*pi*self.a0**2, self.a0**2/8
        self.f, self.qref, self.pref = reference(self.radial, self.radius, self.a0)
        self.pack = np.r_[prepared[:n], self.qref[:, :3]@prepared[n:],
                          -1j*self.pref[:, :3]@prepared[n:]]
        self.start = np.r_[0., 0., self.pack.view(float)]
        require(abs(self.diagnostics(self.start)["charge"]-1) < 1.e-9, "loaded charge")

    def unpack(self, state):
        return np.split(state[2:].reshape(-1, 2), [self.n, self.n+self.o])

    def diagnostics(self, state):
        a, q, p = self.unpack(state)
        field = signed(q, p)
        positive = square(self.pref.T@q-self.qref.T@minus_i(p)).sum()
        negative = square(self.pref.T@q+self.qref.T@minus_i(p)).sum()
        return dict(heavy=square(a[0]), exits=square(a[1:]).sum(), field_charge=field,
                    charge=field+square(a).sum(), positive_reference=positive,
                    negative_reference=negative)

    def block(self, y, scalar):
        c, a, b, n, beta = self.mat@y
        c, a, b, n = R0*np.exp(c), R0*self.cn*np.exp(a), R0*self.sn*np.exp(b), np.exp(n)
        length = np.sqrt(a*a+b*b)
        carrier = response(y, len(c))[0] if self.proper else self.carrier
        coupling = 4*pi*pi*length**5*carrier
        x = c**-2+3*(self.cn/a)**2+3*(self.sn/b)**2-(beta/n)**2
        if self.legendre:
            coupling = coupling*(1+x**3)
        radius, lapse = boundary(y)
        r = radius/self.radius
        mass = (self.a0*scalar*r)**2/4
        block = assemble(self.radial, n, beta, c, a*b/length, coupling, lapse, mass, radius)
        return block, (a, b, x), r

    def evaluate(self, y, state, hessian=True, profile=False):
        """Coordinate energy, its metric derivatives and canonical evolution."""
        s, momentum = 1+state[0], state[1]
        a, q, p = self.unpack(state)
        block, (aa, bb, x), r = self.block(y, s)
        rate, m = block.clock, block.m
        e = np.sqrt(2.25+2*m*self.yukawa**2)
        ratio = self.sign*1.5/e
        j = np.sqrt((1-ratio)*np.r_[1., np.full(self.n-1, .5)]/8)/pi
        dj = j*ratio*(1+ratio)/2
        j0 = j@a
        jx = sqrt(3)*minus_i((self.sign*j)@a)
        # Both current vertices act on the same displacement and momentum.
        data = np.vstack((q, p, j0, jx))
        acted = block.matrix@data
        force, velocity = np.split(acted[:-2], 2)
        phi, tangent = acted[-2:]/rate
        free = e+np.r_[0., np.full(self.n-1, 3.)]
        pop = square(a)
        spectator = 1.5*signed(q, p)
        sub = 2*j[0]**2/m
        matter = free@pop+spectator+sub*pop[0]
        normal = free.copy()
        normal[0] += sub
        radial = self.radial
        d = radial.value@velocity
        slope = radial.prime@q
        flux = radial.value@q
        beta, n, c, orbit = block.shift, block.lapse, block.radial, block.orbit
        u = d-beta[:, None]*slope
        w = radial.weights/(3*block.coupling*orbit)
        massweight = w*c/n
        t = massweight*square(u)
        grad = w*n/c*square(slope)
        pot = 3*w*n*c*square(flux)/orbit**2
        mixed = 2*massweight*(u*slope).sum(axis=1)
        # Log derivatives of the fiber, quotient radius and optional Legendre weight.
        f = aa**2/(aa**2+bb**2)
        weight = t-grad-pot
        value = t-grad-3*pot
        factor = 3*x*x/(1+x**3) if self.legendre else 0.
        radial_g = -t-grad+pot-2*weight*factor/c**2
        a_g = (1-f)*value+weight*(5*f-6*factor*(self.cn/aa)**2)
        b_g = f*value+weight*(5*(1-f)-6*factor*(self.sn/bb)**2)
        lapse_g = t+grad+pot+2*weight*factor*(beta/n)**2
        shift_g = mixed-2*weight*factor*beta/n**2
        wall_force = (m*(square(phi)+square(tangent))+2*jx@tangent)
        free_slope = (e-2.25/e)@pop+sub*(ratio[0]*(1+ratio[0])-2)*pop[0]
        current_slope = 2*(phi@(dj@a)+sqrt(3)*tangent@minus_i((self.sign*dj)@a))
        mass_force = free_slope+current_slope+2*m*(square(tangent)-square(phi))
        kin = momentum**2/(2*self.W*r**2)
        scalar_pot = self.W*self.k*r**4*(state[0]*(2+state[0]))**2/4
        wall = rate*(matter+wall_force+.5*(kin+scalar_pot))
        radius_g = rate*(mass_force-kin+2*scalar_pot)-wall
        dr = self.edge[0]-np.tanh(2*(self.edge[1]@y))*self.edge[1]
        g = (np.stack([radial_g, a_g, b_g, lapse_g, shift_g]).ravel()
             @self.mat.reshape(-1, len(y))+wall*self.edge[2]+radius_g*dr)
        if self.proper:
            carrier, derivative, _ = response(y, len(c))
            g += (weight/carrier)@derivative
        energy = rate*(matter+.5*(kin+scalar_pot))+(acted*data).sum()
        if profile:
            return dict(bulk_lapse=lapse_g, bulk_shift=shift_g,
                        normal=t+grad+pot, momentum=mixed, wall=wall, wall_log_radius=radius_g,
                        shape=np.stack((radial_g, a_g, b_g)),
                        clock=rate, phi=phi, tangent=tangent, q=q, velocity=velocity,
                        j0=j0, jx=jx, trace_mass=m, block=block)
        da = rate*minus_i(normal[:, None]*a+j[:, None]*phi
                          -sqrt(3)*(self.sign*j)[:, None]*minus_i(tangent))
        dq = velocity+1.5*rate*minus_i(q)
        dp = -force+1.5*rate*minus_i(p)
        ds = rate*momentum/(self.W*r**2)
        dpi = -rate*(2*mass_force/s+self.W*self.k*r**4*s*state[0]*(2+state[0]))
        rhs = np.r_[ds, dpi, np.vstack((da, dq, dp)).ravel()]
        if not hessian:
            return energy, g, rhs
        # Constrained partial Legendre transform. First hold velocity fixed,
        # then add the inverse-mass correction for varying optimal velocity.
        l, b = self.lapse_map, self.shift_map
        tw = square(radial.trace@velocity)/(3*rate*m)
        nn, nb, bs = grad+pot-t, -mixed, -2*massweight*square(slope)
        kn = kb = 0.
        if self.legendre:
            # Differentiate the additional inverse material weight.
            xn, xb = 2*(beta/n)**2, -2*beta/n**2
            kn, kb = factor*xn, factor*xb
            second = 6*x/(1+x**3)-factor**2
            nn = nn-2*kn*(t+grad+pot)+weight*(second*xn*xn-2*kn-kn**2)
            nb = nb-kn*mixed-kb*(t+grad+pot)+weight*(second*xn*xb-2*kb-kn*kb)
            bs = bs-2*kb*mixed+weight*(second*xb*xb-2*factor/n**2-kb**2)
        ll = (l.T*np.r_[nn, wall-2*tw])@l
        lb = (l[:-1].T*nb)@b
        h = np.block([[ll, lb], [lb.T, (b.T*bs)@b]])
        for col in range(2):
            left = (radial.value.T*(massweight*u[:, col]*(1+kn)))@l[:-1]
            left += np.outer(radial.trace, l[-1])*(radial.trace@velocity[:, col])/(3*rate*m)
            right = (radial.value.T*(massweight*(slope[:, col]+kb*u[:, col])))@b
            cross = np.hstack((left, right))
            h += 2*cross.T@np.linalg.solve(block.mass, cross)
        return energy, g, rhs, .5*(h+h.T)
