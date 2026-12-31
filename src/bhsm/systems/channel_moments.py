"""Recover the scalar impulse from two matrix moments and the first moment rate."""
import numpy as np

from .channel_covariance import X, Y, Z, comm, fields, weights
from .gap_metric import require


def seeds(t, x, common, probe, n0, n1, rate1):
    """Kicks of all three independent occupations in the common free spatial frame."""
    require(len(t) == 3 and 0 < t[0] < t[1] < t[2] and x > 0, "three distinct weights")
    k0, k1 = (-1j*comm(probe, n) for n in (n0, n1))
    k2 = (rate1+1j*comm(common, n1))/x
    out = []
    for i in range(3):
        a, b, c = t[i], t[(i+1) % 3], t[(i+2) % 3]
        out.append((k2-(b+c)*k1+b*c*k0)/((a-b)*(a-c)))
    return np.array(out)


def moment_contrast(t, x, common, probe, changes):
    """Construct only the matrix data needed at the cut. Normalize one charged leg."""
    z = np.asarray(changes)
    n0, n1 = z.sum(axis=0), np.einsum("f,fij->ij", t, z)
    rate = sum(-1j*f*comm(common+x*f*probe, n) for f, n in zip(t, z))
    return n0, n1, rate


def scalar_jets(t, x, common, probe, changes, derivative):
    """Derivatives of the two free sources and separate retarded contrasts."""
    moments = np.zeros((4, 2), complex)
    coefficients = np.zeros((2, 2, 2), complex)
    for weight, z in zip(t, changes, strict=True):
        v = np.array([1., weight])
        h = common+x*weight*probe
        h1 = 1j*comm(h, probe)
        h2 = 1j*(comm(h, h1)+comm(derivative, probe))
        h3 = 1j*(comm(h, h2)+comm(derivative, h1)+comm(h, 1j*comm(derivative, probe)))
        # A common H'' term drops out against both vanishing initial matrix moments.
        for i, b in enumerate([probe, h1, h2, h3]):
            moments[i] += v*np.trace(z@b)
        for i, b in enumerate((h1, h2/2)):
            coefficients[i] -= 1j*np.trace(z@comm(b, probe))*np.outer(v, v)
    require(np.max(abs(moments.imag)) < 1.e-8, "real scalar sources")
    return moments.real, coefficients.real


def audit(electron, family, restart, x):
    """A short-delay response from unforced scalar rates on the saved optical cut."""
    v, d, signed = fields(electron, restart)
    t, r, _ = weights(family)
    probe = np.kron(X, np.eye(len(d)))
    common = np.kron(np.eye(2), v)+np.kron(Z, d)
    changes = [f*np.kron(Y, signed) for f in r]
    moments = moment_contrast(t, x, common, probe, changes)
    initial = seeds(t, x, common, probe, *moments)
    direct = np.array([-1j*comm(probe, z) for z in changes])
    require(np.linalg.norm(initial-direct) < 1.e-11, "three reconstructed responses")
    # For this Y contrast all terms involving the common field rate vanish.
    values, kernel = scalar_jets(t, x, common, probe, changes, 0*common)
    linear = values[2, 1]/x
    mixed = values[3, 0]/(2*x)
    last = values[3, 1]/(4*x)+t.sum()*mixed/2
    require(np.max(abs(values[:3])) < 1.e-10 and abs(linear) < 1.e-10 and
            np.max(abs(kernel[1]-np.array([[0., mixed], [mixed, last]]))) < 1.e-9,
            "unforced derivative readout")
    return dict(status="conditional occupation contrast, one charged leg",
                assumptions=["common prescribed optical fields with constant mass scale",
                             "three independent blocks, identical spatial profile for both probes",
                             "unforced derivatives are for the constructed contrast, not a measured state"],
                mixed_quadratic=round(float(mixed), 10),
                unforced_third_rates=values[3].round(10).tolist(),
                moment_matrix_condition=round(float(np.linalg.cond(np.vander(t))), 9),
                reconstruction_error_below=1.e-11, empirical_reference=None,
                relative_error=None, physical_prediction=False)
