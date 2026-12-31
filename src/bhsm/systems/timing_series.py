"""Forced responses and a conservative expansion retaining repeated path advection."""
import numpy as np
from scipy import linalg as la

from . import timing_kinetic as kin
from .gap_metric import require
from .timing_kinetic import A, B, O, add, neg


def forced(d, frequency, f):
    """Solve for the fundamental fields using the full constrained response to a source."""
    c, s = d.c, d.s
    require(not np.any(f[c:s]), "nonlinear path stress supplied in the metric rows")
    h, r = d.h[:c, s:], d.h[c:s, s:]
    u = la.solve(frequency*d.g[:c, :c]-d.h[:c, :c], np.column_stack((f[:c], h)))
    p = r/((frequency-d.rates)*d.g.diagonal()[c:s])[:, None]
    op = frequency*d.g[s:, s:]-d.h[s:, s:]-h.T@u[:, f.shape[1]:]-r.T@p
    g = la.solve(op, f[s:]+h.T@u[:, :f.shape[1]])
    return np.vstack((u[:, :f.shape[1]]+u[:, f.shape[1]:]@g, p@g, g))

def operators(grid):
    """Single-axis kernels. Swap p,q planes by q reflection and shift flight phase for psi."""
    d = grid.response.d
    ix = np.r_[d.r:d.r+d.m, d.q.start:d.q.stop, d.r+d.m:len(d.g)]
    kernels = []
    for t in grid.times:
        z, _, v = grid.orbit(t)
        f, tensor, shift = kin.basis(grid.response, z)
        vel = v.reshape(-1, 3)
        k = np.column_stack((f, -.5*np.einsum("nkij,ni,nj->nk", tensor, vel, vel),
                             -np.einsum("nki,ni->nk", shift, vel)))
        kernels.append(d.scale[ix]*k)
    op = np.stack(kernels)
    return op.reshape((-1, len(ix))), ix


def waves(grid, kernel, ix, column):
    """Recover both angular signals on the sky, including the reversed shift."""
    d = grid.response.d
    shape = (grid.steps, *grid.x.shape)
    pair = np.column_stack((column[ix], np.where(ix < d.r+d.m, 1., -1.)*column[ix].conj()))
    phi, psi = (kernel@pair).T.reshape((2, *shape))
    # z2(t)=i*z1(t-pi/2; p,-q). Both signs of the harmonic are retained.
    psi = 1j*np.roll(psi[:, :, ::-1], grid.steps//2, axis=0)
    psi[:grid.steps//2] *= -1
    return kin.conjugates({A: phi, B: psi})


def active(order, last):
    """Half of all orientations that can feed the outgoing fundamental or the mean."""
    size = min(order, last+1-order)
    return [(i, j) for i in range(size+1) for j in range(i-size, size-i+1, 2)
            if (i, j) >= O]


def known(grid, order, key, bright, jets, freq):
    """Known nonlinear source. The unknown current-order field is on the left."""
    total = 0.
    for j in range(1, order, 2):
        for q, wave in jets[j].items():
            p = add(key, neg(q))
            b = bright[order-j].get(p)
            if b is not None:
                total = total+grid.advect(grid.jet(b, p), p, wave, q)
    return grid.invert(total, key, freq)


def balances(grid, order, bright, cols, jets):
    """Angular momenta and energy at one even order in the projected Hamiltonian."""
    d = grid.response.d
    energy, angular, coupling = 0., 0., 0.
    for j in range(1, order, 2):
        left, right = cols[j], cols[order-j]
        energy += 2*np.vdot(left, d.h@right).real
        angular += np.vdot(left, d.g@right).real
        coupling += 4*grid.average(jets[j][A][0].conj()*bright[order-j][A]).real
    radiance = bright[order][O].real
    paths = np.array([grid.average(x*radiance) for x in (1., grid.x, grid.y)])
    components = np.array([energy+coupling, angular, -angular])
    residual = np.max(abs(components+paths))/max(1., abs(energy), abs(coupling), max(abs(paths)))
    return dict(order=order, path=paths, rest=components, metric_and_matter=energy,
                interaction=coupling, relative_error=residual)


def series(response, column, z, grid, charge_marker, last=5):
    """Causal perturbation series in unit leading spin amplitude per axis.

    Keep the full linear Hessian, the common first-harmonic ray Hamiltonian and
    the exact transport nonlinearity. Exclude the other nonlinearities in this
    comparison. A path variable in the linear pencil is only an auxiliary field.
    """
    d = response.d
    i = np.argmax(abs(column[:d.n]))
    first = column/column[i]
    weights = np.broadcast_to(grid.weights/grid.steps, (grid.steps, *grid.x.shape)).ravel()
    kernel, ix = operators(grid)
    bright, jets, cols = {}, {}, {}
    budgets, readout = [], []
    tests = []
    for n in range(1, last+2):
        def freq(key):
            return (key[0]-key[1])*z.real+1j*n*z.imag
        b = {key: known(grid, n, key, bright, jets, freq(key))
             for key in active(n, last)} if n > 1 else {}
        if n % 2:
            if n == 1:
                w = first.copy()
            else:
                f = np.zeros_like(first)
                f[ix] = kernel.T@(weights*b[A].ravel().conj())
                f = f.conj()
                w = forced(d, freq(A), f[:, None])[:, 0]
                residual = (d.h@w+f)-freq(A)*(d.g@w)
                tests.append(la.norm(residual)/max(1., la.norm(f)))
            cols[n] = w.copy()
            cols[n][d.c:d.s] = 0.
            h = waves(grid, kernel, ix, w)
            jets[n] = {k: grid.jet(v, k) for k, v in h.items()}
            for k in (A, B):
                b[k] = b.get(k, 0.)+grid.invert(grid.direct(jets[n][k], k), k, freq(k))
            density = (kernel[:, :d.m].T@(weights*b[A].ravel().conj())).conj()/d.scale[ix[:d.m]]
            if n == 1:
                p1 = density
                tests.append(la.norm(p1-d.columns[:, :d.m].T@w[d.c:d.s])/la.norm(p1))
            readout.append([w[i], (charge_marker@w)/(charge_marker@first),
                            np.vdot(p1, density)/np.vdot(p1, p1)])
        bright[n] = kin.conjugates(b)
        if n % 2 == 0:
            budgets.append(balances(grid, n, bright, cols, jets))
    return np.array(readout), budgets, tests


def rate_series(values):
    """Logarithmic time derivative divided by sigma in terms of measured charge power.

    Remove the linear carrier. Transform from the extrapolated growing amplitude
    to the squared modulus of the actual dominant charged component.
    """
    count = len(values)
    growth = np.zeros_like(values)
    growth[0] = 1.
    for j in range(1, count):
        growth[j] = 2*j*values[j]-(growth[1:j]*values[j-1:0:-1]).sum(axis=0)
    power = np.convolve(values[:, 0], values[:, 0].conj()).real[:count]
    change = np.eye(count)
    for k in range(1, count):
        change[1:, k] = np.convolve(change[:, k-1], power)[:count-1]
    return growth, la.solve_triangular(change, growth, lower=True, unit_diagonal=True)


def pair(z):
    return np.stack((np.real(z), np.imag(z)), axis=-1)


def repeated(response, column, z, marker, orders, last=9):
    """Timing in the comparison retaining only the path transport nonlinearity."""
    grid = kin.Orbits(response, *orders)
    values, budgets, errors = series(response, column, z, grid, marker, last)
    linear, observed = rate_series(values)
    # The extrapolated zero is a scale for testing the expansion only.
    trial = -1./observed[1, 0].real
    require(trial > 0., "charge slows at lowest nonlinear order")
    samples = []
    for power in (2.5e-5, 1.e-4, trial):
        terms = observed*(power**np.arange(len(values)))[:, None]
        partial = np.cumsum(terms, axis=0)
        samples.append(dict(charge_power=power, growth_ratio=partial.real,
                            frequency_change=-z.imag*partial.imag))
    require(max(errors+[b["relative_error"] for b in budgets]) < 1.e-7,
            "closed energy and angular exchange in repeated transport")
    return dict(orders=orders, observables=["charged component", "linear circle readout",
                                          "projected optical density"],
                field_orders=list(range(1, last+1, 2)), field=pair(values),
                rate_in_extrapolated_power=pair(linear), rate_in_measured_power=pair(observed),
                apparent_zero_amplitude=np.sqrt(trial), samples=samples,
                checks=errors, budgets=budgets, all_nonlinearities=False)
