"""Initial untruncated electromagnetic and matter response to a degree-three parent release."""
import numpy as np

from .circulation_moving import basis
from .formation_gravity import modes
from .gap_metric import require
from .parent_stationary_energy import model
from .sustain_history import ARMS


def profile(y, left, right, n):
    p, dp = basis(y, left, right, n)
    w = (y**left*(1-y)**right)[:, None]**.5
    g = (left/y-right/(1-y))[:, None]/2
    return w*p, w*(g*p+dp)*(2*np.sqrt(y*(1-y)))[:, None]


def tr(a, b):
    return np.real((a[:, 0].conj()*b[:, 0]-a[:, 1].conj()*b[:, 1]))


def add_column(a, c, p, y, er):
    """Time derivative in temporal gauge. Project products only after extending the basis."""
    n, m = a.n, a.order+a.field_order+2
    up, down = a.spin(c)
    u, d = a.u@up, a.d@down
    x, z = np.sqrt(a.y)[:, None], np.sqrt(1-a.y)[:, None]
    du, dd = 2*x*z*(a.du@up), 2*x*z*(a.dd@down)
    v = (a.p@p)[:, None]
    f, g = x*x*v+z*z*v[::-1], x*z*(v-v[::-1])
    t = np.array([1., -1.])
    hu = t*((1.5+n-f)*u-dd+(-(n+1)*z/x+x/z+g)*d)+a.mu*u[:, ::-1]
    hd = t*((-.5-n+f)*d+du+(-n*z/x+g)*u)+a.mu*d[:, ::-1]

    def evaluate(zero, h, left, right):
        w = profile(a.y, left, right, m)[0]
        coef = w.T@(a.w[:, None]*h)
        require(np.max(abs(w@coef-h)) < 1.e-8, "resolved local Dirac product")
        b, db = profile(y, left, right, m)
        k = len(zero)
        return b[:, :k]@zero, db[:, :k]@zero, b@coef, db@coef

    u, du, hu, dhu = evaluate(up, hu, n, 0)
    d, dd, hd, dhd = evaluate(down, hd, n+1, 1)
    x, z = np.sqrt(y), np.sqrt(1-y)
    rho = (abs(u)**2+abs(d)**2).sum(axis=1)
    jr = 2*(u[:, 0].conj()*d[:, 0]-u[:, 1].conj()*d[:, 1]).imag
    j = x*(tr(u, u)-tr(d, d))-2*z*tr(u, d)
    j2 = z*(tr(u, u)-tr(d, d))+2*x*tr(u, d)
    spin = (abs(u)**2-abs(d)**2).sum(axis=1)
    mix = 2*(u.conj()*d).real.sum(axis=1)
    spin1, spin2 = x*spin-z*mix, z*spin+x*mix
    dt, et = -1j*hu, -1j*hd
    pressure = .5*(tr(u, u)+tr(d, d))+tr(d, du)-tr(u, dd)
    rate = (tr(u, dt)+tr(d, et)+tr(et, du)+tr(d, -1j*dhu)-tr(dt, dd)
            -tr(u, -1j*dhd)+er*jr)
    canonical = (u.conj()*du+d.conj()*dd+u.conj()*d).imag.sum(axis=1)
    momentum = .5*(canonical+tr(u, -1j*hd)+tr(d, 1j*hu))
    return np.array([rho, jr, j, j2, spin1, spin2, pressure, rate, momentum])


def snapshot(layer, state, y):
    """Use reflected latitudes together, with no repeated history or subsequent evolution."""
    r = layer.r
    a = r.a
    lam = a.lam
    y = np.r_[y, 1-y[::-1]]
    x, z = np.sqrt(y), np.sqrt(1-y)
    re, im, p, v = r.unpack(state)
    dv = basis(y, 0, 0, a.field_order)[1][:, r.scalar]
    er = -2*x*z*(dv@(lam*layer.sources(state)[0]/r.gauss))
    raw = add_column(a, re+1j*im, p, y, er)
    rho, jr, j, k, spin1, spin2, pr, rate, mom = raw
    rho = rho-rho[::-1]
    jr = jr+jr[::-1]
    j = j+k[::-1]
    spin = spin2-spin1[::-1]
    pr = pr+pr[::-1]
    rate = rate+rate[::-1]
    mom = mom-mom[::-1]
    b, db = basis(y, 1, 0, a.field_order)
    e = -x*(b@v)
    mag = 2*z*((b+y[:, None]*db)@p)
    de = x*(b@(r.omega2*p))-lam*j
    dm = 2*z*((b+y[:, None]*db)@v)
    dt = (e*de+mag*dm)/lam
    rate_em = dt+dt[::-1]+er*jr
    mom_em = (e*mag-(e*mag)[::-1])/lam
    return dict(rho=rho, jr=jr, j=j, spin=spin, P=pr, rate=rate, momentum=mom, er=er, e=e,
                b=mag, rate_em=rate_em, momentum_em=mom_em)


def coefficients(y, data, m, n, amplitude=1.):
    """Azimuthal sine and cosine coefficients. r points toward increasing y."""
    require((m, n) == (1, 0) or m+n == 3, "degree-three waves")
    x, z = np.sqrt(y), np.sqrt(1-y)
    if (m, n) == (1, 0):
        h, dh = x*(3*y-2), z*(9*y-2)
        a, b, da, db = 3*y-2, 0., 6*x*z, 0.
    else:
        h = amplitude*x**m*z**n
        dh = h*(m*z/x-n*x/z)
        a, b = m*h/x, n*h/z
        da, db = a*((m-1)*z/x-n*x/z), b*(m*z/x-(n-1)*x/z)
    read = {k: v[:len(y)] for k, v in data.items()}
    reflect = {k: v[len(y):][::-1] for k, v in data.items()}

    def cosine(tag):
        return h*read["rate"+tag]-2*dh*read["momentum"+tag]

    return dict(charge_sine=a*read["j"]+b*reflect["j"],
                intrinsic_phi_sine=a*read["rho"], intrinsic_psi_sine=b*read["rho"],
                coordinate_phi_cosine=h*read["j"], coordinate_psi_cosine=h*reflect["j"],
                electric_radial_sine=b*reflect["b"]-a*read["b"],
                magnetic_radial_sine=a*reflect["e"]-b*read["e"],
                magnetic_phi_sine=b*read["er"], magnetic_psi_sine=-a*read["er"],
                pressure_matter_sine=.5*(da*read["spin"]+db*reflect["spin"]),
                pressure_matter_cosine=cosine(""), pressure_field_cosine=cosine("_em"),
                pressure_total_cosine=cosine("")+cosine("_em"))


def probe(layer, state, cuts):
    """Fourier coefficients per unit initial slope of the relative clock."""
    a = layer.r.a
    y = np.r_[cuts, a.y]
    fields = snapshot(layer, state, y)
    n = len(cuts)
    ref = coefficients(y, fields, 1, 0)
    harmonics = [coefficients(y, fields, 3-i, i, u) for i, u in
                 enumerate((.5, np.sqrt(3)/2, np.sqrt(3)/2, .5))]
    rows = {}
    for name, feeds, weight in (("reference", [ref], 1.),
                                ("twin", [harmonics[0], harmonics[3]], np.sqrt(2)),
                                ("four", harmonics, 1.)):
        # The three real scalar probes all have root mean square 1/sqrt(8).
        def rms(*keys):
            square = sum(v[k][n:]**2 for v in feeds for k in keys)
            return float(2*weight*np.sqrt(a.w@square))

        tab = {k: rms(k) for k in ref}
        tab["intrinsic_current"] = rms("intrinsic_phi_sine", "intrinsic_psi_sine")
        tab["pressure"] = rms("pressure_total_cosine", "pressure_matter_sine")
        tab["magnetic"] = rms("magnetic_radial_sine", "magnetic_phi_sine", "magnetic_psi_sine")
        rows[name] = dict(rms_per_unit_fold=tab, harmonics=[
            {k: (weight*v[:n]).tolist() for k, v in feed.items()} for feed in feeds])
    j = fields["j"][n:len(y)]
    error = max(abs(a.p.T@(a.w*np.sqrt(a.y)*j)-layer.sources(state)[1]))
    require(error < 1.e-10, "magnetic current reconstruction")
    rows["current_reconstruction_error"] = float(error)
    return rows


def audit(electron, prior, restart):
    """Combined release of both gravitational modes. No new trajectory or fitted coefficient."""
    require(restart["turns"] == prior["turns"] == 1431 and set(restart["comparisons"]) == set(ARMS),
            "same occupied cuts")
    columns = {"e": restart["trials"]["e"], **restart["comparisons"]}
    layer = model(electron, columns["e"]["model"]["mu"]).layer
    results = {}
    for key, column in columns.items():
        y = [.5]+[entry["y"] for entry in prior["results"]["transfer"]["field"][key]["occupations"]]
        state = np.array(column["state"])[:layer.size]
        results[key] = dict(y=y, **probe(layer, state, y))
    first = results["e"]["reference"]["rms_per_unit_fold"]
    old = prior["results"]["spectra"]["cuts"]["e"]["modes"]["phi"]
    require(abs(first["charge_sine"]-old["charge_rate_rms"]) < 1.e-10 and
            abs(first["magnetic_psi_sine"]-old["magnetic_rate_rms"]) < 1.e-10,
            "initial clock derivative matches fixed fold")
    # The spatial scale terms enter only in cosine quadrature and cancel at release.
    modes_read = []
    for mode in modes():
        q, s = mode["spatial_change"], mode["release_slope"]
        modes_read.append(dict(frequency=mode["frequency"], sine_coefficient_per_unit_slope=1.,
                               release_slope=s, proper_pressure_first_derivative_multiplier=-4*q,
                               proper_magnetic_first_derivative_multiplier=-2*q))
    require(abs(sum(row["release_slope"] for row in modes_read)-1) < 1.e-12 and abs(sum(
        row["release_slope"]*row["proper_pressure_first_derivative_multiplier"]
        for row in modes_read)) < 1.e-12, "combined unit slope with zero spatial rate")
    return dict(status="conditional initial response before averaging longitude",
                assumptions=["1431 spinors and fields as reference initial data on the unit sphere",
                             "separate degree-three radiation release, no test-field gravitational recoil",
                             "unprojected local Dirac and Maxwell equations in temporal gauge",
                             "h=u=u'=0, h'=1, cuts evaluated at initial latitudes",
                             "coordinate flux is a first derivative, other coefficients are second derivatives"],
                modes=modes_read, cases=results, radial_maxwell_pressure_sine=0.,
                measured_jump_derived=False, physical_prediction=False,
                empirical_reference=None, relative_error=None)
