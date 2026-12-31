"""Constrained response with the charged pair, Maxwell waves, both shears and passing paths."""
from types import SimpleNamespace

import numpy as np
from scipy import linalg as la

from . import coupled_exchange, coupled_frame, coupled_geometry, coupled_shift, coupled_sky, coupled_tensor
from . import formation_phase as fp
from .gap_metric import require


def paths(blocks):
    """Factor all optical residues in a common basis of physical source profiles."""
    columns, signs, frequencies = [], [], []
    defect = 0.
    for k, block in blocks.items():
        vals, vectors = np.linalg.eigh(block)
        keep = abs(vals) > 1.e-9
        root = np.sqrt(abs(vals[keep]))[:, None]*vectors[:, keep].T
        sig = np.sign(vals[keep])
        defect = max(defect, np.max(abs(root.T@(sig[:, None]*root)-block)))
        columns.extend(root)
        signs.extend(sig)
        frequencies.extend([k]*len(sig))
    return np.array(columns), np.array(signs), np.array(frequencies), defect


def pencil(p, state, count, order, pairs):
    """Hamiltonian and time form before applying the lapse and shift constraints."""
    mode, j = p.mode, p.number
    n, k = len(mode.D), len(mode.omega)
    gamma, lam = p.gamma, mode.a.lam
    m, nt = j+1, 2*pairs
    ts = coupled_geometry.basis(mode.a.y, pairs)
    geom = coupled_geometry.geometry(p, state, count)
    tens = coupled_geometry.bending(p, state, ts)
    gyro, spin, motion = coupled_frame.blocks(mode, state, count, ts)
    blocks, static = coupled_sky.kernels(state, gamma, j, count, order, pairs)
    columns, signs, rates, defect = paths(blocks)
    extra, mixed, omitted = fp.em.dipole(p, state)
    charge = np.column_stack((extra, p.V[:, j:], coupled_tensor.vertex(mode, state, ts),
                              coupled_shift.vertex(mode, state, count)))
    lh, qq = coupled_tensor.static(mode, state, j, ts)
    ten = slice(m, m+nt)
    static[:m, ten] += lh+tens.hs
    static[ten, :m] = static[:m, ten].T
    static[ten, ten] += qq+tens.stiffness
    static[ten, m+nt:] += spin
    static[m+nt:, ten] = static[ten, m+nt:].T
    # Charged, fields, optical, scale, shear, conjugate speeds, lapse, shift.
    c = n+2*k
    s = c+len(signs)
    d = j+nt
    r = s+2*d
    total = r+m+2*count
    h = np.zeros((total, total))
    g = np.zeros_like(h)
    metric, speed = slice(s, s+d), slice(s+d, r)
    shift = slice(r+m, total)
    q = slice(s+j, s+d)
    source = np.r_[r:r+m, s+j:s+d, r+m:total]
    g[:n, :n] = np.diag(mode.sign)
    g[n:n+k, n+k:c] = g[n+k:c, n:n+k] = np.eye(k)/lam
    h[:c, :c] = g[:c, :c]@p.A
    g[c:s, c:s] = np.diag(signs)
    h[c:s, c:s] = np.diag(signs*rates)
    kin = la.block_diag(np.diag(geom.kin[:j]), tens.mass)
    g[metric, speed] = g[speed, metric] = kin
    g[q, q] = gyro
    h[s:s+j, s:s+j] = -p.stiff/gamma
    h[s:s+j, q] = tens.us[1:]
    h[q, s:s+j] = tens.us[1:].T
    h[speed, speed] = kin
    h[s:s+j, r:r+m] = -mixed/gamma
    h[r:r+m, s:s+j] = h[s:s+j, r:r+m].T
    # Replace the single-tensor square completion by the projected full families.
    h[shift, shift] = (geom.shift+np.outer(geom.cross[-1], geom.motion[-1])
                       +motion.T@la.solve(tens.mass, motion))
    h[speed, shift] = np.vstack((geom.cross[:j], -motion))
    h[shift, speed] = h[speed, shift].T
    h[:c, s:s+j] = p.V[:, :j]
    h[s:s+j, :c] = h[:c, s:s+j].T
    h[:s, source] = np.vstack((charge, columns))
    h[source, :s] = h[:s, source].T
    h[np.ix_(source, source)] += static
    scale = np.r_[np.ones(n), np.full(2*k, np.sqrt(lam)), np.ones(s-c),
                  np.tile(1/np.sqrt(abs(kin.diagonal())), 2),
                  np.full(m+2*count, 1/np.sqrt(abs(geom.kin[0])))]
    outer = np.outer(scale, scale)
    return SimpleNamespace(h=h*outer, g=g*outer, scale=scale, geom=geom, dipole=omitted,
                           n=n, k=k, c=c, s=s, q=q, m=m, r=r, j=j, d=d, rates=rates, columns=columns,
                           ray_error=gamma*defect, dipole_tensor=tens.us[0], pairs=pairs,
                           stress_error=np.max(abs(static[:m, ten]-tens.expected)))


class Response:
    def __init__(self, a, state, orders):
        j, spin, wave, count, order, pairs = orders
        self.orders = orders
        self.state = state
        self.p = p = fp.ec.Parent(a, state, j, spin, wave)
        self.d = d = pencil(p, state, count, order, pairs)
        r, m = d.r, d.m
        self.g = g = d.g[:r, :r]
        self.ginv = inv = g.copy()
        inv[d.s:, d.s:] = la.inv(g[d.s:, d.s:])
        self.c = c = d.h[r:r+m, :r]
        self.beta = beta = -la.solve(d.h[r+m:, r+m:], d.h[r+m:, :r]) if count else np.zeros((0, r))
        self.h = h = d.h[:r, :r]+d.h[:r, r+m:]@beta
        self.raw = a0 = inv@h
        self.b = b = inv@c.T
        ca = c@a0
        self.constraints = np.vstack((c, ca))
        self.lapse = -la.solve(ca@b, ca@a0)
        self.generator = a0+b@self.lapse
        self.checks = dict(inverse=np.max(abs(g@inv-np.eye(r))), symmetry=np.max(abs(d.h-d.h.T)),
                           stress=d.stress_error, rays=d.ray_error, constraint_bracket=np.max(abs(c@b)),
                           shift_bracket=np.max(abs(c@inv@d.h[:r, r+m:]), initial=0.))

    def initial(self, saved):
        """Release the archived phase family with the exact longitudinal momentum condition."""
        p, d = self.p, self.d
        a = p.mode.a
        h, k, mom, _ = coupled_shift.profiles(a, self.state, p.gamma)
        spin = fp.phase_data(p.mode, self.state, (h, k))
        # Reimpose the same two dipole constraints before computing the spectrum.
        indices = np.r_[d.s:d.s+d.j, d.s+d.d:d.s+d.d+d.j]
        sub = self.constraints[:, indices]
        rhs = self.constraints[:, :d.n]@spin
        compat = la.null_space(sub.T).T@rhs
        weights = np.r_[la.solve(compat[:, :2], -compat[:, 2]), 1.]
        weights /= la.norm(spin@weights)
        x = np.zeros(d.r)
        x[:d.n] = spin@weights
        x[indices] = la.lstsq(sub, -rhs@weights)[0]
        f = fp.ec.sm.radial(a.y, 1, 0, d.m)[0]
        s = 1+p.gamma*self.state[1][0]
        speed = p.gamma*.5*(f.T@(a.w*(mom@weights)/s))
        self.weights = weights
        self.checks.update(launch_constraint=max(abs(self.constraints@x)),
                           phase_change=max(abs(weights-saved["weights"])), shift_at_release=la.norm(self.beta@x),
                           speed=max(abs(speed-np.r_[0., (d.scale[indices]*x[indices])[d.j:]])),
                           initial_density=la.norm(p.mode.R@x[:d.n]), initial_current=la.norm(p.mode.B@x[:d.n]))
        return x

    def modes(self, x):
        """Resolve the release on the constrained subspace. Check each reconstructed equation."""
        d = self.d
        space = la.null_space(self.constraints)
        z, right = la.eig(space.T@self.generator@space)
        coeff = la.solve(right, space.T@x)
        v = space@right
        columns = np.vstack((v, self.lapse@v, self.beta@v))
        full = d.scale[:, None]*columns
        vertex, stiff, mixed = d.dipole
        missing = (self.p.gamma*vertex@full[:d.c]-stiff@full[d.s:d.q.start]
                   -mixed@full[d.r:d.r+d.m]+self.p.gamma*d.dipole_tensor@full[d.q]
                   +6*d.geom.motion[0]@full[d.r+d.m:]*z)
        self.checks.update(equations=np.max(abs(d.h@columns-(d.g@columns)*z)),
                           omitted_scale=max(abs(missing)), projected_rows=np.max(abs(self.constraints@v)),
                           initial_value=max(abs(v@coeff-x)))
        return z, columns, coeff

    def observable(self, gradient):
        """The circle on the charge zero includes its own tensor metric variation."""
        d, p = self.d, self.p
        face = fp.ec.sm.radial(np.array([.5]), 1, 0, len(p.mode.R))[0][0]
        ts = coupled_geometry.basis(np.array([.5]), d.pairs)[0]
        op = np.zeros((3, len(d.scale)))
        op[0, :d.n] = face@p.mode.R/gradient
        op[1, d.s:d.q.start] = p.face/p.scale
        op[2, d.q] = .5*ts[:, 2, 2].real
        return op*d.scale

    def angular(self, columns):
        """Signed angular form of each sector, including the spin-frame entry."""
        d = self.d
        y = (columns.conj()*(d.g@columns)).real
        return np.array([np.sum(sub, axis=0) for sub in (y[:d.n], y[d.n:d.c], y[d.c:d.s],
                                                          y[d.s:d.r])])

    def observables(self, solution, gradient):
        d = self.d
        real = d.scale[:, None]*solution
        rho = self.p.mode.R@real[:d.n]
        potential = real[d.n:d.n+d.k]
        electric = real[d.n+d.k:d.c]
        magnetic = np.roll(potential*self.p.mode.omega[:, None], d.k//2, axis=0)
        marker = self.observable(gradient)@solution
        circle = marker.sum(axis=0)
        population = d.columns[:, :d.m].T@real[d.c:d.s]
        shear = real[d.q]
        def norm(matrix):
            return la.norm(matrix, axis=0)
        return dict(circle=abs(circle), charge_zero=abs(marker[0]), scale_at_zero=abs(marker[1]),
                    tensor_at_zero=abs(marker[2]), density=norm(rho), sky_density=norm(population),
                    shear_odd=norm(shear[:d.pairs]), shear_even=norm(shear[d.pairs:]),
                    shift=norm(real[d.r+d.m:]), lapse=norm(real[d.r:d.r+d.m]),
                    magnetic_tor=norm(magnetic[:d.k//2]), magnetic_pol=norm(magnetic[d.k//2:]),
                    electric_tor=norm(electric[:d.k//2]), electric_pol=norm(electric[d.k//2:]),
                    gauss=norm(self.p.mode.a.lam*rho/np.sqrt(self.p.mode.L[:, None])))


    def contour(self, x, center, observable, radius=.0001, order=12):
        """Extract the retarded residue in the original pencil without using a modal basis."""
        d = self.d
        start = np.r_[x, np.zeros(len(d.g)-len(x))]
        initial = d.g@start
        fields = slice(d.s, None)
        matter = slice(0, d.c)
        paths = slice(d.c, d.s)
        hv = d.h[matter, fields]
        rv = d.h[paths, fields]
        # Propagate independent sources plus geometric columns through the charged resolvent.
        rhs = np.column_stack((initial[matter], hv))
        total = 0j
        for change in radius*np.exp(2j*np.pi*np.arange(order)/order):
            z = center+change
            coupled = la.solve(z*d.g[matter, matter]-d.h[matter, matter], rhs)
            free = rv/((z-d.rates)*d.g.diagonal()[paths])[:, None]
            op = z*d.g[fields, fields]-d.h[fields, fields]-hv.T@coupled[:, 1:]-rv.T@free
            reduced = initial[fields]+hv.T@coupled[:, 0]
            metric = la.solve(op, reduced)
            charged = coupled[:, 0]+coupled[:, 1:]@metric
            total += change*(observable[matter]@charged+observable[fields]@metric)
        return total/order

    def transfer(self, column, rate):
        """Angular exchange of one mode per unit squared charged amplitude.

        Keep the lapse and shifts as columns of the unreduced action. This
        attributes their mediation in this gauge without assigning them an
        independent angular momentum.
        """
        d = self.d
        v = column/la.norm(column[:d.n])
        count = (len(v)-d.r-d.m)//2
        cuts = [0, d.n, d.c, d.s, d.q.start, d.q.start+d.pairs, d.q.stop,
                d.r, d.r+d.m, d.r+d.m+count, len(v)]
        # Integrate over each source group before forming the pairwise currents.
        parts = np.zeros((len(v), len(cuts)-1), complex)
        for i, (l, r) in enumerate(zip(cuts[:-1], cuts[1:], strict=True)):
            parts[l:r, i] = v[l:r]
        flux = (parts.conj().T@(d.h@parts)).imag
        group = np.eye(4)[[0, 1, 2]+[3]*7]
        merged = group.T@flux@group
        angular = self.angular(v[:, None])[:, 0]
        self.checks.update(transfer_symmetry=np.max(abs(flux+flux.T)),
                           transfer_balance=np.max(abs(merged.sum(axis=1)-rate*angular)))
        return dict(half_angular_rate=merged, via_geometry=flux[:3, 3:])

    def growth(self, freq, modes, coeff, x, gradient):
        """Check the leading separated growing contribution via a transpose projection."""
        d = self.d
        idx = np.argsort(freq.imag)[::-1]
        lead = idx[0]
        column = modes[:, lead]
        obs = self.observable(gradient)@column
        time = column[:d.r].T@self.g
        coefficient = (time@x)/(time@column[:d.r])
        pole = coeff[lead]*obs.sum()
        pieces = self.angular(column[:, None])[:, 0]
        energy = np.vdot(column, d.h@column)
        reverse = np.vdot(column, d.g@column)
        self.checks.update(projection=abs(coefficient*obs.sum()-pole),
                           pole_energy=abs(energy), pole_angular=abs(reverse))
        require(abs(pole) > 1.e-9 and abs(pole) > 1.e4*self.checks["projection"], "excited mode")
        rest = self.observable(gradient).sum(axis=0)@modes[:, idx[1:]]*coeff[idx[1:]]
        other = float(sum(abs(rest)))
        high, next_rate = freq.imag[idx[:2]]
        require(high > next_rate+1.e-7, "isolated fastest growth")
        norm = la.norm(column[:d.n])**2
        cuts = self.p.mode.cuts
        spin = [la.norm(column[l:r])**2/norm for l, r in zip(cuts[:-1], cuts[1:], strict=True)]
        ix = np.argmax(abs(column[:d.n]))
        path = column[d.c:d.s]
        resonant = (d.g.diagonal()[d.c:d.s]*(d.rates == -1))@(abs(path)**2)/norm
        return dict(transfer=self.transfer(column, high), spin_power=spin, strongest_charged_frequency=self.p.mode.D[ix],
                    strongest_charged_fraction=abs(column[ix])**2/norm, path_minus_one=resonant,
                    frequency=freq[lead].real, growth=high, doubling=np.log(2)/high,
                    residue=fp.ec.pair(pole), magnitude=abs(pole),
                    components=list(map(fp.ec.pair, obs*coefficient)),
                    second_rate=next_rate, other_envelope=other,
                    dominance_time=np.log(other/abs(pole))/(high-next_rate),
                    angular_per_unit_sideband=pieces/la.norm(column[:d.n])**2,
                    positive_rates=int(sum(freq.imag > 1.e-8)))


def restore_leading(response, record):
    """Recover a scaled full column from four saved geometric profiles, without diagonalization.

    The launch phase is already included. Each canonical path amplitude is
    reconstructed in the current factorization's basis at its own frequency.
    """
    require(tuple(record["orders"]) == tuple(response.orders), "same projection for saved profiles")
    d = response.d
    z = complex(record["leading"]["frequency"], record["leading"]["growth"])
    v = np.zeros(len(d.g), complex)
    def read(name):
        parts = np.asarray(record["profile"][name])
        return parts[:, 0]+1j*parts[:, 1]

    v[d.s:d.s+d.d] = np.r_[read("scale"), read("tensor")]
    v[d.r:] = np.r_[read("lapse"), read("shift")]
    v /= d.scale
    c, s = d.c, d.s
    # The charged-Maxwell block and the path variables interact through geometry.
    v[:c] = la.solve(z*d.g[:c, :c]-d.h[:c, :c], d.h[:c, s:]@v[s:])
    v[c:s] = (d.h[c:s, s:]@v[s:])/((z-d.rates)*d.g.diagonal()[c:s])
    speed = slice(d.s+d.d, d.r)
    v[speed] = la.solve(d.h[speed, speed], z*(d.g[speed]@v)-d.h[speed]@v)
    residual = la.norm(d.h@v-z*(d.g@v))/la.norm(v)
    optical = d.columns[:, :d.m].T@v[c:s]
    matter = response.p.mode.R@v[:d.n]
    relative = [la.norm(actual-read(key))/la.norm(read(key)) for key, actual in (
        ("charge", matter), ("optical_density", optical),
        ("potential", v[d.n:d.n+d.k]*d.scale[d.n:d.n+d.k]),
        ("field_momentum", v[d.n+d.k:c]*d.scale[d.n+d.k:c]))]
    require(max(residual, *relative) < 1.e-7, "recover saved growing mode")
    return z, v


def study(a, state, orders, saved, gradient, keep=False):
    """Propagate one release and measure its observable and conservation errors."""
    r = Response(a, state, orders)
    d = r.d
    x = r.initial(saved)
    freq, modes, coeff = r.modes(x)
    branch = r.growth(freq, modes, coeff, x, gradient)
    turns = np.linspace(0., 1., 129)
    solution = modes@(coeff[:, None]*np.exp(-2j*np.pi*freq[:, None]*turns))
    values = r.observables(solution, gradient)
    sector = r.angular(solution)
    energy = np.sum(solution.conj()*(d.h@solution), axis=0).real
    r.checks.update(energy_drift=np.ptp(energy), angular_drift=np.ptp(sector.sum(axis=0)))
    circle = r.observable(gradient).sum(axis=0)@solution
    delta = r.observable(gradient)[0]@solution
    orig = saved["end"]
    result = dict(orders=orders, dimension=len(freq), weights=r.weights, checks=r.checks, leading=branch,
                  end={k: v[-1] for k, v in values.items()}, peak={k: max(v) for k, v in values.items()},
                  energy=energy[0], angular=sector.sum(axis=0)[0], angular_transfer=sector[:, -1]-sector[:, 0],
                  end_circle=fp.ec.pair(circle[-1]), end_charge_zero=fp.ec.pair(delta[-1]),
                  previous_end_change=abs(delta[-1]-complex(orig["zero_real"], orig["zero_imag"])))
    if keep:
        # Use the full equations, independently of the temporal eigenbasis.
        index = np.argmax(freq.imag)
        readout = r.observable(gradient).sum(axis=0)
        residue = r.contour(x, freq[index], readout)
        beam = complex(*branch["residue"])
        r.checks["contour"] = abs(beam-residue)
        side = coupled_exchange.compare(r.p.mode, state)
        dz = modes@((freq*coeff)[:, None]*np.exp(-2j*np.pi*freq[:, None]*turns))
        joint = coupled_exchange.joint(r, solution, dz, readout, branch["frequency"], beam)
        r.checks.update(mirror=max(side.values()), joint=max(joint["errors"].values()))
        # Store the response in the launch phase, independent of any eigensolver sign.
        body = modes[:, index]*coeff[index]*d.scale
        def pairs_for(v):
            return list(map(fp.ec.pair, v))
        result["profile"] = dict(scale=pairs_for(body[d.s:d.q.start]), tensor=pairs_for(body[d.q]),
                                 lapse=pairs_for(body[d.r:d.r+d.m]), shift=pairs_for(body[d.r+d.m:]),
                                 charge=pairs_for(r.p.mode.R@body[:d.n]),
                                 potential=pairs_for(body[d.n:d.n+d.k]),
                                 field_momentum=pairs_for(body[d.n+d.k:d.c]),
                                 optical_density=pairs_for(d.columns[:, :d.m].T@body[d.c:d.s]))
        result.update(series=values, turns=turns, contour=fp.ec.pair(residue), exchange=side, both=joint)
    require(max(r.checks.values()) < 1.e-8 and r.checks.get("contour", 0.) < 1.e-11,
            "constraints, angular exchange and independent evolution")
    return result


def audit(electron, circulation, joint, prior):
    """One physical release at three increasing sets of cutoffs, with no new histories."""
    gradient = joint["results"]["marker"]["charge_y_derivative"]
    old = prior["results"]["phase"]["refined"]
    a, state = fp.ec.build(electron, circulation)
    orders = [(12, 19, 45, 12, 44, 10), (14, 22, 50, 14, 50, 14), (16, 24, 54, 16, 54, 16)]
    scan = [study(a, state, row, old, gradient, keep=row == orders[-1]) for row in orders]
    changes = []
    for x, y in zip(scan, scan[1:]):
        shift = dict(rate=abs(x["leading"]["growth"]-y["leading"]["growth"]),
                     coefficient=la.norm(np.subtract(x["leading"]["residue"], y["leading"]["residue"])),
                     end_circle=la.norm(np.subtract(x["end_circle"], y["end_circle"])),
                     end_paths=abs(x["end"]["sky_density"]-y["end"]["sky_density"]))
        changes.append(shift)
    require(max(changes[-1].values()) < 1.e-8, "dominant mode and first return refine")
    return dict(scan=scan, changes=changes,
                assumptions=["saved opposed charged columns and smooth stationary compensating population",
                             "same infinitesimal phase family with the S^3 momentum correction",
                             "first angular sector of each axis plus real conjugates",
                             "finite projection of lapse, scale, both transverse shifts and both shear families",
                             "initially unperturbed canonical Maxwell and path variables"],
                orders=["non-dipole scalar", "spin", "Maxwell per polarization", "shift per family",
                        "orbital quadrature", "tensor per family"],
                spin_order=["added upper side", "added lower side", "missing upper side", "missing lower side"],
                angular_order=["charged", "Maxwell", "paths", "metric"],
                geometry_order=["scale", "odd shear", "even shear", "metric speeds", "lapse",
                                "toroidal shift", "poloidal shift"],
                coordinate="zero scalar dipole, transverse shift, two transverse trace-free families",
                previous_scalar_end=old["end"]["circumference"],
                first_harmonic_only=True, all_rates_converged=False, formation_derived=False)
