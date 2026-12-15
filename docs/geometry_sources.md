# How a spatially varying electron source can bend the electric field

[Surface picture](BHSM_SURFACE_AND_BUBBLE.md) · [Electron test](BHSM_ELECTRON.md) · [Calculation](../src/bhsm/systems/geometry_sources.py) · [Independent tests](../tests/test_systems_geometry_sources.py)

**The saved electron and its compensating deficit occupy the same spatial profile.** That choice hides the local charge separation and momentum that could bend the electric field. A second preparation, with the same total charge and the same direct current as its uniform counterpart, exhibits a magnetic response proportional to the electric energy. The calculation isolates the part due to the metric shift on a round spatial slice. It tests an initial response and a separate stationary comparison. Observers normal to the time slices measure the fields throughout.

## Read the old sources without changing the state

Use the polarized positive spatial Killing mode from [current](slice_current.md), [stress](slice_stress.md) and [matched subtraction](paired_source.md). Write $K$ for its unit positive-curl axis and $R$ for the round radius. Keep charge $q=-1$ in structural units. Integrating axial momentum against the rotation generator $RK$ gives the following initial inventory.

| Change | Electric charge | Hopf rotation | Current along $K$ |
|---|---:|---:|---:|
| Occupied positive leg | −1 | 1 | $-z$ |
| Removed complementary leg | 1 | −1 | $-z$ |
| Sum | 0 | 0 | $-2z$ |

The spin term in the single leg's spinorial Lie derivative contributes half the generator. Assigning $1/2$ as the mechanical momentum of the pair would miss the orbital term and the subtraction. Both charge density and momentum density cancel pointwise at launch. The saved electron current is about $-1.99999991$. Its direct transverse field can be nonzero even without an electrostatic field.

In the [static relative equilibrium](electron_equilibrium.md), $J_Q=-R(D_3+D_Y)$ follows from the two projected gauge derivatives. The [mechanical momentum](round_stress.md) of the pair is $-(w-b)z/(2R)\simeq-5.77345\times10^{-7}$. The shared neutral scalar contributes the opposite amount because its internal angular momentum is $-z$. Their combined axial momentum vanishes. Their integrated axial pressure minus transverse pressure is still about $-0.00715136$. It follows from $z(w+3b)/(2R)+(w-b)(D_3-z/(2R))$. Pressure can drive a change of shape even when directed energy flux vanishes.

The [three-family distributed record](../src/bhsm/systems/distributed_fields.py) stores twice the weak charge under **charge** and the projected axial matter momentum under **momentum**. Its final values of order $10^{-27}$ and $10^{-37}$ measure constraint residuals. The electric energy there belongs to evolving transverse fields. Those entries supply neither a local electrostatic charge profile nor a spatially resolved shift source on the parent.

## Change just the relative profile in a local comparison

Keep the [round spatial coordinates](hopf_radiation.md) and the [local electromagnetic comparison](coupled.md) separate from the higher-dimensional parent. Take

$$
 d\ell^2=R^2(dr^2+a\,d\alpha^2+b\,d\beta^2),\quad
 D=\cos 2r,\quad a=(1+D)/2,\quad b=(1-D)/2,\quad W=1-D^2.
$$

Here $0\le r\le\pi/2$, $K=(\partial_\alpha-\partial_\beta)/R$, $\operatorname{curl}K=2K/R$ and $V=2\pi^2R^3$. Angularly invariant functions average as $\langle f\rangle=\tfrac12\int_{-1}^1 f\,dD$.

On this slice multiply the common spatial spinor by $\sqrt{f_\pm}$, with $f_\pm=1\pm d(D)/2$, $\langle d\rangle=0$, $|d|<2$. Choose opposite chiral Bloch vectors $\pm(x,y,z)$ and a common spin orientation $s=\pm1$ along $K$. The resulting Cauchy spinors have norm one and remain orthogonal by chirality-space orthogonality. They contain additional spatial harmonics. The two occupations in the subtraction are individually positive. The difference is a signed source.

The charge and direct spatial current are

$$
 \rho=q d/V,\qquad J=2s q z K/V .
$$

The uniform and varying preparations have identical $J$. It is divergence free and tangent to the density surfaces. The packet can have $z=0$ with no initial spatial current, for example $x=1,y=0$. This is an initial condition with a spin direction, without a claim of a stationary rest eigenstate.

Let $Z>0$ multiply the Maxwell energy. Start with the regular electrostatic solution and the direct magnetic field of this current,

$$
 A(D)=\int_{-1}^D d(v)\,dv,\quad E^D=\frac{q A}{ZV},\quad B=B_0K,\quad
 B_0=\frac{s q z R}{ZV},\qquad \mathcal A=\frac{RB_0}{2}K .
$$

Here $A$ is a cumulative charge weight and $\mathcal A$ is the vector potential. These solve $Z\operatorname{div} E=\rho$ and $Z\operatorname{curl}B=J$ on the round slice. The coordinate volume density is constant in $D$, and $A(\pm1)=0$ makes $E$ regular.

## Which part of the momentum actually bends the metric?

For these Cauchy data the total momentum entering the linearized shift constraint is

$$
 j=\frac{s}{V}\left(\frac{d}{R}K+\frac14\nabla d\times K\right)
       -\frac{q d}V\mathcal A+Z E\times B_0K .
$$

This is the symmetric Dirac tensor plus field momentum in this local comparison. The real amplitude derivative cancels from the spatial bidirectional derivative. In the time derivative, inserting the Dirac equation gives $i(\partial_j f)[\alpha^j,\alpha^i]/8$ in the spin expectation. This yields the displayed spin gradient. Covariant derivatives in the two symmetric terms each give half of the mechanical correction $-q f\mathcal A$. This computation uses the unperturbed spinors. Corrections to $j$ proportional to the induced shift would enter its constraint at higher order.

Use unit lapse and the convention $ds^2=-dt^2+g_{ij}(dx^i+N^i dt)(dx^j+N^j dt)$. In a stationary metric test with fixed round spatial metric, allow a divergence-free angular shift $N=(\kappa s/V)(u\partial_\alpha+v\partial_\beta)$. The Einstein momentum constraint here is $\nabla_j\nabla^{(i}N^{j)}=\kappa j^i$. Set $h=qB_0R^2/(2s)=q^2 z/(4\pi^2 Z)$.

With primes denoting $D$ derivatives, the angular equations are

$$
 \frac{2}{1+D}\big[W(1+D)u'\big]'=(1-h)d-bd'-hA/(1+D),
 \qquad
 \frac{2}{1-D}\big[W(1-D)v'\big]'=-(1-h)d-ad'-hA/(1-D).
$$

The last term in each equation is the Poynting momentum. Both equations integrate exactly,

$$
 u'=\frac{A-Wd/2-h(1+D)A}{2W(1+D)},\qquad
 v'=\frac{-A-Wd/2+h(1-D)A}{2W(1-D)} .
$$

Regularity fixes the integration constants in the fluxes. Smooth $d$ makes the numerators vanish to the required orders at both axes. Thus both angular momentum constraints are compatible even for $\langle Dd\rangle\ne0$. Dropping the spin gradient or field momentum can spoil that result. The other Killing directions integrate to zero by angular symmetry. Additive constants in $u,v$ represent rigid rotations. For $d=D$ one obtains $u'=-(1-h)/4=-v'$, a genuine spatial variation. The [tests](../tests/test_systems_geometry_sources.py) check the normal projection of the four-dimensional Ricci tensor directly.

## Two magnetic readings

In this stationary geometry, to first order in $N$ the Maxwell equations at fixed spatial metric give

$$
 \partial_t E=\operatorname{curl}B-J/Z-[E,N],\qquad
 \partial_t B=-\operatorname{curl}(E+N\times B).
$$

The bracket is $[E,N]=E^D\partial_DN$ here at the initial slice. The coordinate current is $J-\rho N$. This subtraction and $\operatorname{div}E=\rho/Z$ remove the term $N\operatorname{div}E$ from $\operatorname{curl}(N\times E)$. Holding the coordinate current fixed would be another experiment.

**Initial response.** Since $N\times B_0K$ is radial and curl free, the chosen fields give

$$
 \dot B(0)=0,\quad \dot E(0)=-[E,N],\qquad \ddot B(0)=\operatorname{curl}[E,N].
$$

This uses only the current at that instant. **Stationary comparison.** Holding the normal-observer current fixed gives $\operatorname{curl}\delta B=[E,N]$ for the shift contribution. The remaining electric equation is compatible at this order since $N\times B_0K$ has zero curl. A static field calculation alone cannot establish a stationary spinor.

The same identity controls both. Using $a u'-b v'=(1-h)A/(2W)$ and $|E|^2=R^2(E^D)^2/(4W)$,

$$
 K\cdot[E,N]=\frac{2s\kappa Z(1-h)}{qR}|E|^2,\qquad
 \boxed{\ \frac{R^2}{4}\langle K\cdot\ddot B(0)\rangle
       =\langle K\cdot\delta B\rangle
       =\frac{s\kappa Z(1-h)}q\langle |E|^2\rangle\ } .
$$

The projection uses integration by parts for curl on the closed slice. A rigid change of angular coordinates contributes zero. Reversing the spin or charge reverses the magnetic sign. Exchanging the two spatial profiles while keeping the spin and occupation convention fixed reverses both $E$ and $N$, preserving this magnetic contribution.

For $d=D$, $q=-1$, $s=1$, $z=0$, the direct field vanishes. The magnetic acceleration along $K$ is $-\kappa/(6 Z V^2)$ and the stationary comparison gives $-\kappa R^2/(24 Z V^2)$. The same tests give zero for the coincident profiles $d=0$.

For nonzero $z$, the ratio of the stationary projected correction to the direct amplitude is

$$
 \frac{\kappa R(1-h)}{4z V}\left\langle\frac{A^2}{1-D^2}\right\rangle .
$$

Expand $d$ in Legendre polynomials. The constant coefficient vanishes, and the operator $-[(1-D^2)\partial_D]'$ has eigenvalues $n(n+1)$. The quadratic form of its inverse equals the average in this formula by one integration by parts. It is bounded by $\langle d^2\rangle/2\le2$. For $d=D$ the average is $1/6$. Borrowing only the old launch controls $R\simeq0.994917$, $z\simeq0.999999956$, $Z=16$, $\kappa=8$ gives a first-order ratio of about $0.01703$ for this profile. This number is a diagnostic of the isolated shift term. Neither convergence at that coupling nor the profile of a physical electron follows.

The new calculation solves Gauss and the vector momentum constraint at the indicated order, with a Maxwell response. A fully evolving metric can also change the lapse, spatial geometry and observer fields. The Hamiltonian and pressure equations, full weak and scalar sources, a persistent localized bubble, normal parent matching and magnetic form factor remain open. A projection on the lowest Hopf mode cannot be substituted for a laboratory dipole moment.
