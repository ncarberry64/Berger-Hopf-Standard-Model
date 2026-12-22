# What is the smallest three-dimensional electromagnetic excitation?

[Calculation](../src/bhsm/systems/surface_minimum.py) · [Independent checks](../tests/test_systems_surface_minimum.py) · [Saved gauge form](../theory/ae3_c2_coexact_gauge_form_shape.md) · [Magnetic to electric transfer](hopf_radiation.md)

**The lowest free angular frequency is $2/R$ on a round spatial three-sphere of radius $R$. The nonzero classical energy has infimum zero.** Fixing a positive oscillator action gives a sharp positive minimum. Even at that minimum, a standing field and a circulating field have different momenta. A source-free minimum cannot supply the electric charge or rotation sign of a charged lepton.

The calculation uses smooth free Maxwell data on a stationary round spacetime slice with no hole, singular charge or physical boundary. Set $c=1$ and let $Z>0$ be the common field coefficient. [Norman's inherited differential](BHSM_NORMAN_CORE_SURFACE_AMENDMENT_20261022.md) describes organization on the spacetime side. A stationary rotational differential below is one test of that idea. Its rates are variables. The calculation does not move the sphere, a clock or an electromagnetic equation into the core.

## Why the frequency bound holds outside the saved triplet

Let $C=*d$ act on transverse one-forms. Integration by parts makes curl symmetric. For divergence-free $X$ on the round sphere,

$$
 \|CX\|^2 = \|\nabla X\|^2 + 2\|X\|^2/R^2
          = 2\|\nabla_{(i}X_{j)}\|^2 + 4\|X\|^2/R^2 .
$$

The first identity follows by integrating the cross derivative in $|dX|^2$ and commuting derivatives with $\mathrm{Ric}=2g/R^2$. The antisymmetric part of $\nabla X$ has squared norm $\|CX\|^2/2$, giving the second identity. Equality in the lower bound holds exactly for Killing fields. There is no harmonic one-form. The free equations $\dot E=CB,\ \dot B=-CE$ therefore have a lowest nonzero angular frequency $2/R$.

The [existing angular decomposition](BHSM_AETHER_NONABELIAN_COEXACT_VERTEX_V16_03.md) also gives the exact next frequency. In the level $n$ block the unit curl is $2+2S\cdot J$, with spins $1,n/2$. Coupling them gives total spins $n/2+1,n/2,n/2-1$ where allowed. The middle branch is longitudinal. Including the unused spin $n/2$ on the other side, each $m=2,3,\ldots$ has

| Curl | Level | Two spins | Dimension |
|---|---:|---|---:|
| $+m/R$ | $m-2$ | $(m/2,(m-2)/2)$ | $m^2-1$ |
| $-m/R$ | $m$ | $((m-2)/2,m/2)$ | $m^2-1$ |

The [retained three coefficients](../artifacts/action_extension/BHSM_AE3_C2_COEXACT_GAUGE_FORM_SHAPE.json) span the positive $m=2$ modes. The opposite triplet comes from level two. The three components transform into one another under spatial rotations and have equal frequency. Their multiplicity gives no splitting into three charged families.

## Minimum at fixed action or helicity

Use $U=Z(\|E\|^2+\|B\|^2)/2$ and let $U_{m,\pm}$ be the energies in the two curl signs. Write $I_{m,\pm}=R U_{m,\pm}/m$, $I_\pm=\sum_m I_{m,\pm}$ and $I=I_++I_-$. The signed optical helicity in this convention is

$$
 H=\frac Z2\left(\langle E,C^{-1}E\rangle+\langle B,C^{-1}B\rangle\right)=I_+-I_- .
$$

Maxwell's equations cancel the two time derivatives. The magnetic term alone can change in time. Summing the nonnegative modal actions gives

$$
 RU=2I+\delta,\qquad
 \delta=\sum_{m,\pm}(m-2)I_{m,\pm}\ge0,\qquad
 RU\ge2I\ge2|H|,\quad RU_{m>2}\le3\delta .
$$

At fixed $I>0$ exactly the $m=2$ states minimize energy. At fixed nonzero $H$ equality also requires one curl sign. At $H=0$ both signs can cancel. Scaling both fields by any real factor scales $U,I,H$ by its square. A nonzero amplitude floor needs another rule. If ordinary free oscillator quantization is separately assumed, one excess quantum costs $2\hbar/R$ at the lowest frequency. The archived gauge form alone does not establish a normalized physical photon, an action occupation or an electron mass pole.

## A stationary rotational differential

Let $K_\pm=\partial_\alpha\mp\partial_\beta$ be the two Hopf generators of period $2\pi$ in the [same angular coordinates](hopf_radiation.md). Test the conserved energy associated with

$$
 T=\partial_t+(aK_++bK_-)/R,\qquad v=|a|+|b|<1,\qquad
 R U_T=RU-aJ_+-bJ_- .
$$

The maximum spatial speed is $\max(|a+b|,|a-b|)=v$. This is the charge of the Killing generator. A local comoving clock would also require normalization by $\sqrt{-g(T,T)}$.

A simultaneous weight mode has angular dependence with integer weights $p,q$ for the two flows. Its positive-frequency complex oscillator coefficient rotates by the corresponding phase. The canonical generator of a unit phase is $I_m=(|\pi_m|^2+\omega_m^2|q_m|^2)/(2\omega_m)$ in unit kinetic coordinates, so the momenta are $pI_m,qI_m$ with the sign of positive propagation. Equivalently integrate $Z E\times B$ against each Killing generator. From the spin table the weight limits are $(m,m-2)$ for the positive branch and $(m-2,m)$ for the negative branch, in steps of two. Hence

$$
 R U_T\ \ge\ 2(1-|a|)I_+ +2(1-|b|)I_- +(1-v)\delta .
$$

The bound is sharp by populating extreme weights with the matching directions. For fixed $I_+,I_-$ the minimum still occurs at $m=2$. For fixed total $I$ one can choose the more favorable sign. A Hopf flow with $b=0$ then gives $2(1-|a|)I$. A single ordinary rotation $\Omega\partial_\alpha$ uses $a=b=\Omega R/2$ and gives $(2-|\Omega R|)I$. These are conditional energy shifts. A general differential with shear or time dependence requires its own field problem.

## Can the minimum form a local envelope?

For a set occupying volume fraction $f$, let $F$ be its fraction of total energy at one time. Within $m=2$ alone, set $h=H/I$. Then

$$
 |F-f|\le\sqrt{1-h^2}\,f(1-f),\qquad F\le 2f-f^2 .
$$

To prove this, expand each sign in its orthonormal Killing frame with constant electric and magnetic coefficient vectors $e_\pm,b_\pm$. Each individual sign has constant energy density. In the cross terms, the dot product of any two unit fields of opposite sign has the distribution of $D=\cos(2r)$ in the [transfer calculation](hopf_radiation.md). Independent left and right rotations take their axes to the displayed Hopf pair. Since $D$ is uniform on $[-1,1]$, the largest integral on a fraction $f$ in normalized volume is the integral of its top fraction, $f(1-f)$. Apply this bound separately to electric and magnetic cross terms. With $A_\pm^2=|e_\pm|^2+|b_\pm|^2$, their combined relative coefficient is at most $2A_+A_-/(A_+^2+A_-^2)=\sqrt{1-h^2}$. Parallel choices of axes and purely magnetic initial data attain the bound.

One sign alone always gives $F=f$. At $f=1/4$ both signs allow $1/16\le F\le7/16$, with both extremes reached by the saved transfer. Complete confinement requires higher modes. Indeed, let $Y$ be the full pair of fields, supported in the chosen set, and $P$ the orthogonal lowest-mode projector. Then $\|PY\|^2=\langle Y,PY\rangle\le\|Y\|\sqrt{2f-f^2}\|PY\|$. Thus $U_{m>2}/U\ge(1-f)^2$ and $\delta/(RU)\ge(1-f)^2/3$. For one quarter these lower bounds are $9/16$ and $3/16$. This tests instantaneous support. Long-term confinement is a separate requirement.

## The charge and rotation tests

In a positive Killing frame scale the real field amplitudes by $\sqrt{ZVR}$, $V=2\pi^2R^3$. Then $RU=(|e|^2+|b|^2)/2$. The Hopf momenta in the three positive axes are $e\times b$, with zero opposite-sector momentum by orthogonality. The ordinary axial momentum is $J_\alpha=(J_++J_-)/2$.

| Initial $e$ | Initial $b$ | $RU$ | $I=H$ | $J_\alpha$ |
|---|---|---:|---:|---:|
| $(0,0,0)$ | $(1,1,0)$ | $1$ | $1/2$ | $0$ |
| $(1,0,0)$ | $(0,1,0)$ | $1$ | $1/2$ | $1/2$ |

The second field is null and circulates. Its classical angular momentum takes the value one half in the chosen units. Under rotations fixing a point, however, the two spins in each row of the spectrum couple to **integer** spins $1,\ldots,m-1$. A $2\pi$ rotation acts by $+1$ on every such mode and their ordinary tensor products. A fermionic sign requires an additional state or domain structure. The [odd FR sign line](BHSM_WORLDLINE_CLIFFORD_SPIN_LIFT_V14_44.md) concerns a different configuration space and the [global spin lift](BHSM_FOUNDATIONAL_DIRAC_SPIN_GLUE_V14_45.md) assumes a spinor sector. Neither follows from choosing the circulating amplitude.

Gauss's law gives $\int_{\partial D}ZE\cdot n\,dA=0$ for every smooth region of the sourceless slice. With matter on a closed space the total charge must still cancel, while a subregion can carry charge. An individual [charged leg](slice_current.md) has structural charge $-1$. Its [compensated occupation](paired_source.md) can have zero total charge and nonzero current. The free field supplies neither that charged leg nor its compensator. These conclusions leave open a composite involving the inherited state, matter, boundary or parent response. They exclude identifying the lowest free electromagnetic triplet alone with a charged spinor.
