"""Recovery relative to the moving constrained response of a finite parent."""
import numpy as np
from scipy.interpolate import make_interp_spline

from .equilibrium_memory import History, parts
from .gap_metric import require
from .parent_stationary_energy import model
from .recirc_loop import T
from .sustain_history import ARMS


HISTORIES = {1174: "parent_patterns_history", 1430: "sustained_motion_history",
             1431: "particle_identity_history", 1432: "grounding_history"}
SECTORS = ("touching", "transparent", "diagonal", "shear")


def drivers(response, state):
    """Form the nonlinear source before any subtraction of the two preparations."""
    l = response.layer
    x = state[:l.size]
    b = l.sources(x)[2]/l.unit
    pressure = response.stress.evaluate(x, np.zeros(4))[0]
    return b, pressure


def distance(history, response, state, trace, b, p, *, inventory=0.):
    """Four nonnegative energies about the constrained minimum at the given loads."""
    l, m, w = history.layer, history.m, history.w
    left, right, memory, pos, vel, q, speed, moment, delay, _ = parts(l, state)
    require(abs(left[0]+l.mass*vel[0]-inventory)+abs(right[0]+inventory) < 1.e-10,
            "fixed angular inventories")
    require(np.max(abs(right[l.mean][1:])) < 1.e-10, "rigid transparent orbit means")
    first, second = l.shifted(l.unit*b, left, right, vel)
    contact, velocity, rigid = l.skin.steady(b, l.mass, inventory)
    free = -l.susceptibility@b
    # Actual bulk rays at the cut, including the reflected components not fixed by moments.
    n = l.n
    view = history.read({"trace": trace})
    measured, am, cost1 = history.plane(m, view[:, :n], view[:, n+w.n:-4])
    err = max(np.max(abs(measured-left)), np.max(abs(am-memory)))

    def shift_cost(z):
        return .5*(z/m.a)@z

    kinetic = .5*l.mass*(vel@vel+pos@(l.skin.k2*pos))
    raw1 = cost1+kinetic+shift_cost(first)
    ref1 = .5*(inventory**2/(l.mass+1/6) +
               (b+l.mass*l.skin.c[0]*inventory/(l.mass+1/6))@contact)
    # The equivalent square uses the reconstructed moments in the sky cross term.
    h_star = l.u*rigid-m.k@contact
    angular1 = (cost1-h_star@measured+.5*h_star@m.bulk@h_star +
                .5*l.mass*((vel-velocity)@(vel-velocity)+pos@(l.skin.k2*pos)) +
                shift_cost(first-contact))
    excess = [angular1]
    check = [raw1-ref1]
    delta = left-measured
    projected = [raw1-ref1+.5*(left+measured)@history.angular@delta]
    cost2 = .5*right@history.angular@right
    ray_star = -6*inventory*l.u-(~l.mean)*(m.k@free)
    diff = right-m.bulk@ray_star
    excess.append(.5*diff@history.angular@diff+shift_cost(second-free))
    check.append(cost2+shift_cost(second)-3*inventory**2+.5*b@free)
    projected.append(excess[1])
    sky = cost1+cost2
    # A common pressure minimum for each parity including the rays it induces.
    q_star = -response.shape@p/w.scale
    mobile = (abs(w.rot).sum(axis=0) > 0) | (w.split > 0)
    coupling = w.k*mobile[:, None]
    hess = np.diag(w.freq2)-coupling.T@w.bulk@coupling
    for parity in (0, 1):
        mask = w.split == parity
        d = (np.arange(4) % 2 == parity)
        ray, sm, cost = history.plane(w, view[:, n:n+w.n]*mask, view[:, -4:]*d)
        err = max(err, np.max(abs(ray-moment*mask)), np.max(abs(sm-delay*mask)))
        sky += cost
        variation = (q-q_star)*d
        amp = coupling@(q*d)
        kinetic = .5*(speed*d)@speed
        excess.append(kinetic+.5*variation@hess@variation+cost+amp@ray+.5*amp@w.bulk@amp)
        check.append(kinetic+cost+.5*(q*d)@(w.freq2*q)+(q*d)@(w.k.T@moment+w.scale*p)
                     -.5*w.scale*(q_star*d)@p)
        projected.append(check[-1]+.5*(moment*mask+ray)@history.tensor@(moment*mask-ray))
    # Sharp minimum angular cost of moving the geometric sum to zero at this load.
    target = (l.l1-l.susceptibility)@b
    erase = .5*target@np.linalg.solve(l.cov, target)
    return dict(projected=np.array(projected), excess=np.array(excess), via_minimum=np.array(check), sky=sky,
                mismatch=err, cancel_cost=erase, target_norm=np.linalg.norm(target)/m.scale)


def rotate(p, a, vectors):
    f = abs(p.rot).sum(axis=0)
    return np.cos(a*f)*vectors+(a*np.sinc(a*f/np.pi))*(vectors@p.rot.T)


def integrate_rotating(plane, history, start, forcing):
    """Convolution y' = -rot y + forcing at the history's Gauss nodes."""
    a = history.age[:, None]
    return rotate(plane, -a, start+history.primitive(rotate(plane, a, forcing)))


def angular_work(history, state, inventory, old_state_source, new_state_source, first, rate, jump):
    """Invert the recorded spin shift and angular departures to recover the applied source."""
    l, m = history.layer, history.m
    left, _, _, pos, vel = parts(l, state)[:5]
    flight = -first@(m.rot@m.bulk@m.k).T-jump
    sky = integrate_rotating(m, history, left, flight)
    # Duhamel formula for the velocity of the reacting layer, including the rigid mode.
    freq = np.sqrt(l.skin.k2)
    phase = np.exp(1j*history.age[:, None]*freq)
    z = vel+1j*freq*pos
    drive = jump@l.skin.u/l.mass+1j*freq*(first@l.skin.c.T)
    velocity = (phase*(z+history.primitive(phase.conj()*drive))).real
    b = first/m.a-sky@m.k-l.mass*(velocity@l.skin.c)

    def endpoint(data):
        w, load = data
        offset = l.l1@(l.mass*l.skin.c[0]*inventory/(l.mass+1/6))
        return load@(w-.5*l.l1@load-offset)

    value = endpoint(new_state_source)-endpoint(old_state_source)
    value -= T*history.weights@np.sum(rate*b, axis=1)
    return value


def contact(history, state, previous, current, eps, a, b, inventory=0.):
    """Recover contact losses and angular work from two consecutive departure records."""
    l, m, w = history.layer, history.m, history.w
    fields = parts(l, state)
    memory, delay = fields[2], fields[8]
    samples = make_interp_spline(history.grid, np.column_stack((previous, current)), k=5)
    old, new = np.hsplit(samples(history.age), 2)
    n = l.n
    change = new-old
    out = []
    for plane, start, drive, indices in (
        (m, memory, change[:, n+w.n:-4], slice(0, n)),
        (w, delay, change[:, -4:], slice(n, n+w.n)),
    ):
        lag = integrate_rotating(plane, history, start, drive@(plane.rot@plane.k).T)
        lost = -(change[:, indices]+lag)
        if plane is w:
            lost *= w.split
        else:
            jump = lost@m.q/T
        out.append((1-eps)/(2*eps)*history.weights@np.sum((lost@plane.q)*lost, axis=1))
    cost = np.array([out[0], 0., 0., out[1]])
    first = new[:, n+w.n:-4]
    rate = samples(history.age, 1)[:, -(4+l.degree):-4]
    work = angular_work(history, state, inventory, (current[0, -(4+l.degree):-4], a),
                        (current[-1, -(4+l.degree):-4], b), first, rate, jump)
    return cost, work


def read(response, row, spec, turn):
    l = response.layer
    require(row["model"] == spec and row["turns"] == turn, "same clock and returning population")
    z, trace = np.asarray(row["state"]), np.asarray(row["trace"])
    b, p = drivers(response, z)
    left, right, _, _, v, q = parts(l, z)[:6]
    shift = l.shifted(b*l.unit, left, right, v)[0]
    require(trace.shape == (spec["cells"]+1, l.n+12+l.degree+4)
            and np.max(abs(trace[-1, -(4+l.degree):]-np.r_[shift, q])) < 1.e-12,
            "same angular and strain endpoint")
    return z, trace, b, p


def pair(response, raw, spec, key):
    cuts = {}
    for turn, name in HISTORIES.items():
        data = raw[name]
        require(data["turns"] == turn and data["original_case"] == "e"
                and set(data["comparisons"]) == set(ARMS), "saved electron family")
        ref = read(response, data["trials"]["e"], spec, turn)
        if key == "e":
            cuts[turn] = ref
        else:
            trial = read(response, data["comparisons"][key], spec, turn)
            cuts[turn] = tuple(a-b for a, b in zip(trial, ref, strict=True))
    return cuts


def record(h, response, cuts, eps, inventory):
    points = {t: distance(h, response, *row, inventory=inventory) for t, row in cuts.items()}
    energies = np.stack([x["excess"] for x in points.values()])
    require(np.min(energies) > 0, "four positive stored costs")
    flights = []
    for start in (1430, 1431):
        x, trace, b, _ = cuts[start]
        y, new, b2, _ = cuts[start+1]
        loss, work = contact(h, x, trace, new, eps, b, b2, inventory)
        require(loss[0] > 0 and loss[3] > 0, "nonzero angular and shear losses")
        change = points[start+1]["excess"]-points[start]["excess"]
        inferred = change+loss
        projected = points[start+1]["projected"]-points[start]["projected"]+loss
        row = dict(start=start, change=change.tolist(), loss=loss.tolist(),
                   work_from_balance=inferred.tolist(), touching_work=work,
                   touching_fraction=work/loss[0], touching_balance_fraction=inferred[0]/loss[0],
                   touching_projected_fraction=projected[0]/loss[0],
                   change_fraction=change.sum()/points[start]["excess"].sum(),
                   net_source_per_loss=inferred.sum()/loss.sum())
        if inventory:
            # Stored losses are available for individual trajectories only.
            # Their subtraction would miss the paired cross term.
            row["stored_loss_error"] = np.max(abs(loss[[0, 3]]-(y[-5:-3]-x[-5:-3])))
        flights.append(row)

    def error(k):
        return max(np.max(abs((v[k]-v["excess"])/v["excess"])) for v in points.values())

    result = dict(energy=energies.tolist(), flights=flights,
                  last_to_first=(energies[-1]/energies[0]).tolist(),
                  last_two_change=energies[-1].sum()/energies[1].sum()-1,
                  max_moment_or_delay_error=max(v["mismatch"] for v in points.values()),
                  max_relative_square_error=error("via_minimum"),
                  max_relative_projected_change=error("projected"))
    if inventory:
        result.update(
            angular_cancellation_cost=[v["cancel_cost"] for v in points.values()],
            supported_norm=[v["target_norm"] for v in points.values()],
            ray_cost_difference=[v["sky"]-cuts[t][0][-3] for t, v in points.items()])
    return result


def audit(raw):
    """All five preparations at each of four saved cuts, no new forward steps."""
    spec = raw[HISTORIES[1432]]["trials"]["e"]["model"]
    response = model(raw["electron"], spec["mu"])
    l = response.layer
    cells, eps = spec["cells"], spec["eps"]
    require(cells == 384 and eps == .25 and spec["strains"] and spec["rigid_only"]
            and spec["winding"] == 5 and spec["degree"] == 7 and spec["radial_order"] == 10
            and spec["mass"] == l.mass and spec["scale"] == l.loop.scale, "optical branch")
    histories = [History(l, cells, order) for order in (6, 8)]
    cases = {}
    for key in ("e", *ARMS):
        cuts = pair(response, raw, spec, key)
        inventory = l.inventory if key == "e" else 0.
        coarse, out = (record(h, response, cuts, eps, inventory) for h in histories)
        out["quadrature_change"] = max(
            np.max(abs(np.asarray(coarse["energy"])/out["energy"]-1)),
            max(abs(f["touching_fraction"]-g["touching_fraction"])
                for f, g in zip(coarse["flights"], out["flights"], strict=True)))
        cases[key] = out
    return dict(status="conditional finite optical history comparison",
                assumptions=["fixed angular inventories and transmitting orbit means",
                             "saved finite trace and single reflected mode pair",
                             "only angular motion and pressure responses retained in this history"],
                sectors=list(SECTORS), turns=list(HISTORIES), cases=cases,
                physical_prediction=False, stability_proved=False, empirical_reference=None,
                relative_error=None)
