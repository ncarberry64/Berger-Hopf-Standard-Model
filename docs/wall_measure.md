# Where a distributed wall spinor puts its charge and current

**An earlier two-sided Dirac theory supplies a normalized distribution across the cap. Its current samples a different radial weight from its charge.** On the frozen round cap, coupling the current to an initially empty field gives finite energy with a nonzero initial growth rate. That energy starts near the collapsed orbit, even though the potential at the median starts quadratically.

[Calculation](../src/bhsm/systems/wall_measure.py) · [Independent wave and normalization checks](../tests/test_systems_wall_measure.py) · [Earlier concentrated-source calculation](retarded_caps.md)

## Which state is being tested?

The [v14.45 effective collar action, sections 1–3](BHSM_FOUNDATIONAL_DIRAC_SPIN_GLUE_V14_45.md) adopts two orientations and one global spin bundle. Its normal equation and normalized solution are

$$
 A_\eta=\partial_s+\tfrac12\partial_s\log J-\partial_s\log\sin f_\eta,
 \qquad u_0=\mathcal N J^{-1/2}\sin f_\eta,\qquad
 A_\eta u_0=0,\qquad \int J|u_0|^2\,ds=1 .
$$

The [collar probability](BHSM_AETHER_ETA_WALL_MATERIAL_RESPONSE_V15_26.md) is therefore proportional to $\sin^2 f_\eta\,ds$. The Jacobian cancels exactly in this pairing. The [diagonal quotient](BHSM_AETHER_DIAGONAL_SP1_M4_ATTACHMENT_V15_50.md) gives the two spatial four-balls and their three-sphere interface. On the [retained round half](../theory/ae32_c2_einstein_cartan_lr_action.md#endpoint-domain-no-go), use $f_\eta=\chi$, $0\le\chi\le\pi/4$, $\rho=2\chi$, $ds=R\,d\rho$, $J=\sin^3\rho$. Only the geometry and mode enter here. The same record rejects the separate Einstein–Cartan elimination at the pole.

In the [intrinsic AE3.1 action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) the charged leptons and Higgs live on $M_4$. The [parent bundle](BHSM_AETHER_M5_M4_GAUGE_HIGGS_OWNERSHIP_V15_60.md) lacks a Higgs doublet. Unit overlap between two identical normal profiles fixes the coefficient of a shared tangential operator. It leaves the variation against a depth-dependent field to be calculated. The following test evaluates the older distributed fermion realization separately. Identifying it with the intrinsic particle, projecting the Higgs interaction and preserving the coupled constraints require additional justification. Adding both realizations as independent sources would count the particle twice.

## Two measures and a seam

Measure angular depth from the median by $x=\pi/2-\rho$. Normalize one occupied degree of freedom in total and assume equal reflected probabilities. Because $\int_0^{\pi/4}\sin^2\chi\,d\chi=(\pi-2)/8$, the sum of both probability densities at each depth and the corresponding angular current weight are

$$
 P(x)=\frac{2(1-\sin x)}{\pi-2},\qquad
 b(x)=\frac{P(x)}{\cos x}=\frac{2\cos x}{(\pi-2)(1+\sin x)}.
$$

Each side has half these weights. A temporal potential pairs with $P$. An angular covector pairs with $b$ after extracting the inverse wall radius. This follows from the [spatial Dirac multiplier](BHSM_AETHER_RESET_HESSIAN_MATTER_CONES_V15_93.md) $(N/N_b)(R/r)$ at equal lapse, zero shift and $r=R\cos x$. Neither the archived cycle averages nor an independent cone rescaling enter. For instance an angular amplitude $\cos^2 x$ has unit boundary value and weighted reading $\int b\cos^2 x\,dx=1/(\pi-2)$.

The [AE3 material constraint](../theory/ae3_reciprocal_join_localization_enclosure.md) instead integrates $\sin^2 f\cos^2 f\,ds$. Its cumulative coordinate $\sigma$, the gauge weight $\Lambda=1-4\sigma^2$ and the probability $P$ have separate variational roles. Under a change of the normal metric $ds=C_\chi d\chi$ and profile at fixed endpoints, the normalized probability varies as

$$
 \delta P=P(g-\langle g\rangle_P),\qquad
 g=\delta\log C_\chi+2\cot f_\eta\,\delta f_\eta .
$$

A change of the averaged spatial multiplier $m$ includes $\langle\delta m\rangle_P+\operatorname{Cov}_P(m,g)$. Moving endpoints need their own terms.

For signed angular position $z$ through the median the even extension has density $P(|z|)/2$. It is continuous, but its derivative jumps by $-2/(\pi-2)$. The spatial weight has the same cusp. This produces no point mass in the load or jump in normal field momentum. It does prevent identifying this trial with a globally smooth probability. The reflected amplitude has a finite derivative jump there as well. Extending $\sin^2\chi$ all the way to the opposite pole without reflection would give a nonzero endpoint density and a divergent integral against $1/\sin(2\chi)$.

## A test of the single normal mode

On the frozen cap let $m=\sec x$. Direct integration gives

$$
 \langle m\rangle_P=\frac{2\log 2}{\pi-2}\simeq1.21435,\quad
 \langle m^2\rangle_P=\frac{2}{\pi-2},\quad
 \|(1-|u_0\rangle\langle u_0|)m u_0\|^2
 =\langle m^2\rangle_P-\langle m\rangle_P^2\simeq0.27729.
$$

These are finite since $P$ vanishes quadratically at the pole. The third moment diverges logarithmically. The positive variance proves that multiplication by the spatial factor leaves the one-mode subspace. For a free angular eigenvalue $3/(2R)$ the squared norm of this omitted Hamiltonian component is the variance times $9/(4R^2)$. This applies when the normal block annihilates the initial profile and the remaining terms preserve it. A computation retaining just that profile is a projection. Additional normal dynamics can affect the returned current and stress.

## A finite form source with singular acceleration

Use conformal time $\tau$ with $dt=R\,d\tau$ on a **fixed** round metric. For a single reflected coexact direction take the [frozen gauge form](../theory/ae3_c2_photon_symbol_audit.md), write $p_g=\Lambda\sin\rho$, $q_g=4p_g/\sin^2\rho$, and suppress the argument change $x=\pi/2-\rho$. The combined kinetic density is $Z_0 p_g$, $Z_0>0$. In the [cap conventions](retarded_caps.md) $Z_0=4\pi^2 z_i R K_{F5}$ for one direction. Prescribe a constant signed step load $F b$ for $\tau>0$,

$$
 Z_0[p_g a_{\tau\tau}-(p_g a_\rho)_\rho+q_g a]=F b,\qquad
 \mathcal E=\frac{Z_0}{2}\int_0^{\pi/2}
 [p_g(a_\tau^2+a_\rho^2)+q_g a^2]\,d\rho .
$$

For a proper matter energy variation $D\int b\,\delta a\,d\rho$ the force convention is $F=-R D$. Use empty data, the finite-energy closure at the pole and reflection Neumann condition at the median. The normal flux there vanishes. Symmetry between the sides is a hypothesis. A separately concentrated Higgs or other source could change the boundary condition.

Set $c=8/(3\pi)$ and $d=1/(\pi-2)$. At the pole $\Lambda=4\delta(1-\delta)$ with $\delta=(\rho-\sin(2\rho)/2)/\pi$. Thus

$$
 p_g\sim c\rho^4,\qquad q_g\sim4c\rho^2,\qquad b\sim d\rho.
$$

The finite integral $\int b^2/q_g$ bounds the source paired with any finite-energy field by Cauchy–Schwarz. But $\int b^2/p_g$ diverges. Empty data give no acceleration in the kinetic Hilbert space for nonzero $F$. Even the static particular solution behaves as $Fd/(6Z_0 c\rho)$, obtained by applying the leading radial operator to $1/\rho$. It has finite form energy and a singular potential. Demanding a bounded classical solution would eliminate this static response.

More generally, for $P\sim C\rho^\alpha$ with $C>0$ the load belongs to the form dual exactly when $\alpha>3/2$. The preceding upper bound proves sufficiency. A test bump supported at radii from $\epsilon$ to $2\epsilon$ has form norm proportional to $\epsilon^{3/2}$ and source pairing proportional to $\epsilon^\alpha$. At equality, summing disjoint normalized bumps gives linear growth of the pairing and square-root growth of the norm. Acceleration requires $\alpha>5/2$ by direct integration. These thresholds assume pure powers.

## The first energy deposited near the pole

For the frozen step problem above the leading result is

$$
 \boxed{\mathcal E(\tau)=\frac{F^2}{Z_0}
 \frac{3\pi^3}{128(\pi-2)^2}\,\tau+O(\tau^{3/2}) .}
$$

The dimensionless factor is about $0.55762030$. Electric energy and the sum of radial and angular potential energies each have half the leading slope. Proper energy per proper time has an additional factor $1/R^2$. The weak work identity is $\mathcal E=F\int b\,a\,d\rho$, as follows first for bounded spectral truncations and then by continuity of the form pairing. The right derivative of this integrated work does not require a pointwise velocity at the pole. Near the median all coefficients are regular. Even reflection of the Lipschitz source gives $a(\tau,\pi/2)=F b(0)\tau^2/(2Z_0)+O(\tau^3)$ by integrating over the local wave triangle. Thus a quadratic trace can coexist with linear growth of total energy.

### Matching the earlier force convention

The [normal projection](../src/bhsm/systems/volume_source.py) uses $w_{\rm eff}=\int b\,a\,d\rho/I$ with $I=2\log2/(\pi-2)$. Thus a derivative $D_i$ with respect to this effective connection gives $F_i=-R D_i/I$. For a fixed initial intrinsic radius $r$, the frozen parent has $R=Ir$. Keeping $D_i$ and the initial $K_{F5}$ the same as in the concentrated test gives the ratio of initial proper energy slopes

$$
 \frac{3\pi^3}{128(\pi-2)^2 I^3}\simeq 0.311391 .
$$

Two inverse powers come from the normalized current and one from the parent inertia. This comparison freezes all projected coefficients at launch. Every fixed regular finite radial trial space with positive mass matrix and empty initial data has finite acceleration and quadratic initial field energy. Its initial slope is zero. Pointwise convergence of field energies at positive times alone could therefore miss the continuum derivative.

### Derivation

Put $v=\sqrt{p_g}\,a$. The transformed spatial operator on $L^2(d\rho)$ is

$$
 H=-\partial_\rho^2+\frac{4}{\sin^2\rho}
 +\frac{(\sqrt{p_g})''}{\sqrt{p_g}}
 =-\partial_\rho^2+\frac6{\rho^2}+V,\qquad V=O(1).
$$

Here $p_g=c\rho^4(1+O(\rho^2))$ with a smooth expansion, $p_g'(\pi/2)=0$ and $b/\sqrt{p_g}=d/(\sqrt c\,\rho)+O(\rho)$. Integration by parts identifies the energy forms first away from the pole and then by closure.

Consider the half-line operator $H_2=-\partial_\rho^2+6/\rho^2$ with its positive form closure, zero initial data and unit source $1/\rho$. The unitary transform kernel is $\sqrt{2/\pi}\,k\rho\, j_2(k\rho)$, with $j_2$ the spherical Bessel function. To see its normalization, apply the unitary three-dimensional Fourier transform to $v(\rho)Y_2(\omega)/\rho$ for a normalized degree-two spherical harmonic. The angular integral follows by differentiating $\int_{S^2}e^{-i u\omega_3}d\omega=4\pi\sin(u)/u$ twice for the harmonic proportional to $3\omega_3^2-1$. Removing the radial measure and the common sign yields the stated kernel and eigenvalue $k^2$.

The transformed force is the constant $B=\sqrt{2/\pi}\int_0^\infty j_2(u)du=\sqrt{2/\pi}\,\pi/4$, since $2j_2=j_0-3j_1'$ and $j_0=\sin u/u$. Cutting off the radial integral at both ends gives bounded partial integrals converging in the weighted norm with measure $dk/(1+k^2)$. This justifies the transform for a form source. The wave amplitude is $B(1-\cos(k\tau))/k^2$. Integrating its energy gives

$$
 B^2\int_0^\infty\frac{1-\cos(k\tau)}{k^2}\,dk
 =\frac{\pi^2}{16}\tau .
$$

The kinetic part alone integrates to $\pi^2\tau/32$.

To return to the cap, multiply this half-line wave by a smooth cutoff equal to one near the pole and zero near the median. The omitted half-line tail has an $L^2$ source away from the pole, including the first-order cutoff commutator. Its energy norm is $O(\tau)$ by the forced wave estimate. The commutator is bounded because the original wave has gradient norm $O(\sqrt\tau)$ and displacement norm $O(\tau^{3/2})$. On the cap the difference from the scaled cutoff wave also has bounded $L^2$ forcing, from the regular load remainder, the commutator and $Vv$. The same estimate follows by integrating the homogeneous wave evolution of each forcing increment. The change to either quadratic energy is $O(\tau^{3/2})$ by Cauchy–Schwarz. Multiplying the half-line coefficient by $Z_0(Fd/(Z_0\sqrt c))^2$ proves the result. This argument also localizes the leading energy to any fixed neighborhood of the pole.

### Independent check in physical coordinates

The unit half-line wave is $\tau f(y)$ for $y=\rho/\tau$, where

$$
 f(y)=\frac{y-(1-y^2)\operatorname{atanh}(\min(y,1/y))}{4y^2},
 \quad f(0)=0,\quad f(1)=1/4 .
$$

Direct substitution gives $(y^2-1)f''+6f/y^2=1/y$. The continuous front has a logarithmic slope with $(y^2-1)f'\to0$ from both sides, so it adds no distributional load. The endpoint behaviors $f\sim y/6$ and $f\sim1/(2y)$ at zero and infinity give finite energy tending to zero at launch. For $0<y<1$,

$$
 f(y)=\sum_{j=1,3,5,\ldots}\frac{y^j}{2j(j+2)},\qquad
 f(1/y)=y/2-y^2 f(y).
$$

The work integral divided by time is $\int_0^\infty f(y)dy/y=1/2+\sum_{j\ {\rm odd}>0}1/[j^2(j+2)^2]=\pi^2/16$ by partial fractions. The tests also integrate the kinetic and potential parts separately. These results concern a frozen, abrupt, prescribed load. They do not select a physical preparation, a regular classical field at the collapsed orbit or the stress of a self-consistent parent solution.
