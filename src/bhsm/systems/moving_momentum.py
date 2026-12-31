"""Canonical ray support of the two-axis smooth growing solution through second order."""
import numpy as np

from . import deformation, deformation_basis as db, deformation_fields as df
from . import deformation_gravity as gravity, deformation_maxwell as maxwell
from . import deformation_matter as matter, deformation_optical as optical
from . import deformation_spin as spin, formation_inventory, timing_feedback, timing_kinetic as kin
from .gap_metric import require

# Mean transverse shifts. The Hamiltonian variation has sign -B dot v.
# Projecting with these three rows gives X, Y and [(1-y)Y - yX]/2.
PROBES = np.array([[-.5, -.5, 0., 0.], [-.5, .5, 0., 0.],
                   [0., 1/3, np.sqrt(2)/12, 0.]])


def constraint(response, w, z, sector):
    """Contributions from the restored metric, Maxwell field and both signed columns."""
    bg = df.background(response)
    fields = df.first_fields(bg, response, df.fundamental(bg, response, z), w)
    matter.start(bg, response, fields, w)
    packet = sector["solution"]
    basis = db.basis(kin.O, len(packet["wave"]["h"]))
    tests = df.even_fields(bg, basis, complex(*packet["frequency"]))
    mean = deformation.unpack(tests, packet, bg)
    shifts = df.select(tests, slice(tests.ix.b.start, tests.ix.b.start+4))
    adj = df.select(shifts, slice(None), reverse=True, test=True)

    def signed(op, left, right):
        return sum((-1)**j*matter.integrate(bg, op, spin.bilinear(left.bra[j], right.ket[j]))
                   for j in range(2))

    operator = spin.op(bg, [adj])
    m = signed(spin.op(bg, [adj, mean]), bg, bg)
    m += signed(operator, mean, bg)+signed(operator, bg, mean)
    result = [[gravity.residual(bg, [mean], shifts), maxwell.residual(bg, [mean], shifts), m]]
    # Mixed terms include both ways of differentiating a bra and ket.
    for key in (kin.A, kin.B):
        f, u = fields[key], fields[kin.neg(key)]
        m = signed(spin.op(bg, [adj, f, u]), bg, bg)
        for p, q in ((f, u), (u, f)):
            v = spin.op(bg, [adj, p])
            m += signed(v, bg, q)+signed(v, q, bg)+signed(operator, p, q)
        result.append([gravity.residual(bg, [f, u], shifts), maxwell.residual(bg, [f, u], shifts), m])
    return np.asarray(result)@PROBES.T


def rays(response, w, z, sector, orders):
    """Hold the optical covector fixed when reading momentum and the transport inventory."""
    grid = kin.Orbits(response, *orders)
    fields = kin.first_order(grid, w)
    cache = {}
    # Use the canonical brightness, not the metric-dependent lapse row.
    source = optical._sources(grid, fields, cache, kin.O, z)[1]
    square = sum(abs(b)**2 for b in cache["first"].values())
    packet = sector["solution"]["wave"]
    basis = db.basis(kin.O, len(packet["h"]))
    coeffs = np.vstack([packet[k] for k in ("h", "b", "q")])@[1., 1j]
    h, g = [], []
    for time in grid.times:
        y = abs(grid.orbit(time)[0])**2
        g.append(((1-y)*grid.y-y*grid.x)/2)
        h.append((optical._columns(grid, basis, time)[0]@coeffs).reshape(y.shape))
    induced = grid.invert(grid.direct(grid.jet(np.stack(h), kin.O), kin.O), kin.O, 2j*z.imag)
    g = np.stack(g)
    base = np.broadcast_to(grid.i0, g.shape)

    def project(I):
        return np.array([grid.average(I*p) for p in (1., grid.x, grid.y, g)])

    # The first-order mean vanishes. The quadratic mean of I^(3/4)
    # also contains the square of the first-order brightness.
    moments = np.stack([project(base), project(source), project(induced)])
    inventory = np.array([grid.average(base**.75), .75*grid.average((source+induced)*base**(-.25)),
                          -3/32*grid.average(square*base**(-1.25))])
    require(max(np.max(abs(moments.imag)), np.max(abs(inventory.imag))) < 1.e-8, "real means")
    return dict(orders=orders, base=moments[0].real, driven=moments[1].real, induced=moments[2].real,
                total=moments[1:].sum(axis=0).real, inventory=inventory.real,
                inventory_change=inventory[1:].sum().real)


def budgets(e0, m0, e2, m2, t=.01):
    """Signed upper bounds on margin. Negative excludes the indicated equal-energy launch."""
    C = (1+(1-t*t)**(-2))/2
    slope = e2-2*t*m2
    launch = {}
    for name, b, d in (("uniform", 0., 0.), ("rigid", 30., 30.), ("matched", 30., 80/3)):
        lower = formation_inventory.launch_floor(e0, b, d)
        requirement = e0*(lower**4/C)**(1/3)
        margin = e0-2*t*m0-requirement
        launch[name] = dict(normalized_inventory_floor=lower, required_minimum=requirement,
                            resting_margin_upper=margin, quadratic_margin_at_001=margin+.01**2*slope)
    return dict(t=t, C=C, slope=slope, launches=launch)


def audit(raw):
    """Restored two-axis tangent and forced mean. No prescribed incoming correction."""
    response, _, z, col, _ = timing_feedback.resume(raw)
    w = col/col[np.argmax(abs(col[:response.d.n]))]
    sector = raw["deformation"]["results"]["scan"][-1]["sectors"][0]
    require(tuple(sector["key"]) == kin.O, "zero angular Fourier sector")
    terms = constraint(response, w, z, sector)
    rows = [rays(response, w, z, sector, orders) for orders in ((42, 56), (50, 64))]
    coarse, fine = rows
    e0, x0, y0, m0 = fine["base"]
    e2, x2, y2, m2 = fine["total"]
    ix = len(sector["solution"]["wave"]["h"])
    archived = PROBES@(np.asarray(sector["path_load"])[ix:ix+4]@[1., 1j])
    balance = terms.sum(axis=(0, 1))+fine["total"][1:]
    checks = dict(constraint=max(abs(balance)), driven=max(abs(archived-fine["driven"][1:])),
                  returned_rigid=max(abs(fine["induced"][:3])),
                  refinement=max(abs(coarse["total"]-fine["total"])),
                  inventory=max(abs(row["inventory_change"]) for row in rows),
                  initial_energy=abs(e0-raw["circulation"]["results"]["streams"]["mean_parent_energy"]),
                  initial_moment=abs(m0-raw["evolving_flow"]["results"]["phase"]["momentum_moment"]))
    require(max(checks.values()) < 3.e-8, "canonical momentum, optical transport and inventory")
    return dict(moment_order=["E", "X", "Y", "M"], scan=rows,
                inventory_order=["rest", "quadratic mean", "first-order square"],
                constraint_order=[["restored mean", "phi products", "psi products"],
                                  ["gravity", "Maxwell", "signed pair"], ["X", "Y", "M"]],
                gradients=terms.real, balance=balance.real, checks=checks,
                launch_test=budgets(e0, m0, e2, m2), no_incoming_wave=True,
                status="Conditional quadratic support on the smooth coupled branch",
                physical_prediction=False, empirical_reference=None, relative_error=None)
