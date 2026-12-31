"""Exchange work across a deformable optical layer with recurrent rays and a charged pair."""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.interpolate import make_interp_spline

from .gap_metric import require
from .opposing_pair import Pair
from .preparation_joint import joint
from .preparation_stress import controls
from .preparation_waves import Waves
from .recirc_loop import T


def start(layer, case, waves):
    """Choose material and sky data once, without driving the subsequent trajectory."""
    if case == "joint":
        return joint(layer, waves)[:3]
    require(case in ("neutral", "angular", "shape", "steady", "push"), "initial preparation")
    if case == "angular":
        initial = layer.design()[0]
    elif case in ("steady", "push"):
        initial = layer.initial("steady")
        if case == "push":
            initial = (Pair.initial(layer, "push")[0], *initial[1:])
    else:
        initial = layer.initial("neutral")
    d = np.zeros(4)
    if case == "shape":
        d = controls(layer)["best_displacement"]/waves.scale
    return initial, d, np.zeros(waves.n)


def history(layer, case="neutral", cycles=1, cells=192, tol=3.e-10, strains=True, eps=.25,
            *, free_launch=None, observe=None, resume=None, save=None, measure=None, record_state=None):
    """One history per incident branch, with no fresh illumination."""
    require(cycles >= 1 and cells >= 64 and 0 <= eps <= 1, "split and flight resolution")
    require(strains or case not in ("shape", "joint"), "deformation needs stress response")
    w, skin, m, r = Waves(layer), layer.skin, layer.loop, layer.r
    if strains:
        from .preparation_force import Stresses
        stress = Stresses(layer, subtract_reference=free_launch is None)
    if free_launch is None:
        (x0, left0, right0, v0), d0, wave0 = start(layer, case, w)
        reference, level, _ = layer.solve()
        target = reference[:r.size]
    else:
        require(case == "neutral", "free launch has no reference preparation")
        x0, left0, right0, v0 = free_launch
        d0, wave0 = np.zeros(4), np.zeros(w.n)
        level, target = 0., None
    n, field, modes, size = layer.n, w.n, len(v0), layer.size
    g, k, rot, q = m.bulk, m.k, m.rot, m.q
    gk, rk = g@k, rot@k
    grid = np.linspace(0., T, cells+1)
    # Charge, two sky moments and first memory, layer coordinates and momenta,
    # TT amplitudes and rates, TT sky moments and memory, then five work integrals.
    cuts = np.cumsum([0, size, n, n, n, modes, modes, 4, 4, field, field, 5])
    sections = [slice(i, j) for i, j in zip(cuts, cuts[1:])]

    def parts(z):
        return [z[s] for s in sections]

    sky0 = (left0@g@left0+right0@g@right0+wave0@w.bulk@wave0)/2
    state = np.concatenate((x0, g@left0, g@right0, np.zeros(n+modes), v0,
                            d0, np.zeros(4), w.bulk@wave0, np.zeros(field), [0., 0., sky0, 0., 0.]))
    previous = None
    offset = 0
    if resume is not None or save is not None:
        require(free_launch is not None, "continuation requires reference-free evolution")
        identity = dict(winding=r.a.n, radial_order=r.a.order, degree=len(m.a),
                        mass=layer.mass, scale=m.scale, mu=r.a.mu, cells=cells, eps=eps,
                        strains=strains, rigid_only=bool(q[1, 1] == 0))
        if resume is not None:
            require(identity == resume["model"], "incompatible return data")
            data, trace = np.asarray(resume["state"]), np.asarray(resume["trace"])
            require(data.shape == state.shape and trace.shape == (cells+1, n+field+len(m.a)+4)
                    and np.isfinite(data).all() and np.isfinite(trace).all(), "return array sizes")
            state = data.copy()
            previous = make_interp_spline(grid, trace, k=5)
            offset = resume["turns"]
    samples = []
    for turn in range(cycles):
        def contact(t, z):
            x, l, b, memory, pos, v, d, vel, moment, delay, work = parts(z)
            source = layer.sources(x)
            first, second = layer.shifted(source[2], l, b, v)
            if previous is None:
                incoming = m.rotation(-t)@left0-memory
                wave = w.rotation(-t)@wave0-delay if case == "joint" else -delay
                old = before = 0.
            else:
                lag = previous(t)
                incoming = lag[:n]-memory
                wave = lag[n:n+field]-delay
                old, before = lag[n+field:-4], lag[-4:]
            # The coordinate velocity includes the shift. The relative velocity is v.
            gap = incoming-skin.u@v
            shear = w.split*(wave+w.k@d)
            return source, first, second, incoming, wave, gap, shear, old, before

        def rhs(t, z):
            x, l, b, _, pos, v, d, vel, moment, delay, _ = parts(z)
            source, first, second, inc, wave, gap, shear, old, before = contact(t, z)
            shift = (first-second)/layer.unit
            dz = np.empty_like(z)
            dx, dl, db, df, dp, dv, dd, ds, dh, da, work = parts(dz)
            dx[:] = layer.rate(x, source, shift, level)
            stress_power = 0.
            if strains:
                load, flow = stress.evaluate(x, w.scale*d)
                dx += flow
                dd[:] = vel
                ds[:] = -w.freq2*d-w.scale*load-w.k.T@moment
                stress_power = w.scale*(vel@load)
            else:
                dd.fill(0.)
                ds.fill(0.)
            jump = (2*eps/T)*(q@gap)
            sjump = (2*eps/T)*(w.q@shear)
            dl[:] = -rot@(l+gk@first)-jump
            db[:] = -rot@(b+gk@second)
            df[:] = rk@(first-old)-rot@z[sections[3]]
            dp[:] = v+skin.c@first
            dv[:] = -skin.k2*pos+skin.u.T@jump/layer.mass
            dh[:] = -w.rot@(moment+w.gk@d)-sjump
            da[:] = w.rk@(d-before)-w.rot@delay
            work[0] = (1-eps)*(gap@jump)
            work[1] = (1-eps)*(shear@sjump)
            work[2] = -(l@rk@first+b@rk@second+moment@w.rk@d)
            work[2] -= (inc-eps*gap)@jump+(wave-eps*shear)@sjump
            work[3] = stress_power
            # Angular work on H0 + d.P. Use the full instantaneous flow in dJ/dt.
            re, im, p, _ = r.unpack(x)
            dre, dim, dvec, _ = r.unpack(dx)
            cross = np.einsum("j,jkl->kl", shift, layer.cross)
            op = (shift@layer.flat[layer.cols[1]:]+(cross@p)@layer.flat[:layer.cols[0]])
            op = op.reshape(r.base.shape)
            work[4] = -4*(dre@op@re+dim@op@im)-source[0]@cross@dvec
            return dz

        sol = solve_ivp(rhs, (0., T), state, method="DOP853", t_eval=grid,
                        rtol=tol, atol=tol*1.e-4)
        require(sol.success, "deformable surface return")
        trace = []
        for h, (t, z) in enumerate(zip(grid, sol.y.T)):
            x, l, b, _, pos, v, d, vel, moment, _, work = parts(z)
            source, first, second, inc, wave, gap, shear, _, _ = contact(t, z)
            trace.append(np.concatenate((inc-2*eps*gap, wave-2*eps*shear, first, d)))
            if turn and h == 0:
                continue
            re, im, _, _ = r.unpack(x)
            norm = re@re+im@im
            share = (re@target)**2+(im@target)**2 if target is not None else 0.
            contrast = norm-2*(re@r.mass@re+im@r.mass@im)
            material = layer.mass*(v@v+pos@(skin.k2*pos))/2
            angular = ((first**2+second**2)@(1/m.a))/2
            charge = layer.bare(x)
            if strains:
                charge += w.scale*d@stress.evaluate(x, w.scale*d)[0]
            elastic = (vel@vel+d@(w.freq2*d))/2+d@w.k.T@moment
            total = charge+elastic+angular+material+sum(work[:3])
            speed = v+skin.c@first
            if record_state is not None:
                record_state(z.copy())
            if observe is not None:
                observe(x, source, first, second, work, total, gap)
            if measure is not None:
                measure(x, source, first, second, w.scale*d, gap, shear)
            samples.append([offset+turn+h/cells, norm, l[0]+layer.mass*v[0], b[0], share, contrast,
                            m.read@(first+second)/m.scale, source[2][0], material, charge, total,
                            np.linalg.norm(d)*w.scale, np.linalg.norm(speed[1:])/m.scale,
                            2*eps*(1-eps)*skin.floor(inc)/T, *work])
        previous = make_interp_spline(grid, trace, k=5)
        state = sol.y[:, -1]
    if save is not None:
        save.update(model=identity, state=state.tolist(), trace=np.asarray(trace).tolist(),
                    turns=offset+cycles)
    keys = ("turns norm first second share contrast signal current material charged total "
            "strain flex floor cut shear sky pressure_work angular_work")
    result = dict(zip(keys.split(), np.array(samples).T))
    if target is None:
        del result["share"]
    return result


def errors(layer, data):
    charged = data["charged"]
    # A restored history carries the integrated work from earlier flights.
    angular = data["angular_work"]-data["angular_work"][0]
    pressure = data["pressure_work"]-data["pressure_work"][0]
    return dict(norm=max(abs(data["norm"]-1)),
                angular=layer.loop.scale*max(max(abs(data["first"]-layer.inventory)),
                                             max(abs(data["second"]+layer.inventory))),
                budget=max(abs(data["total"]-data["total"][0])),
                work=max(abs(charged-charged[0]-angular-pressure)))
