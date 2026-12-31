"""Recover the opposing first-plane angular moments from the charged pair and its fields."""
import numpy as np

from .circulation_moving import Linked
from .circulation_streams import response
from .gap_metric import require
from .recirc_loop import model


def profiles(a, degree):
    """Use the rigid generator first, then unit-norm nonrigid first-plane generators."""
    require(0 <= degree < a.field_order, "available Jacobi profiles")
    k = a.p[:, :degree+1].copy()
    k[:, 0] = 1.
    return k, a.dp[:, :degree+1]


def components(a, c, degree=9, potential=None):
    """Separate the charged angular source in the reflected sector.

    Entries are unscaled moments M_0,...,M_degree. The optional transverse
    potential is its first-plane profile sampled on a.y, not basis coefficients.
    """
    y, z, w = a.y, 1-a.y, a.w
    k, dk = profiles(a, degree)
    up, down = a.spin(c)
    u, d = a.u@up, a.d@down
    u2, d2 = (abs(u)**2).sum(axis=1), (abs(d)**2).sum(axis=1)
    f, s3, s2 = u2+d2, u2-d2, 2*(u.conj()*d).sum(axis=1).real
    rho = f-f[::-1]
    # Instantaneous Gauss solution. A real or complex spinor gives a real density.
    j = np.arange(1, a.field_order)
    dv = a.dv[:, 1:]@((a.v[:, 1:].T@(w*rho))*a.lam/(4*j*(j+1)))
    if potential is None:
        p = a.fields(c.real)[1]
        if np.iscomplexobj(c):
            p = p+a.fields(c.imag)[1]
    else:
        p = np.asarray(potential)
        require(p.shape == y.shape and np.isrealobj(p), "real transverse profile on the optical grid")
    dp = a.dp@(a.p.T@(w*y*p))
    phase = ((a.n+.5)*k-.5*k[::-1]).T@(w*f)
    spin = .5*((dk-dk[::-1]).T@(w*y*z*s3)
               +(dk*y[:, None]+dk[::-1]*z[:, None]).T@(w*np.sqrt(y*z)*s2))
    connection = -k.T@(w*rho*y*p)
    maxwell = k.T@(w*4*y*z*dv*(p+y*dp)/a.lam)
    residual = -dk.T@(w*4*y*y*z*dv*p/a.lam)
    require(max(abs(connection+maxwell-residual)) < 1.e-9, "Gauss angular cancellation")
    matter = phase+spin+connection
    return dict(phase=phase, spin=spin, connection=connection, maxwell=maxwell,
                matter=matter, total=matter+maxwell)


def project(a, fields, degree):
    """Independent projection of the local symmetric stress in circulation_stress.tensor."""
    k, _ = profiles(a, degree)
    root = np.sqrt(a.y)
    em = -fields["electric"]*fields["b2"]/a.lam
    total = k.T@(a.w*root*fields["flow1"])
    maxwell = k.T@(a.w*root*em)
    return total, maxwell


def audit(electron):
    """The direct charged projection precedes comparison with the previous inverse sky."""
    a = Linked(electron, 5, order=12, grid=144)
    gamma = a.lam/3
    fields, state, _, flux, c = response(a, gamma)
    parts = components(a, c)
    direct, em = project(a, fields, 9)
    require(max(abs(direct-parts["total"])) < 1.e-9 and max(abs(em-parts["maxwell"])) < 1.e-9,
            "local and canonical angular moments")
    v, p, _, _ = a.fields(c)
    level = c@a.matter(v, p, 1+gamma*state[0])@c
    electric = a.w@(fields["charge"]*v)/2
    magnetic = a.w@(a.y*fields["current1"]*p)
    energy = a.w@fields["energy"]
    other = a.w@(np.sqrt(1-a.y)*fields["flow2"])
    require(max(abs(energy-(2*level-electric+magnetic)),
                abs(a.w@fields["field"]-electric-magnetic),
                abs(a.w@fields["charge"]), abs(direct[0]-a.n), abs(other+a.n)) < 1.e-9,
            "energy, charge and both rigid angular integrals")
    # Only this comparison requires the previously inverted sky.
    loop = model(flux, gamma, 9)
    prep = loop.bulk[:, 1]
    sky = loop.scale*np.r_[prep[0], loop.k.T@prep]
    require(max(abs(direct+sky)) < 1.e-9, "opposite sky moments including rigid rotation")
    weights = loop.read*loop.a/(1+loop.a/3)/loop.scale**2

    def save(row):
        return dict(first_plane=np.round(row, 11).tolist(),
                    differential=round(float(weights@row[1:]), 15))

    return dict(status="conditional stationary charged and field origin of the opposing moment",
                assumptions=["saved reflected n=5 pair on the optical comparison",
                             "stationary Maxwell fields, conformal trace adjustment",
                             "linear readout at fixed source, no dynamics inferred"],
                degrees=list(range(10)), contributions={name: save(r) for name, r in parts.items()},
                initial_sky=np.round(sky, 11).tolist(),
                opposing_input=np.round(-direct[1:]/loop.scale, 13).tolist(),
                pair_plus_field_energy=round(float(energy), 11),
                electric_energy=round(float(electric), 12), magnetic_energy=round(float(magnetic), 12),
                hopf_electric_current=round(float(2*a.w@(a.y*fields["current1"])), 11),
                total_charge=0, angular_numbers=[5, -5], balance_errors_below=1.e-9,
                independent_preparation_derived=False, stability_derived=False,
                physical_prediction=False, empirical_reference=None, relative_error=None)
