# Does the joint balance restore itself?

[Overview](BHSM_JOINT_EQUILIBRIUM.md) · [Background](equilibrium_junction.md) · [Bend](../src/bhsm/systems/equilibrium_bend.py) · [Size](../src/bhsm/systems/equilibrium_scale.py) · [Checks](../tests/test_systems_equilibrium_bend.py) · [Values](../artifacts/systems/joint_equilibrium.json)

The [independent angular pressure check](formation_jump.md) excludes these particular scalar size modes when the additional gravity equation is imposed. The [directional release](formation_release.md) tests which initial changes excite the local bending response.

**The same six positive populations that supply equilibrium admit a growing change of parent scale in the scalar model.** At setting 4 both populations also admit an oscillating bend that separates the charge zero from the mechanical contact. The size and bend tests answer different questions. Expansion of the entire parent by itself would tell us little about local binding.

## Vary a surface that already carries stress

Retain the [stationary conventions](equilibrium_junction.md) and [scalar action](selection_joint.md#gravitational-equations-and-constraints). Write $q$ for the normal coordinate displacement, $u=\delta S$, $h=\delta F$ for Eulerian fields, all with time dependence $\exp(zt)$. Growing modes have $\mathrm{Re}\,z>0$. Hold $\tau$ and $\ell$ fixed. The continuous scale variation **on** the moving surface is $U=u_\pm+q S_x^\pm$. Varying the matching equations at the moving location gives

$$
 [u]=wq/(2s),\qquad [u_x]=-wU/s^2,\qquad [h]=[h_x]=0 .
$$

Here regular $S_{xx}$ agrees on the two sides. In particular $[u_x]$ comes from varying $-\tau S^2/2$. Keeping $w$ fixed during the motion would give the wrong sign.

For the harmonic $\exp(i\phi)$ the mean normal force equation, with $\delta P$ the change in the ray pressure difference at fixed position, is

$$
 w\left[(z^2-2+3S_{xx}/s)q+3\{u_x\}/s+\{h_x\}\right]
 +2wq+\delta P=0 .
$$

The two terms $\mp2wq$ are curvature and sampling of the resting pressure. The mean derivative follows by varying the two one-sided actions with a common surface value. Equivalently the difference of squared derivatives is twice the jump times the mean. The charged and electromagnetic bulk has no extra localized traction.

Use a test displacement $p$, scale $v$ with $V=v_\pm+pS_x^\pm$ and lapse $g$. Integrate the two regular bulk equations by parts separately. For example the normal derivative of the scale gives $-6[v u_x]=-6V[u_x]+6p[S_x]\{u_x\}$ since $\{S_x\}=0$. The second term cancels the mean derivative in the surface equation. The lapse derivative gives the corresponding cancellation. Using the stationary trace to simplify the mixed term yields the weak form

$$
 \begin{aligned}
 &\left\langle-6\nabla v\cdot\nabla u-(6-12\ell S^2+6z^2)vu
          +B(u,g)+B(v,h)\right\rangle\\
 &\quad +6wVU/s^2+w(z^2+3S_{xx}/s)pq,\\
 & B(u,g)=-2S\nabla u\cdot\nabla g+4u\nabla S\cdot\nabla g .
 \end{aligned}
$$

Surface terms use unit mean angular normalization. Add the pressure response to the $p$ equation and the bulk path density to $g$. For the signed charged pair, Gauss response and both Maxwell polarizations add the [reciprocal response](encapsulation_contact.md#let-the-charge-field-scale-and-lapse-respond) $\gamma V_c^T(iz-A)^{-1}G_X^{-1}V_c$. Use the actual piecewise profiles in the mass vertices. In this complex convention the angular test uses the opposite harmonic and the remaining matrix is symmetric under transpose.

A common rotation of the whole stationary solution mixes the two complex coordinates. Transport the surface, fields and **both** path populations by the same isometry. The induced normal displacement is proportional to $\cos(\phi\pm\psi)$, with area coefficient $2(1^2+1^2)-4=0$. The rotated scale at fixed coordinates has $u=-qS_x$ and $U=0$. Its mean derivative cancels $S_{xx}q$ and the rotated pressure gives $\delta P=-q[\partial_x P_r]$. Thus the normal force vanishes, as required by the [rotation check](encapsulation_rotation.md). A single-angle bend has a different area coefficient.

## Return the same paths that held up the resting state

Use $I_e$ on side $e=\pm1$, including its gravitational factor. Set $Z_e=4I_e+XI_{e,X}+YI_{e,Y}$, $J_e=I_{e,X}$, $C_e=zZ_e+iJ_e$. In the first angular sector write the lapse as $H^T h$ with unit harmonics of degrees $1,3,\ldots,2N+1$. The [passing solution](encapsulation_contact.md#include-the-returning-paths-in-the-geometry-equation) for a given direction is $-Z_e H^Th+C_e R^T h$, with $R=\int_0^\infty e^{-zt}H(-t)\,dt$ extended along the great circle.

At a surface crossing let $\nu>0$ be the absolute radial velocity and $R_e$ the integral for a direction departing into side $e$. For the [flight time and angular advance](forward_tube.md#how-motion-and-tilt-alter-the-returning-pressure) define $r_e=\exp(-zT_e-i\theta_e)$. The outgoing correction after all earlier returns is

$$
 B_e=C_e\frac{2e\nu q+(R_{-e}-R_e)^Th}{1-r_e}.
$$

Both integrals in this difference use the source coefficients of side $e$. The other sign on $R$ reverses the normal velocity. It does not import a population through the contact. With $H_0$ evaluated at departure and hemisphere measure $d\sigma=d\Omega_v/(4\pi)$,

$$
 \delta P=\sum_e\int_+ e\nu^2
 \left[(-2Z_e H_0+C_e(R_-+R_+))^Th+(1+r_e)B_e\right]d\sigma .
$$

For density, integrate the free response over each half with its own weights. If $H(t)=\sum_k H_k e^{ikt}$ along a path based at each volume point, the contribution is

$$
 \sum_{e,k}\int_{\text{side }e}
 \overline{H(0)}H_k^T\frac{kZ_e-J_e}{iz-k}\,h\,dV\,d\sigma .
$$

Here the direction integral covers the full sky. Add $\sum_e\int_+\nu(R_{-e}-r_eR_e)B_e\,d\sigma$ from the actual returning segments. For unequal populations the free pressure terms must be kept. Computing the pressure and density rows independently checks reciprocity. No external impulse train or timing was prescribed.

## Why the parent scale grows

In the symmetric sector set $q=0$. The reflected halves have equal pressure by symmetry. Take $u=S^2$ times even Legendre profiles in $2y-1$, including a constant. This satisfies the linear slope jump exactly. Keep even nonconstant lapse profiles, fix the mean time coordinate, and check the omitted constant lapse constraint. Project out the constant Gauss source at fixed total charge. In the path calculation the angular derivative term vanishes and only even orbital frequencies occur. A direct integral over time since reflection checks the return formula independently.

A useful test direction is $u_0=S^2$. It changes the volume and obeys $B(S^2,g)=0$ **pointwise** for every lapse. Its inertia is $D=6\langle S^4\rangle$. Its static diagonal entry is

$$
 K=-24\langle S^2|\nabla S|^2\rangle-6\langle S^4\rangle+
 12\ell\langle S^6\rangle+6ws^2 .
$$

Multiply the stationary bulk trace by $S^3$ and integrate, retaining the jump. This gives

$$
 6\langle S^4\rangle+18\langle S^2|\nabla S|^2\rangle
 -4\ell\langle S^6\rangle=\gamma\mu\langle mS^3\rangle+3ws^2 .
$$

Eliminating the surface strength gives a direct check on the sign,

$$
 K=D+12\langle S^2|\nabla S|^2\rangle+4\ell\langle S^6\rangle
       -2\gamma\mu\langle mS^3\rangle .
$$

At both settings $\ell>0$ and the magnitude of the last term is below $1.3\times10^{-10}$. The projected equation is $Dz^2=K+\mathcal F(z)$ when the coefficient of $u_0$ is one. $\mathcal F$ contains the other profiles and the induced charged response. The path density acts indirectly through the other geometry equations. The positive diagonal alone cannot prove growth in a constrained system.

Solve the remaining rows at each trial rate and find the real zero of the remaining equation in $[0.55,2]$. Check **all** rows at the root. Define parent size by $V_{\rm proper}^{1/3}$, with fractional change $b=\langle S^2u\rangle/\langle S^3\rangle$, and contact change by $c=u(1/2)/s$.

| Setting | Trials | $K$ | $D$ | $\sqrt{K/D}$ | Coupled rate | $c/b$ |
|---:|:---|---:|---:|---:|---:|---:|
| 4 | 3, 4 | 10.947198 | 6.003346 | 1.35037624 | 1.35037473 | 1.01795 |
| 16 | 1 through 4 | 11.723518 | 6.000222 | 1.39780091 | 1.39780082 | 1.00465 |

At these growing roots $\mathcal F/K$ is about $-2.25\times10^{-6}$ and $-1.34\times10^{-7}$ respectively. This is a comparison **at each root**, without an assumption that the response stays this small at other frequencies. Refining from two to four nonconstant profiles and raising charge, Maxwell and integration orders changes the rates by less than $2\times10^{-10}$. The linear doubling times are 0.5133 and 0.4959 optical units. Most of this motion is shared expansion or contraction. The fractional change of contact size relative to parent size is $c-b$.

## Separate a real bend from a coordinate change

For $f=\sqrt{2y}\,e^{i\phi}$ a coordinate change with spatial vector $\nabla f$ and time shift $zf$ gives the null direction

$$
 q=1,\qquad u=(-S+2(1-y)S_y)f,\qquad h=(1+z^2)f .
$$

Use this piecewise scale response with its degree-one projection $\Pi f$ removed as the displacement profile. Fix the total scale dipole $u_1=0$. Keep the degree-one lapse constraint and check the omitted scale equation. A circle in the other angular direction has fractional circumference change $q+U/s$, which vanishes for the coordinate direction. The null residual and the omitted equation are below $2\times10^{-12}$ at the finest orders.

The zero of signed density moves by $q_\rho=\delta\rho(1/2)/g_\rho$ with $g_\rho=\partial_y\rho_0(1/2)$. A time tilt also changes the measured density by $-J^\phi\partial_\phi(zf)$ because the resting current is nonzero. Here $J^\phi$ denotes the charged coordinate current, distinct from the path derivative $J_e$. The relative displacement in the fixed dipole frame can therefore be evaluated in any representative of this residual coordinate family as

$$
 d=q_\rho-q+\frac{izJ^\phi}{g_\rho}\frac{u_1}{\Pi}.
$$

With $g_\rho=3.75196733$ and $J^\phi=0.37527720$, the correction cancels the apparent separation on the pure coordinate mode to within $10^{-12}$. For the actual solutions $u_1=0$. The fixed-frame proper separation at first order is $Rs\,d$ times the infinitesimal mode amplitude. The angular integral of the charge variation vanishes and the boundary term multiplies the stationary density zero.

At setting 4, solve the complex remaining force equation near $0.15+0.7i$, with unit $q$ in this frame. The initial guess locates a root. Its frequency and growth are solved together.

| Trial | $z$ | Doubling time | $q_\rho$ | $\lvert d\rvert$ | $\lvert q+U/s\rvert$ |
|---:|:---|---:|:---|---:|---:|
| 3 | $0.16021+0.69797i$ | 4.326 | $-0.3168+0.1919i$ | 1.331 | 1.001 |
| 4 | $0.13136+0.72700i$ | 5.277 | $-0.3771+0.2162i$ | 1.394 | 0.992 |

At the crest of an outward bend the charge zero moves inward. A shift of longitude supplies the other real phase. Interchanging the two axes, reversing passage and exchanging the opposed columns maps the two populations into each other, giving the paired bend with the same growth. These are infinitesimal coefficients. No evolved particle trajectory or lifetime is inferred.

Use two, four and six profiles above degree one. At four profiles, raising spin and Maxwell orders from (15, 38) to (19, 45) and surface and bulk quadratures from (40, 19) to (52, 22) changes growth by less than $7\times10^{-8}$. Increasing the profile count from four to six changes growth by less than 0.0006 and the complex separation by less than 0.002. No complete spectrum was searched. The local bend question at 16 remains open.

These are finite linear projections with scalar gravity. They omit independent gravitational shift and tensor dynamics, possible transmission, preparation of the populations and nonlinear evolution. One growing mode suffices to fail restoration against arbitrary small perturbations in the tested system. It does not imply dissociation of a physical electron. The [smooth charge marker](equilibrium_marker.md) tests the alternative with no mechanical contact.
