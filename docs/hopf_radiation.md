# From a magnetic initial field to electric energy in motion

**Maxwell evolution can produce an electric field from a purely magnetic start.** In the example here the energy also travels across a toroidal surface on a closed spatial slice. Its outward flux has a definite sign for part of the evolution and later reverses.

The question comes from Norman's interpretation of magnetic structure as a spacetime fold or ripple and electric fields as its radiant energy. The calculation tests the conversion and transport part of that interpretation. It uses the Maxwell field on a supplied metric. Deriving the magnetic field itself from a geometric fold would require an additional identification in the action.

[Calculation](../src/bhsm/systems/hopf_radiation.py) · [Independent four-dimensional tests](../tests/test_systems_hopf_radiation.py) · [Enclosure balance](enclosure_balance.md) · [Metric comparison](axis_gravity.md)

## Why the direction of the curl matters

On the unit round three-sphere let $K_+$ be a unit Hopf field with curl $+2K_+$. A source-free mode starting with this magnetic field alone has conformal fields $\mathcal B=\cos(2\eta)K_+$ and $\mathcal E=\sin(2\eta)K_+$. Electric energy appears, yet the flux $\mathcal E\times\mathcal B$ vanishes everywhere. Conversion alone cannot establish outward transport.

The [saved gauge triplet](../theory/ae3_c2_coexact_gauge_form_shape.md) contains the positive curl sector. For an independent comparison include an opposite-curl spatial mode $K_-$ with the same magnitude of curl eigenvalue. This requires additional initial data outside that saved triplet. The two signs here label spatial curl, distinct from the two chiral factors in the boundary problem. No BHSM production amplitude or physical photon normalization is inferred.

Use the oriented unit metric

$$
 d\Omega_3^2=dr^2+\cos^2r\,d\alpha^2+\sin^2r\,d\beta^2,\qquad
 0\le r\le\pi/2 .
$$

Both angles have period $2\pi$. Choose $K_\pm=\partial_\alpha\mp\partial_\beta$. The two divergence-free unit fields obey

$$
 \operatorname{curl}K_\pm=\pm 2 K_\pm,\quad
 D=K_+\cdot K_-=\cos(2r),\quad
 K_+\times K_-=\sin(2r)e_r=-\tfrac12\nabla D .
$$

Since the unit volume element is $\sin r\cos r\,dr\,d\alpha\,d\beta$, integrating over the two angles gives $\pi^2|dD|$. Thus $D$ is uniform on $[-1,1]$ under normalized spatial volume. The region $D>d$ is a solid torus for $-1<d<1$, with outward normal $e_r$.

## The fields and their stress

Use $ds^2=R(\eta)^2(-d\eta^2+d\Omega_3^2)$ with $R>0$ and $dt=R\,d\eta$. In units $c=1$, write $\mathcal E=R^2 E$ and $\mathcal B=R^2 B$ for the conformally rescaled fields of comoving orthonormal observers. Set the two initial magnetic amplitudes to one in common Maxwell units and take zero initial electric field. Then

$$
 \mathcal B=\cos(2\eta)(K_++K_-),\qquad
 \mathcal E=\sin(2\eta)(K_+-K_-).
$$

The curl identities give $\mathcal E'=\operatorname{curl}\mathcal B$ and $\mathcal B'=-\operatorname{curl}\mathcal E$. The [coordinate test](../tests/test_systems_hopf_radiation.py) also checks both Maxwell equations and covariant conservation of the field stress for arbitrary positive scale factor. Primes denote conformal time derivatives.

Put $c_4=\cos(4\eta)$ and $s_4=\sin(4\eta)$. The energy density $\rho=(|E|^2+|B|^2)/2$ and Poynting vector $S=E\times B$ obey

$$
 R^4\rho=1+D c_4,\qquad R^4 S=s_4 K_+\times K_-,\qquad
 R^8(\rho^2-|S|^2)=(D+c_4)^2.
$$

For $0<\eta<\pi/4$ the flux points out of every regular torus, and at $D=-c_4$ the energy flux reaches the local null limit. Here $E\cdot B=0$ everywhere, but the field is null only where its two magnitudes agree and the energy density is nonzero.

The proper spatial pressures are $P_r=\rho$, $R^4 P_\alpha=-D-c_4$, $R^4 P_\beta=D+c_4$. The spatial trace equals $\rho$. Momentum density is $S$. These spatially varying sources require a corresponding metric response or additional compensating matter if gravity is solved. Adding this field directly to a homogeneous zero-momentum solution would omit a constraint.

## How much energy crosses a moving cut?

For $D>d(\eta)$ the physical stored energy $U$ and signed outward Poynting power $P$ are

$$
 U=\frac{\pi^2}{R}\left(1-d+\tfrac12(1-d^2)c_4\right),\qquad
 P=\frac{2\pi^2}{R^2}(1-d^2)s_4 .
$$

The surface area is $2\pi^2R^2\sqrt{1-d^2}$ and its peculiar normal speed is $v=-d'/(2\sqrt{1-d^2})$. Use a timelike cut, $|v|<1$. The outward power relative to the boundary integrates $S_r-v\rho$, measured per comoving observer time. The storage identity is

$$
 \dot U+H U=-P-\frac{\pi^2}{R^2}\,d'(1+d c_4),\qquad H=\dot R/R .
$$

This includes expansion work from the spatial stress trace. Boundary sweep and field transport can point in opposite directions. The cut is an accounting surface. Its motion and location are not a derivation of BHSM's material enclosure.

For a fixed $d$, integrating $R P\,dt$ gives $\pi^2(1-d^2)[c_4(\eta_i)-c_4(\eta_f)]/2$. This equals the decrease of $RU$. At $R=1$ and $d=0$, the following energies and powers are divided by $\pi^2$.

| Conformal time | Magnetic storage | Electric storage | Total inside | Outward power |
|---|---:|---:|---:|---:|
| $0$ | $3/2$ | $0$ | $3/2$ | $0$ |
| $\pi/8$ | $3/4$ | $1/4$ | $1$ | $2$ |
| $\pi/4$ | $0$ | $1/2$ | $1/2$ | $0$ |

Of the original $3/2$ inside, $1/2$ remains as electric storage and $1$ has crossed the cut. Adding the transmitted energy again would violate the balance. Total energy over the complete unit sphere remains $2$. The signed transfer through $\eta=\pi/2$ vanishes because the flow returns. The exact solution exhibits local radiation transport on a closed space. It supplies no irreversible loss or measured luminosity.

Run `python -B -m pytest -q tests/test_systems_hopf_radiation.py`.
