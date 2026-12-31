"""Signed local spinor contribution on the optical sphere."""


def spin_energy(y, mu, s, f, b, db, Q, dQ, Qt, V, A, psi):
    """Return the real Hamiltonian density at one interior latitude.

    Inputs are full site values. Derivative indices come first in db and dQ.
    For each owner psi contains the ket followed by its three unconnected
    orthonormal derivatives, with spin then mass indices. The angular factors
    already include the imaginary unit, the spin-row shift and inverse radius.
    No integration weight or background subtraction is included.

    This small-strain approximation keeps four powers of Q in exp(-Q/2)
    and through four nested commutators in the frame transformations.
    Symmetric dQ and Qt have zero axial part at even commutator depth.
    Products with the lapse, shift, spinors and other fields are retained.
    """
    import jax.numpy as jnp

    x, r = jnp.sqrt(y), jnp.sqrt(1-y)

    def pauli(m):
        longitudinal = m[..., 0, 0]-m[..., 1, 1]
        cross = m[..., 0, 1]+m[..., 1, 0]
        return jnp.stack((1j*(m[..., 1, 0]-m[..., 0, 1]),
                          x*longitudinal-r*cross, r*longitudinal+x*cross), axis=-1)

    # Hermitian derivative bilinears reduce to the imaginary parts at one site.
    signs = jnp.array([1., -1.])
    bra = signs[:, None, None]*psi[:, 0].conj()
    plain = jnp.einsum("osm,otrm->tsr", bra, psi)
    signed = jnp.einsum("osm,otrm->tsr", bra*signs, psi)
    rho = jnp.trace(plain[0]).real
    orbit = jnp.trace(plain[1:], axis1=-2, axis2=-1).imag
    mass = (bra*psi[:, 0, :, ::-1]).sum().real
    chi = jnp.trace(signed[0]).real
    spin = pauli(plain[0]).real
    currents = pauli(signed)
    current, stress = currents[0].real, currents[1:].imag

    def axial(m):
        return jnp.stack((m[..., 1, 2]-m[..., 2, 1],
                          m[..., 2, 0]-m[..., 0, 2],
                          m[..., 0, 1]-m[..., 1, 0]), axis=-1)

    half = .5*Q
    square = half@half
    eye = jnp.eye(3, dtype=Q.dtype)
    triad = f*(eye-half+square@(.5*eye-half/6+square/24))

    def comm(m):
        return half@m-m@half

    # exp(Q/2) D_beta exp(-Q/2), with D_ij = nabla_j beta_i.
    shift = db.T
    term = shift
    for k in range(1, 5):
        term = comm(term)/k
        shift = shift+term

    # Axial part of exp(Q/2) d exp(-Q/2) in space and coordinate time.
    first = comm(jnp.concatenate((dQ, Qt[None]), axis=0))
    rot = -.25*axial(first+comm(comm(first))/12)
    connection = .5*jnp.trace(triad)+.25*(rot[:3]*triad).sum()
    omega = -.5*b+.25*(axial(shift)+rot[3]-b@rot[:3])
    return ((V+b@A)*rho+mu*f*s*mass+connection*chi+omega@spin
            -b@orbit-(triad@A)@current+(triad*stress).sum())
