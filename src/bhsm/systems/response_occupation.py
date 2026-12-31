"""Resolve the moving scalar vertex with current, directional loads and row imbalance."""
import numpy as np

from .channel_covariance import X, Y, Z, comm, weights
from .channel_impulse import launch
from .encapsulation_stationary import split
from .equilibrium_memory import parts
from .exchange_levels import Levels
from .gap_metric import require
from .parent_stationary_energy import model
from .preparation_waves import Waves


def projection(layer, levels, potential, strain):
    """Decompose the opposite part of the two-row Hamiltonian without fitting a matrix."""
    a = layer.r.a
    n = a.m
    raw = -levels.magnetic[:, :n, :n]
    mixed = levels.mixed[:, :, :n, :n]
    pressure = levels.direct[:, :n, :n]+np.einsum("ijkl,j->ikl", mixed, potential)
    shape = np.sqrt(3)*np.array([-1., 1., 0., 0.])
    free = np.diag(levels.e[:n])
    hopf = raw[0]/np.sqrt(2.)
    bare = np.einsum("i,ijk->jk", shape, levels.direct[:, :n, :n])
    identity = np.eye(n)
    require(np.linalg.norm(free-3*(a.n+1)*hopf+1.5*identity-bare) < 1.e-9, "free identity")
    p = a.p@potential
    profile = 3*(a.n+1)-3*(a.y*p+(1-a.y)*p[::-1])
    # The even profile is in the retained Jacobi basis at n=5.
    coeff = a.p.T@(a.w*a.y*profile)
    require(np.max(abs(a.p@coeff-profile)) < 1.e-8, "retained magnetic profile")
    magnetic = np.einsum("i,ijk->jk", coeff, raw)
    stress = np.einsum("i,ijk->jk", strain+shape, pressure)
    return raw, mixed, pressure, np.stack([magnetic, stress, -1.5*identity])


def null_direction(a):
    """Zero pointwise spin cross density and nonzero radial derivative."""
    n, b = a.n, a.order+1
    require(n == 5 and a.order >= 2, "two radial spin levels")
    alpha = (n+2)/(n+4)*np.sqrt(2*(n+3)*(n+2)/((n+1)*(n+5)))
    beta = -n/(n+4)*np.sqrt((n+3)/(n+1))
    row = np.zeros((a.m, a.m))
    row[1, b], row[0, b+1], row[0, b] = .5, -alpha/2, -beta/2
    density = (a.u@row[:b, b:]*a.d).sum(axis=1)
    require(np.linalg.norm(row) < 1 and max(abs(density)) < 1.e-11, "magnetic cancellation")
    return row+row.T


def third_rate(v, d, t, r, x, signed):
    """Row difference in the third occupation derivative by direct nested commutation."""
    probe = np.kron(X, np.eye(len(v)))
    common = np.kron(np.eye(2), v)+np.kron(Z, d)
    sum3 = np.zeros_like(common, dtype=complex)
    for w, weight in zip(t, r, strict=True):
        z = weight*np.kron(Y, signed)
        for k in range(3):
            z = -1j*comm(common+x*w*probe, z)
            if k == 2:
                sum3 += z
    m = len(v)
    return sum3[:m, :m]-sum3[m:, m:]


def contrast(v, d, fields, signed, family, x):
    """Recover the mixed scalar coefficient from the third rate of the measured sources."""
    raw, mixed, pressure, terms = fields
    t, r, area = weights(family)
    require(np.linalg.norm(signed, 2) < 1+1.e-11 and abs(np.trace(signed)) < 1.e-11,
            "trace-free pure occupation contrast")
    factor = -16*x**3*area*t.sum()
    rate = third_rate(v, d, t, r, x, signed)
    require(np.linalg.norm(rate-factor*signed) < 1.e-9, "cubic current derivative")

    def read(op):
        values = np.trace(op@rate, axis1=-1, axis2=-2)
        require(np.max(abs(values.imag)) < 1.e-9, "real current rates")
        return values.real

    pieces = -read(terms)/(2*x*x*t.sum())
    coefficient = 8*x*area*np.trace(d@signed)
    require(abs(sum(pieces[:2])-coefficient) < 1.e-8, "reconstructed mixed response")
    return dict(hopf_third=read(raw[0]/np.sqrt(2.)), bare_max_third=max(abs(read(raw))),
                strain_vertex_max_third=np.max(abs(read(mixed))),
                pressure_third=read(pressure).round(9).tolist(),
                from_current=pieces[0], from_pressure=pieces[1], mixed_quadratic=coefficient)


def cut(electron, restart):
    """Read the latest unforced contact with no new trajectory or perturbation history."""
    spec = restart["model"]
    require(restart["turns"] == 1156 and spec["winding"] == 5 and spec["strains"],
            "trip 1156 winding-five moving contact")
    response = model(electron, spec["mu"], spec["degree"], spec["radial_order"])
    layer = response.layer
    levels = Levels(layer)
    state = np.array(restart["state"])
    left, right, _, _, velocity, strain, *_ = parts(layer, state)
    strain = Waves(layer).scale*strain
    z = state[:layer.size]
    src = layer.sources(z)
    a, b = layer.shifted(src[2], left, right, velocity)
    p = layer.r.unpack(z)[2]
    h = np.diag(levels.e)+levels.channels(src, p, a, b, strain).sum(axis=0)
    v, d = split(h, spec["mu"])
    fields = projection(layer, levels, p, strain)
    raw, _, _, terms = fields
    require(np.linalg.norm(d-terms.sum(axis=0)) < 1.e-9, "moving projection")
    u, w = np.split(levels.amplitudes(z), 2)

    def current(op):
        return 2*np.real(u.conj()@op@u-w.conj()@op@w)

    slopes = 4*current(terms)
    rates = -8*np.imag(u.conj()@terms@w)
    actual = launch(response, state)
    require(abs(slopes.sum()-actual["impulse_slope"]) < 1.e-9 and
            abs(sum(rates)-actual["initial_rate"]) < 1.e-9, "same scalar variation")
    result = dict(hopf_current=current(raw[0]/np.sqrt(2.)), scalar_rate=sum(rates),
                  scalar_impulse_slope=sum(slopes), slope_parts=slopes.tolist(),
                  rate_parts=rates.tolist())
    return result, (layer, levels, v, d, fields)


def audit(electron, family, trials):
    """Measured optical probes, then two distinct occupation tests on one geometry."""
    t, _, _ = weights(family)
    x = trials["tau"]["model"]["mu"]
    require(max(abs(trials[k]["model"]["mu"]/x-w)
                for k, w in zip(("e", "mu", "tau"), t)) < 1.e-12, "original family weights")
    cases = {}
    for key in ("e", "mu", "tau"):
        cases[key], data = cut(electron, trials[key])
        if key == "e":
            layer, levels, v, d, fields = data
    a = layer.r.a
    free = levels.e[:a.m]
    prior = np.diag((free == 6.5).astype(float)-(free == -7.5).astype(float))
    basis = levels.p[:a.m, :a.m]
    hidden = basis.T@null_direction(a)@basis
    first, second = (contrast(v, d, fields, s, family, x) for s in (prior, hidden))
    require(abs(first["hopf_third"]) > 1 and abs(second["mixed_quadratic"]) > 1 and
            max(second["bare_max_third"], second["strain_vertex_max_third"]) < 1.e-9,
            "pressure resolves the magnetic ambiguity")
    # Suppress roundoff in analytically vanishing components.
    for row in (first, second):
        for key, value in row.items():
            if key != "pressure_third":
                row[key] = round(float(value), 9)
    return dict(status="conditional moving scalar and current identity at trip 1156",
                assumptions=["fixed optical spatial winding and retained row-diagonal vertices",
                             "paired moving trials, one charged leg in the occupation contrast",
                             "third rates of matter projections on the instantaneous basis",
                             "trace-free family-null Y contrasts on the same cut"],
                order=["magnetic", "directional_pressure", "row_imbalance"],
                cases=cases, original_contrast=first, magnetic_null_contrast=second,
                projection_error_below=1.e-9, mixed_reconstruction_error_below=1.e-8,
                physical_occupation_selected=False, physical_prediction=False,
                pauli_moment_derived=False, empirical_reference=None, relative_error=None)
