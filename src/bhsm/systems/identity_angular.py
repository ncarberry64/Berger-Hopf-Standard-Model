"""Retarded angular contact and its local charge-current readout. Saved cuts only."""
import numpy as np

from .circulation_moving import basis
from .equilibrium_memory import parts
from .gap_metric import require
from .organize_flow import number
from .parent_stationary_energy import model
from .recirc_loop import T


def kernels(layer):
    """Lag derivatives at zero, before multiplying the mismatch by 2 eps/T."""
    m, s = layer.loop, layer.skin
    k, r, u, c, q = m.k, m.rot, s.u, s.c, m.q
    scale = m.a[:, None]/layer.unit
    load = u.T@q
    zero = scale*(c.T@load-k.T@q)
    first = scale*(k.T@r@q)
    second = -scale*(k.T@r@r@q+c.T@(s.k2[:, None]*load))
    # The ray sine columns are odd under radial reversal. This is not sky azimuth.
    odd = r.sum(axis=0) < 0
    require(not s.has_flux and np.max(abs(u@c-k)) < 1.e-12
            and np.max(abs(zero)) < 1.e-13
            and np.max(abs(load@u-np.eye(len(c))/6)) < 1.e-12,
            "contact recoil and conditional projection")
    require(max(np.max(abs(w)) for w in (load[:, odd], first[:, ~odd],
                                         second[:, odd], q[odd][:, ~odd])) < 1.e-12,
            "reflection selection")
    return load, first, second, odd


def mid(a, c):
    """The two mass columns of the upper and lower amplitudes at y = 1/2."""
    y = np.array([.5])
    up, down = a.spin(c)
    u = .5**(a.n/2)*basis(y, a.n, 0, a.order+1)[0][0]
    d = .5**((a.n+2)/2)*basis(y, a.n+1, 1, a.order)[0][0]
    return u@up, d@down


def readout(layer, state, shift):
    """Response of the reference crossing to one contact kernel derivative."""
    r = layer.r
    a = r.a
    x, y, p, _ = r.unpack(state)
    c = x+1j*y
    u, d = mid(a, c)
    z = np.array([1., -1.])
    fp = basis(np.array([.5]), 1, 0, len(shift)+1)[1][0, 1:]@shift/np.sqrt(2)
    local = -fp*(np.vdot(u, z*u)-np.vdot(d, z*d)).real
    # Same shift in the stored finite Hamiltonian including the Gauss improvement.
    rho, j, _ = layer.sources(state)
    h, drive = layer.operators(p, rho, j, shift)
    h0, drive0 = layer.operators(p, rho, j, 0*shift)
    tangent = -1j*((h-h0)@c)
    du, dd = mid(a, tangent)
    projected = 4*(np.vdot(du, z*d)+np.vdot(u, z*dd)).imag
    leak = 2*np.vdot(tangent, c-2*r.mass@c).real
    require(abs(np.vdot(tangent, c).real) < 1.e-12, "conserved occupation")
    return dict(shift_norm=number(np.linalg.norm(shift)), local_crossing=number(local),
                projected_crossing=number(projected), projected_torus_leak=number(leak),
                maxwell_drive_norm=number(np.linalg.norm(drive-drive0)))


def record(layer, cut, maps):
    load, first, second, odd = maps
    m, s = layer.loop, layer.skin
    state = np.asarray(cut["state"])
    _, _, memory, _, v, *_ = parts(layer, state)
    gap = np.asarray(cut["trace"][0][:layer.n])-memory-s.u@v
    require(gap[1] == 0., "no inherited sky polynomial")
    g = (2*cut["model"]["eps"]/T)*gap
    visible = 6*s.u@(load@g)
    reflected = np.where(odd, -g, g)
    error = max(np.linalg.norm(load@(g-reflected)), np.linalg.norm(first@(g+reflected)),
                np.linalg.norm(second@(g-reflected)), abs((g-reflected)@m.q@(g+reflected)),
                np.linalg.norm(first@visible), np.linalg.norm(load@(g-visible)))
    require(error < 1.e-12, "same contact and loss, reversed leading shift")
    def response(shift):
        return readout(layer, state[:layer.size], shift)
    return dict(reflection_error=number(error), load_norm=number(np.linalg.norm(load@g)),
                first=response(first@g), second=response(second@g),
                second_visible=response(second@visible))


def audit(electron, archives):
    """Trace the actual contact term through constrained shift and charged vertex."""
    spec = archives[1174]["trials"]["e"]["model"]
    layer = model(electron, spec["mu"]).layer
    require((spec["winding"], spec["radial_order"], spec["degree"], spec["rigid_only"],
             spec["mass"], spec["scale"]) == (5, 10, 7, True, layer.mass, layer.loop.scale),
            "same optical model")
    maps = kernels(layer)
    load, first, second, _ = maps
    ranks = dict(load=int(np.linalg.matrix_rank(load)),
                 load_and_first=int(np.linalg.matrix_rank(np.vstack((load, first)))),
                 visible_second=int(np.linalg.matrix_rank(second@layer.skin.u)))
    require(ranks == dict(load=8, load_and_first=15, visible_second=7), "angular ranks")
    cases = {}
    for turn in (1174, 1430):
        saved = archives[turn]
        rows = {"e": saved["trials"]["e"], **saved["comparisons"]}
        require(set(rows) == {"e", "ray_minus", "ray_plus", "total_minus", "total_plus"},
                "five occupied histories")
        cases[str(turn)] = {}
        for name, cut in rows.items():
            require(cut["model"] == spec and cut["turns"] == turn, "compatible cuts")
            cases[str(turn)][name] = record(layer, cut, maps)
    return dict(status="local derivatives of the contact contribution in the saved equations",
                assumptions=["rigid preparation with deformable material",
                             "reference radial crossing at y=1/2 with the reflected pair",
                             "kernel derivatives at zero lag, other drives accounted separately"],
                ranks=ranks, cases=cases, immediate_shift=0, local_density_tangent=0,
                angular_charge_mode=0, physical_prediction=False, encapsulation_proved=False,
                empirical_reference=None, relative_error=None)
