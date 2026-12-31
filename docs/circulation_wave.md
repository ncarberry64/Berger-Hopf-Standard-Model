# Can displacement current take over the holding field?

[Circulation study](BHSM_CIRCULATION.md) · [Earlier rotating pair](mixed_induction.md) · [Optical chart](binding_contact.md) · [Calculation](../src/bhsm/systems/circulation_wave.py) · [Independent tests](../tests/test_systems_circulation_wave.py)

**A rotating electromagnetic wave can carry the contact strength forward with the moving particle as its only transverse source after launch.** The child produces a current along the direction the field transports momentum. That current produces a small additional magnetic component. The large rotating field has to be present initially. Its pressure and momentum still need a parent response.

This tests the conformal optical geometry of the previous study with zero shift, the same prescribed return charge $g$ and its longitudinal flow. The source of that geometry remains open. The transverse launch differs substantially from the [previous small disturbance](binding_feedback.md). The earlier charge estimate does not transfer to this launch. All calculations below use positive elapsed conformal time and the same dimensionless charge-weighted potentials. The local spatial frame describes the surrounding differential.

## What any current history can do

Project onto the complete invariant triplet of curl $+2$ using unit-normalized Haar measure. The three coefficients of the vector potential form $a$ and $p=a'$. Put $\lambda=1/(32\pi^2)$ as in the [contact calculation](binding_contact.md). Even with other modes present, Maxwell projection gives

$$
 a''+4a=\lambda J,\qquad E_0=-p,\quad B_0=2a,\qquad
 U_0=\frac{|p|^2+4|a|^2}{2\lambda},\quad U_0'=p\cdot J .
$$

$J$ is the projected signed current, including the child. In this frame a causal current carried by total absolute charge $Q$ obeys $|J|\le Q$ by integration. This bound also follows from the Dirac velocity matrices. For a conservative capacity test allow $Q=2$, even though a specified compensation flow may not use all this transverse capacity. Put $r=3/2$ for the earlier spatial zero and $\epsilon=\lambda Q/4$.

* **Release from rest.** For $a(0)=re_1$, $p(0)=0$, the signed component along $e_1$ satisfies $a_1(t)\le (r-\epsilon)\cos 2t+\epsilon$ for $0\le t\le\pi/2$, by positivity of the sine kernel. It must reach zero by $t=\tfrac12\arccos[-\epsilon/(r-\epsilon)]\simeq0.78593$. A constant maximal projected drive realizes this upper envelope. This bounds one signed component, independently of how the charges move.
* **Keep the magnitude instead.** If $|a|\ge r$ over any interval of length $\pi/2$, take its midpoint and call the data there $a,p$. The forward history at offsets $|s|\le\pi/4$ differs from $a\cos2s+(p/2)\sin2s$ by at most $\epsilon(1-\cos2s)$ in norm, by integration from the midpoint to the specified sample. Some offset in this interval cancels the free expression's component along $a$. At that offset $|p_\perp|/2\ge r-\epsilon$. Thus the field angular contribution $|a\times p|/\lambda$ is at least $2r(r-\epsilon)/\lambda=1419.72$ at the midpoint. Here the angular convention is that of the [earlier rotating pair](mixed_induction.md). The projected wave alone has momentum magnitude $2|a\times p|/\lambda$ and pressure $U_0\ge 2|a\times p|/\lambda$ along that direction. These statements concern a contribution, without assuming the other fields have zero momentum. With $|a|=r$ constant, direct differentiation also forces $|p|/r\ge\sqrt{4-\lambda Q/r}=1.99894$.
* **Start with less field.** For a desired orientation $n$ let $c=P_{n^\perp}p+2n\times a$. Then $c'=2n\times c+\lambda P_{n^\perp}J$. The free part preserves length. A circular launch of radius $r$ has $|c|=4r$, whereas $|c(0)|\le2\sqrt{\lambda U_0(0)}$. Even a coherent resonant drive must supply at least $(4r-2\sqrt{\lambda U_0(0)})/\lambda$ of integrated projected current magnitude. Starting at the [earlier field energy](../artifacts/systems/mixed_flow.json) of 1.998424, capacity two would require at least **146.79 intervals of length $2\pi$**. This is an impulse bound, with no promise of available energy or maintained phase. The earlier pair is used only for an energy comparison.

The oscillator can therefore exchange the large steady current requirement for a large electrical launch and a large momentum flux. Rotating a weak field also costs less, as in the saved mixed-flow solution.

## Prepare a rotating launch and let the child drive it

Use $e_1=-K_3$, $e_2=K_1$, $n=e_1\times e_2=-K_2$. Retain the previous longitudinal electric field and its prescribed return transport. **Remove the external transverse holding current altogether.** Start with $a=re_1$, $p=2re_2$ and the previous positive mass spinor with spin along $e_1$. All remaining transverse modes and their velocities start at zero and respond to the child. The projected Maxwell equation now has $|J|\le1$.

For an explicit reference first use the source-free field $a_c=r(e_1\cos2t+e_2\sin2t)$ and omit the mass and longitudinal potential. Work in the same signed convention $T(3/2-\boldsymbol\sigma\cdot a_c)$ on the homogeneous spinor. In the frame rotating with $\exp(-it\sigma_n)$, each $T=\eta=\pm1$ component evolves with constant Hamiltonian $\eta r(1-\sigma_1)-\sigma_n$. Here the spin axes are $e_1,e_2,n$. The mass-positive launch gives the two components equal weight. Their spin vectors rotate about $(-\eta r,0,-1)$ with rate $2L$, $L=\sqrt{1+r^2}$. Their transverse spin components agree. Their opposite axial components add in the **charge current** because its velocity contains $T$. Consequently

$$
 J_c=\frac{r}{L^2}(1-\cos2Lt)n,\qquad
 P_c=1-\frac{\sin^2(Lt)}{L^2}.
$$

$P_c$ is the weight with spin along the moving potential. This is weaker than membership in the instantaneous occupied rest ray. At $t_*=\pi/\sqrt{13}$ it equals $9/13$ and the axial current is $12/13$. The leading current is perpendicular to both $a_c$ and $p_c$ and does no work on the primary rotating motion. The first retarded response is $x n$ with

$$
 x(t)=\frac{\lambda r}{4L^2}
 \left[1-\cos 2t+\frac{\cos 2Lt-\cos 2t}{r^2}\right].
$$

It solves $x''+4x=\lambda n\cdot J_c$ with zero initial data. Its first sign and its sign at $2\pi$ differ.

## Bound the live current and all induced modes

Use the actual evolving triplet $a(t)$ to propagate a homogeneous massless reference $\chi_a$ with this same launch. Compare the full spinor $\psi$ to $\chi_a$ by reusing the [five-variable induced-field estimate](binding_feedback.md#forward-comparison). The longitudinal compensator gives the background potential $-\mu N$ up to a time phase. The remaining scalar inverse uses $|\psi|^2-1$. For the other transverse modes project away both gradients and the invariant triplet. The homogeneous reference current has zero projection there. Both projections commute with the component Laplacian, so the previous product, commutator and wave estimates hold for $\psi-\chi_a$. The spatially homogeneous $a(t)$ cancels from the difference estimate. Its own ordinary differential equation stays bounded since $|J|\le1$. The same local iteration and continuation apply.

The only altered source is $\mu N(M-I)\chi_a$ instead of an incident small wave acting on the reference. The [specified lapse](binding_contact.md#a-regular-forward-example) satisfies $\|N\|_2\le1$ throughout. Indeed increasing the inner edge $b$ decreases the quintic weight at fixed $y$ and therefore decreases $N$ relative to launch. At launch $\int N^3=1$. Hence the new source in $D'$ is bounded by $2\mu<0.000892$, and in $Y'$ by $2(\mu+0.046)<0.093$ using the saved Laplacian bound. All other terms in the [comparison rates](../src/bhsm/systems/binding_feedback.py) are unchanged. Integer ceilings over 4,096 steps up to 6.284 use the box $(3,0.1,0.01,0.001,0.2)$ in order $(Y,h,D,f,j)$. The resulting upper bound $D$ on $\|\psi-\chi_a\|_2$ is below 0.000780 through $t_*$ and 0.00582 through $2\pi$.

Comparison to the circular spinor $\chi_c$ now uses
$\|\chi_a-\chi_c\|_2\le\int_0^t|a-a_c|\,ds$. At the first current maximum of the reference, the direct wave estimate $|a-a_c|\le\lambda(1-\cos2t)/4$ suffices. The state error is then below 0.00109. The projected current error is at most twice that norm. For aligned weight, unit spinors give a probability error at most the norm difference for a fixed projector. Changing its axis costs at most $|a-a_c|/r$.

For the full interval $[0,T_f]$, $T_f=2\pi$, let $d_*=\sup\|\psi-\chi_c\|_2$. Duhamel's formula for the current difference gives $|a-a_c-xn|\le\lambda t d_*$. From the explicit $x$ above,

$$
 d_*\le D+\frac{\lambda rT_f}{4L^2}(1+2/r^2)+\frac{\lambda T_f^2}{2}d_* .
$$

This yields $d_*<0.01084$. Therefore

| Quantity | Live bound |
|---|---:|
| Child current along $n$ at $t_*$ | 0.92091 to 0.92524 |
| Spin weight along actual triplet at $t_*$ | 0.69060 to 0.69401 |
| $n\cdot a$ at $t_*$ | above 0.0002902 |
| $n\cdot a$ at $2\pi$ | below −0.0000748 |
| Charge contrast between return tubes throughout | above 0.93168 |

The last line uses $0.9375-D$ because $\chi_a$ has uniform optical density and the same normalized spinor estimate as in the previous comparison. This remains an extended region occupying 46.49% of the initial proper volume. It is possible to keep a large charge reading even while departing strongly from the spin alignment of the old rest state. The nonzero final axial potential excludes exact return at the prescribed period.

## Pressure and directional balance

The error in $(2a,p)$ relative to the free circular field is bounded by

$$
 w=\sqrt{(\lambda/r)^2+\left[\lambda r(1+(1+L)/r^2)/(2L^2)\right]^2}
      +2\lambda T_f d_* < 0.00311 .
$$

The first term bounds $(2x,x')$. The sine and cosine kernels for the residual current together have unit norm. In the reference wave, energy and momentum along $n$ both equal $9/\lambda=2842.446$, and the optical field stress is $(9/\lambda)nn^\top$. Each directional stress is a quadratic form with coefficient norm $1/(2\lambda)$ on $(2a,p)$, and the same holds for each momentum component. Their change is at most $w(2\sqrt{18}+w)/(2\lambda)$. Mean cross terms with the other fields vanish since those have zero mean components in the invariant frame. Their stress magnitude is bounded by their energy, at most $[(0.00499+f'/\sqrt3+f)^2+f^2]/(2\lambda)$ by the same scalar and transverse estimates. Altogether the optical field pressure and momentum along $n$ each remain **above 2,838.28**. These integrated optical quantities differ from local proper pressure and from the total including matter.

The electric projection along the free rotating electric direction stays above $3-w-0.00499-C(\sqrt{4/3}\,h'+j)>2.8$ with $C=\pi/\sqrt6$. The integrated electric curl pairing stays above $2(3-w)^2-2fj>17.9$ since the extra transverse electric field has norm at most $f$, its curl norm at most $2j$, and gradients do not contribute. This retains a net handed electric response. It does not select the child's intrinsic twist.

This construction replaces an imposed transverse current by a **prepared wave** and the live current of the child. The wave's large directed stress must still be matched, its initial energy must come from somewhere, and the prescribed geometry and longitudinal return still have the [known source problem](binding_contact.md#hindsight-from-the-gravity-equation). No autonomous formation, net momentum cancellation or permanent localized state follows.
