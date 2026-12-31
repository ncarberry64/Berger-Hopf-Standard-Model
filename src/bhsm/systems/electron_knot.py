"""Relative texture and electric flux of the saved smooth pair through order two."""
import numpy as np

from . import deformation_fields as df
from .gap_metric import require
from .selection_modes import radial


def texture(u, v):
    """Real three-vector from signed density and the complex mass transition.

    The last two indices are the spin row and mass leg. Both occupations
    transform with the same spin frame and the same electromagnetic phase.
    """
    def dot(x, y):
        return (x.conj()*y).sum(axis=(-2, -1))
    a = 2*dot(u, v[..., ::-1])
    return np.stack((a.real, a.imag, (dot(u, u)-dot(v, v)).real), axis=-1)


def _layers(run, sol):
    """Include both sides of each harmonic, once for the real mean."""
    require(set(run.fields) == {df.A, df.B, df.neg(df.A), df.neg(df.B)},
            "both growing directions")
    require(set(sol) == set(df.EVEN), "all five quadratic sectors")
    second = {k: s.field for k, s in sol.items()}
    second.update({df.neg(k): s.mirror for k, s in sol.items() if k != df.O})
    return ({df.O: run.bg}, run.fields, second)


class _Projection:
    """Project regular radial rows on the original quadrature without fitting."""
    def __init__(self, bg, count):
        self.bg, self.count = bg, count
        self.table = {}
        self.residual = 0.

    def coefficients(self, powers, rows):
        i, j = map(abs, powers)
        if (i, j) not in self.table:
            degrees = i+j+2*np.arange(self.count)
            require(degrees[-1] < 2*len(self.bg.y), "polynomial quadrature")
            self.table[i, j] = (radial(self.bg.y, i, j, self.count)[0], degrees)
        f, degrees = self.table[i, j]
        c = (f.T*self.bg.w)@rows
        self.residual = max(self.residual, np.max(abs(f@c-rows)))
        return c, degrees

    def spinor(self, column, owner, harmonic, base):
        """Bounds on values, latitude derivatives, and stripped angle derivatives."""
        expected = (5, 0) if owner == 0 else (0, 5)
        require(column.key == df.add(expected, harmonic), "phase of each mass pair")
        rows = []
        for spin in (0, 1):
            k = df.add(column.key, (spin, spin))
            c, degree = self.coefficients(k, column.rows[:, spin, :])
            if base and spin == 0:
                c[0, owner] -= 1.  # subtract sqrt(6) z_(owner+1)^5
            b = (degree+1)*np.linalg.norm(c, axis=1)
            rows.append([b.sum(), degree@b, *(np.abs(harmonic)*b.sum())])
        return np.linalg.norm(rows, axis=0)

    def electric(self, displacement, harmonic, base):
        """Bound polar components after removing their component parities."""
        m, n = harmonic
        out = np.zeros(4)
        for i in range(3):
            powers = ((m+(i != 2)) % 2, (n+(i != 1)) % 2)
            c, degree = self.coefficients(powers, displacement[:, i])
            if base and i == 0:
                center = radial(np.array([.5]), *powers, self.count)[0][0]@c
                out[0] = center.real
                out[3] = (degree*(degree+1))@abs(c)
            else:
                out[i] = (degree+1)@abs(c)
        return out


def _bounds(layers, count):
    proj = _Projection(layers[0][df.O], count)
    spinor, electric = [], []
    for order, waves in enumerate(layers):
        legs, disp = np.zeros((2, 4)), np.zeros(4)
        for k, w in waves.items():
            require(np.max(abs(w.D-waves[df.neg(k)].D.conj())) < 1.e-12,
                    "real electric displacement")
            for j, column in enumerate(w.ket):
                legs[j] += proj.spinor(column, j, k, order == 0)
            disp += proj.electric(w.D, k, order == 0)
        spinor.append(np.linalg.norm(legs, axis=0))
        electric.append(disp)
    return np.array(spinor), np.array(electric), float(proj.residual)


def _margin(spinor, electric, amplitude, width):
    """Apply the harmonic bounds uniformly on both angles and the full band."""
    require(0 < width < .5 and amplitude >= 0, "latitude band and amplitude")
    a = np.array([1., amplitude, amplitude**2])
    e, dr, dp, dq = a@spinor
    x, y = .5-width, .5+width
    beta = np.sqrt(12*.5**5)
    b = np.sqrt(6*(y**5+x**5))
    error = (2*b+e)*e
    density = 6*(y**5-x**5)-error
    transition = 12*(x*y)**2.5-error
    slope = 7.5*np.sqrt(x*y)-2*(5*np.sqrt(12*y**5)*e+(b+e)*dr)
    # D_r at the center is negative. Take absolute perturbation bounds.
    rest = electric[0]
    delta = a[1:]@electric[1:]
    normal = -rest[0]-rest[3]*np.arcsin(2*width)/2-delta[0]
    transverse = 2*(b+e)*((rest[1:3]+delta[1:3])@[dp, dq])/np.sqrt(x)
    return dict(spinor_distance_upper=float(e),
                texture_norm_lower=float(beta**2-(2*beta+e)*e),
                exterior_charge_abs_lower=float(density),
                twice_mass_element_lower=float(transition),
                radial_charge_slope_lower=float(slope),
                minus_radial_D_lower=float(normal),
                minus_D_dot_charge_gradient_lower=float(normal*slope-transverse))


def measure(run, sol, third=None):
    """Read a complete quadratic snapshot. The cubic packet lacks other angles."""
    layers = _layers(run, sol)
    spinor, electric, residual = _bounds(layers, 40)
    s2, d2, r2 = _bounds(layers, 48)
    checks = dict(reconstruction=max(residual, r2),
                  order_change=float(max(np.max(abs(s2-spinor)), np.max(abs(d2-electric)))))
    require(checks["reconstruction"] < 1.e-8 and checks["order_change"] < 1.e-5,
            "same Jacobi rows at both projection orders")
    amplitude, width = .010, .06
    # Use the larger bound for each entry, including the less negative center.
    margins = _margin(np.maximum(spinor, s2), np.maximum(electric, d2), amplitude, width)
    require(all(v > 0 for k, v in margins.items() if k.endswith("_lower")),
            "nonvanishing texture, unique signed zero and crossing electric flux")
    return dict(status="conditional estimates on the quadratic snapshot",
                assumptions=["smooth n=5 signed pair, specified spin frame and mass pairing",
                             "saved two angular modes with their quadratic response",
                             "finite Jacobi expansions, floating point coefficient bounds"],
                amplitude_max=amplitude, charge_zero_band_y=[.44, .56],
                hopf_abs=25, mass_phase_winding=[-5, 5],
                spinor_bounds_by_order=spinor.tolist(),
                electric_bounds_by_order=electric.tolist(),
                complete_orders=[0, 1, 2], includes_cubic=False,
                checks=checks, **margins, empirical_reference=None, relative_error=None,
                physical_seed_identified=False, physical_prediction=False)
