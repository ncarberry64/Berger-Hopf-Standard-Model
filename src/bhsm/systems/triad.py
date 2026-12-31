"""Same spatial harmonic, different temporal frequencies. Compute every quadratic beat."""
from copy import copy
from itertools import combinations_with_replacement
from types import SimpleNamespace as NS
import numpy as np
from scipy import linalg as la

from . import association_mode as mode, deformation_basis as db, deformation_fields as df
from . import deformation_gravity as gravity, deformation_maxwell as maxwell, deformation_spin as spin
from . import deformation_solve as solve, deformation_matter as dm, deformation_optical as optics
from . import deformation_momentum as momentum, deformation_return as ret
from . import timing_feedback, timing_kinetic as kin, timing_series, archive_frame
from .gap_metric import require

CENTERS = np.array([1, -3, -1])
LABELS = (1, 2, 3)
PAIRS = tuple(combinations_with_replacement(LABELS, 2))
BEATS = tuple((-i, j) for i,j in PAIRS)
TRIPLES = tuple((-k, i, j) for k in LABELS for i,j in PAIRS)


def reverse(key):
    return tuple(sorted(-i for i in key))


def frequency(zs, key):
    return sum(zs[i-1] if i > 0 else -zs[-1-i].conjugate() for i in key)


def start(raw, n, orders, *, archived_zs=None):
    if archived_zs is None:
        resp, v, z = mode.pole(raw, 1, n)
    else:
        with archive_frame.archive_frame(n):
            resp, v, z = mode.pole(raw, 1, n)
    d = resp.d
    prior = raw["reciprocal_flow"]["results"]["cases"]["saved"]["resolutions"]
    row = next(r for r in prior if r["orders"][0] == n)
    x = resp.initial(raw["evolving_flow"]["results"]["phase"]["refined"])
    ws, zs, fields = [], [], {}
    bg = df.background(resp)
    if archived_zs is not None:
        bg.archive_order = n
    check = 0.
    for i, label in enumerate((1, 2, 0), 1):
        r = row["modes"][label]
        initial = complex(r["frequency"], r["growth"])
        if label != 1:
            z, v = mode.rf.residue(d, initial, x)
        w = v/v[np.argmax(abs(v[:d.n]))]
        if archived_zs is not None:
            physical = archive_frame.frame(n)["columns"][i-1]
            w = archive_frame.restore(d, w, z, physical, archived_zs[i-1])
            z = archived_zs[i-1]
        check = max(check, abs(z-initial), max(abs(d.h@w-z*(d.g@w))),
                    max(abs(resp.constraints@w[:d.r])), abs(timing_feedback.dipole(resp,w,z)))
        template = df.fundamental(bg, resp, z)
        pair = df.first_fields(bg, resp, template, w)
        dm.start(bg, resp, pair, w)
        fields[i], fields[-i] = pair[df.A], pair[df.neg(df.A)]
        ws.append(w)
        zs.append(z)
    require(check < 1.e-8, "three modes of the same response")
    grid = kin.Orbits(resp, *orders[2:])
    return NS(response=resp, bg=bg, fields=fields, first=template, grid=grid, ws=ws,
              zs=np.array(zs), orders=orders, check=check, n=n)


def kernel(grid, basis, sources):
    """Real direct Hessian, complex load and half-period vertex samples."""
    ns, nb, nt = basis.count, len(basis.omega), len(basis.kappa)
    dim = ns+nb+nt
    load = np.zeros((dim,len(sources)), complex)
    direct = np.zeros((dim, dim))
    steps = grid.steps//2
    wt = grid.weights.ravel()/grid.steps
    wf = wt*grid.i0.ravel()
    samples = np.empty((steps, len(wt), dim), complex)
    q = slice(ns+nb, dim)
    # Reflection conjugates vertices up to the spatial parity of the mode.
    mirror_sign = (-1.)**sum(basis.key)
    # The uncontracted tensor also reverses sign on each mixed radial component.
    parity = np.array([1, 1, 1, -1, -1, 1])
    for i, tau in enumerate(grid.times[:steps]):
        fields, tv, tensor = optics._columns(grid, basis, tau)
        samples[i] = fields
        for j, tests, tt in ((i, fields.conj(), tensor.conj()), (-1-i, mirror_sign*fields, mirror_sign*parity*tensor)):
            e = np.column_stack([s[0][j].ravel() for s in sources])
            p = np.column_stack([s[1][j].ravel() for s in sources])
            strain = np.stack([s[2][j].reshape(-1,6) for s in sources], axis=-1)
            load[:ns] += tests[:,:ns].T@(wt[:,None]*e)
            load[ns:ns+nb] += tests[:,ns:ns+nb].T@(wt[:,None]*p)
            load[q] += np.einsum("nki,nim,n->km", tt, strain, wt, optimize=True)
        signed = (2*wf[:, None]*fields[:, q]).conj().T
        direct[q, :ns] += (signed@fields[:, :ns]).real
        direct[q, q] -= (signed@fields[:, q]).real
        for component in np.moveaxis(tv, -1, 0):
            direct[q, q] += (component.conj().T@(wf[:, None]*component)).real
    direct[:ns, q] = direct[q, :ns].T
    m, n = basis.key
    half, npoints, dimension = samples.shape
    limit = abs(m)+abs(n)+2*(basis.count-1)
    require(limit < grid.steps, "resolve the largest optical vertex frequency")
    k = np.arange(-limit, limit+1, 2)
    angle = k[:, None]*grid.times[None, :half]
    flat = samples.reshape(half, -1)
    modes = (np.cos(angle)@flat.real+np.sin(angle)@flat.imag)/half
    slopes = (m*grid.dx+n*grid.dy).ravel()
    common = (4*grid.i0+grid.x*grid.dx+grid.y*grid.dy).ravel()
    ret = []
    for j, v in zip(k, modes.reshape(-1, npoints, dimension), strict=True):
        weight = grid.weights.ravel()*(j*common-slopes)
        ret.append(v.T@((weight[:, None])*v))
    return load.T, direct, np.asarray(ret), k


def matrix(tests, bg):
    """Field operators are polynomials of degree at most two in frequency."""
    def at(z):
        t = copy(tests)
        t.z = z
        return solve.field_matrix(bg,t)
    static, plus, minus = [at(z) for z in (0., 1., -1.)]
    one, two = (plus-minus)/2, (plus+minus)/2-static
    return lambda z: static+z*(one+z*two)


def motions(grid, cases):
    """All induced metric fields of one spatial type in one basis pass."""
    first = cases[0]
    ix = first.test.ix
    waves = np.column_stack([s.wave for s in cases])
    h, q, shift = [], [], []
    for t in grid.times:
        z,w,v = grid.orbit(t)
        phase = ((z/abs(z))**first.key[0]*(w/abs(w))**first.key[1]).ravel()[:,None]
        f,b,tensor = first.basis.evaluate((abs(z)**2).ravel())
        h.append(phase*(f@waves[ix.h]))
        shift.append(phase*(np.einsum("nki,ni->nk",b,v.reshape(-1,3))@waves[ix.b]))
        q.append(phase[:,None,None,:]*np.einsum("nkij,km->nijm",tensor,waves[ix.q],optimize=True))
    shape = (grid.steps,*grid.x.shape)
    for i,case in enumerate(cases):
        case.motion = tuple(np.stack([a[...,i] for a in values]).reshape(*shape,*tail)
                            for values,tail in ((h,()),(q,(3,3)),(shift,())))


def longitudinal(run, case, waves, direct):
    grid, bg = run.grid, run.bg
    h,q,b = case.motion
    v = np.stack([grid.orbit(t)[2] for t in grid.times])
    g = grid.jet(h-.5*kin.dot(v,kin.mv(q,v))-b, case.key)
    case.induced = grid.invert(grid.direct(g,case.key),case.key,case.z)
    fixture = NS(grid=grid, cache={"second":{case.key:direct}})
    tests = momentum.longitudinal(bg,case,4)
    adjoint = df.select(tests,slice(None),reverse=True,test=True)
    load = gravity.residual(bg,[case.field],tests)+maxwell.residual(bg,[case.field],tests)
    load += dm.integrate(bg,spin.op(bg,[adjoint,case.field]),spin.stationary(bg))
    load += dm.vertex(bg,tests,case.trans).conj().T@case.matter
    load += gravity.residual(bg,waves,tests)+maxwell.residual(bg,waves,tests)
    load += dm.source(bg,waves,tests,case.trans)[0]
    a,b = momentum.optical(fixture,case,4)
    return max(abs(load+a+b))


def driven(run, pair, basis, tests, op, motion, load, trace):
    bg, key = run.bg, basis.key
    ix = tests.ix
    z = frequency(run.zs, pair)
    tests = copy(tests)
    tests.z = z
    trans = dm.transitions(bg,key,z,run.orders[1])
    c = dm.vertex(bg,tests,trans)
    sky = slice(ix.h.start,ix.m)
    op[sky,sky] += motion
    checks = dict(trace=trace)
    loads, charge = solve.sources(bg,tests,trans,[[run.fields[i] for i in pair]])
    rhs = loads.sum(axis=0)
    rhs[sky] += load
    use = tests.keep
    # A complex symmetric frequency problem. The vertex is independent of frequency.
    reduced = op-c.conj().T@(c/trans.diag[:, None])
    source = rhs-c.conj().T@(charge/trans.diag)
    wave = np.zeros(ix.size, complex)
    matrix = reduced[np.ix_(use, use)]
    scale = np.maximum(np.max(abs(matrix), axis=1), 1.)**-.5
    wave[use] = scale*la.solve(matrix*np.outer(scale, scale), -scale*source[use])
    matter = -(c@wave+charge)/trans.diag
    residual = op@wave+c.conj().T@matter+rhs
    field = df.synthesize(tests, wave)
    dm.attach(field, trans, matter)
    if reverse(pair) == pair:
        mirror = field
    else:
        mirror = df.select(field, None, reverse=True)
        mirror.ket, mirror.bra = field.bra, field.ket
    checks.update(retained=max(abs(residual[use])), charge=max(abs(trans.diag*matter+c@wave+charge)),
                  symmetry=np.max(abs(reduced-reduced.T)), vertex=np.max(abs(c.imag)))
    return NS(key=key, z=z, basis=basis, test=tests, trans=trans, wave=wave, matter=matter,
              field=field, mirror=mirror, checks=checks, omitted=residual[~use], residual=residual,
              loads=loads, optical=load, charge=charge, source=source)


def second(run, flow):
    sol, audit = {}, []
    for key, pairs in ((df.O, BEATS), ((2,0), PAIRS)):
        basis = db.basis(key,run.orders[0])
        tests = df.even_fields(run.bg,basis,0.)
        fields = matrix(tests,run.bg)
        src = [flow.second(pair) for pair in pairs]
        loads, direct, blocks, k = kernel(run.grid,basis,src)
        for pair, load, source in zip(pairs,loads,src):
            z = frequency(run.zs,pair)
            op = direct+np.einsum("k,kij->ij",1/(z-k),blocks)
            sol[pair] = driven(run,pair,basis,tests,fields(z),(op+op.T)/2,load,source[3])
        motions(run.grid,[sol[p] for p in pairs])
        for p, source in zip(pairs,src):
            s = sol[p]
            waves = [run.fields[i] for i in p]
            defects = dict(**s.checks, omitted=np.max(abs(s.omitted), initial=0.),
                           longitudinal=longitudinal(run,s,waves,source[1]))
            if p != reverse(p):
                sol[reverse(p)] = NS(field=s.mirror, z=-s.z.conjugate(), key=df.neg(key),
                                     motion=tuple(np.conj(x) for x in s.motion))
            if key == df.O:
                def mass(x,y,j):
                    return run.bg.w@np.sum(x.bra[j].rows.conj()*y.ket[j].rows,axis=(1,2))
                defects["norms"] = max(abs(mass(run.bg,s.field,j)+mass(s.field,run.bg,j)
                                          +mass(*waves,j)+mass(*waves[::-1],j)) for j in range(2))
                g = run.grid
                m1, m2 = (flow.first[i].b for i in p)
                defects["inventory"] = abs(g.average(.75*(s.induced+source[1])*g.i0**(-.25)
                                                        -3/16*m1*m2*g.i0**(-1.25)))
            audit.append(dict(pair=p, frequency=timing_series.pair(s.z), checks=defects,
                              field_size=la.norm(s.wave), spin_size=la.norm(s.matter)))
        print("Quadratic",key,"longitudinal",max(x["checks"]["longitudinal"] for x in audit[-6:]),flush=True)
    return sol, audit


def cubic(run, flow, sol):
    """Every third-order product returning to the first spatial harmonic."""
    d, bg, t = run.response.d, run.bg, run.first
    mat = matrix(t,bg)
    w = np.column_stack(run.ws)
    norm = np.diag(w.T@d.g@w)
    dual = (w/norm).T
    spin_left = la.pinv(w[:d.n])
    shear_left = la.pinv(d.scale[d.q,None]*w[d.q])
    records = []
    for start_at in range(0,len(TRIPLES),3):
        keys = TRIPLES[start_at:start_at+3]
        waves = [flow.cubic(p,sol) for p in keys]
        for p,v in zip(keys,waves):
            freq = frequency(run.zs,p)
            # Column 0 and term columns project the correction at the receiving pole.
            v.first = (freq-run.zs[0])*run.grid.invert(v.brightness, df.A, run.zs[0])
            v.terms = {k:(freq-z)*run.grid.invert(v.brightness, df.A, z)
                       for k,z in enumerate(run.zs[1:])}
        loads = kin.project(run.grid,waves)
        for p, sky in zip(keys,loads):
            z = frequency(run.zs,p)
            ts = copy(t)
            ts.z = z
            tr = dm.transitions(bg,df.A,z,0,run.response.p.mode)
            c = dm.vertex(bg,ts,tr)
            op = mat(z)
            blocks = [[run.fields[i] for i in p]]
            for i in sorted(set(p)):
                remaining = list(p)
                remaining.remove(i)
                blocks.append([run.fields[i],sol[tuple(remaining)].field])
            h, charge = solve.sources(bg,ts,tr,blocks)
            field = h.sum(axis=0)
            base = NS(tests=ts,trans=tr,matrix=op,interaction=c)
            f, dip = ret.condense(run,base,field,charge)
            force = f+sky[:,1]
            x = timing_series.forced(d,z,force[:,None])[:,0]
            defect = abs(timing_feedback.dipole(run.response,x,z)+dip)
            _, coeff = ret.recover(run,base,x,field)
            equation = op@coeff+c.conj().T@x[:d.n]+field
            checks = dict(dipole=defect, retained=max(abs(z*(d.g@x)-d.h@x-force)),
                          maxwell=max(abs(equation[t.ix.m:])),
                          spin=max(abs(tr.diag*x[:d.n]+c@coeff+charge)),
                          scale=max(abs(bg.gamma*equation[1:t.ix.u.stop])))
            delta = z-run.zs
            projected = dual@force+np.einsum("ij,ji->i",dual,sky[:,[0,2,3]])
            raw = spin_left@x[:d.n]
            strain = shear_left@(d.scale[d.q]*x[d.q])
            rates = dict(pole=-1j*projected, charged=-1j*delta*raw, shear=-1j*delta*strain)
            pure = len(set(map(abs,p))) == 1
            legacy = None
            if pure:
                j = p[1]-1
                idx = np.argmax(abs(w[:d.n,j]))
                legacy = timing_series.pair(-1j*delta[j]*x[idx])
            records.append(dict(triple=p, frequency=timing_series.pair(z), checks=checks,
                                force_norm=la.norm(force), response_norm=la.norm(x),
                                charged_size=la.norm(x[:d.n]), shear_size=la.norm(coeff[t.ix.q]),
                                legacy_charged=legacy, rates={k:timing_series.pair(v) for k,v in rates.items()},
                                charged_projection=timing_series.pair(raw), shear_projection=timing_series.pair(strain)))
        print("Cubic",keys[-1],"dipole",max(r["checks"]["dipole"] for r in records[-3:]),flush=True)
    return records


def extract(records, name):
    """Terms stationary in the three integer carrier frames, including phase dependence."""
    c = np.zeros((3,3),complex)
    r = np.zeros(3,complex)
    for row in records:
        key = row["triple"]
        k = -key[0]-1
        i, j = key[1]-1, key[2]-1
        targets = np.flatnonzero(CENTERS == CENTERS[i]+CENTERS[j]-CENTERS[k])
        if not len(targets):
            continue
        target = targets[0]
        value = complex(*row["rates"][name][target])
        if k in (i,j):
            c[target,k] = value
        else:
            r[target] = value
    require(np.all(c!=0) and np.all(r!=0), "all twelve slow coefficients")
    return c,r


def compute(raw,n,orders):
    from .triad_optical import Flow
    run = start(raw,n,orders)
    flow = Flow(run.grid,run.ws,run.zs)
    sol, audit = second(run,flow)
    third = cubic(run,flow,sol)
    return dict(n=n,orders=orders,z=timing_series.pair(run.zs),linear=run.check,
                quadratic=audit,cubic=third)
