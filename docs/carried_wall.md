# Applying the enclosure weight to a wall spinor

**Weighting the state before computing its current changes the launch of the field.** For the trial here, the frozen field starts with finite acceleration and quadratic energy. The extra weight also takes the spinor out of the original normal ground state. This gives a way to test the proposed preparation and a specific equation it still has to satisfy.

[Calculation](../src/bhsm/systems/carried_wall.py) · [Independent checks](../tests/test_systems_carried_wall.py) · [Unweighted mode and coordinates](wall_measure.md)

## What BHSM supplies

The [AE3 enclosure](../theory/ae3_reciprocal_join_localization_enclosure.md) defines the restriction $P_D=\mathbf 1_{\{\sigma<0\}}$ and the smooth multiplication $L_\sigma=\Lambda=1-4\sigma^2$. The [AE4 state map](../theory/ae4_current_c2_physical_enclosure_state_integration.md) applies $P_D L_\sigma$ to an incoming state after the family projector and reset lift. The [transport contract](../src/bhsm/interface/ae4_current_c2_physical_enclosure_state_integration.py) preserves the family label. It gives no wave function for the incident radial state. Nor does it specify that the enclosed state must be conditioned to unit probability.

Take the [earlier normal mode](BHSM_FOUNDATIONAL_DIRAC_SPIN_GLUE_V14_45.md) as a test input. Use $x\in[0,\pi/2]$ for angular depth from the median, $\rho=\pi/2-x$ from the pole and $R$ for radial scale. On the retained identity half the quantities are

$$
 P(x)=\frac{2(1-\sin x)}{\pi-2},\qquad
 \sigma=-\frac{2x+\sin 2x}{2\pi},\qquad
 \Lambda=1-4\sigma^2,\qquad Z_j=\int_0^{\pi/2}P\Lambda^j\,dx .
$$

On a unit symmetric input with equal probability in the two halves, the literal restriction keeps only the negative side with squared norm $Z_2/2$. Extending it by zero leaves a jump at a nonzero one-sided trace. That extension alone does not satisfy the old smooth parent spin glue. For the reflected calculation, supply the corresponding positive-side companion, with the same weight, matched spin trace and equal probability. This choice changes the domain of the test. The two halves together have squared norm $Z_2$. Normalize once, so each final half carries $1/2$. The resulting folded charge and angular-current densities are

$$
 u_*=\Lambda u_0/\sqrt{Z_2},\qquad
 P_*=\frac{P\Lambda^2}{Z_2},\qquad b_*=\frac{P_*}{\cos x}.
$$

The square follows from the two spinor factors of a current. The single-power control $P\Lambda/Z_1$ would correspond to an amplitude multiplied by $\sqrt\Lambda$ or a separate insertion in the bilinear. Neither follows from this transport. Multiplication on the state does not authorize another copy of the gauge action. Its existing kinetic weight $\Lambda$ remains in the field equation. The distributed comparison cannot be added as a second particle on top of the [intrinsic AE3.1 fields](../theory/ae31_c2_intrinsic_m4_lepton_action.md).

## Tests of the projected state

The moments $G_j=\int b_*(x)\cos^{2j}x\,dx$ enter the response to smooth angular potentials. Relevant dimensionless values are

| Quantity | Value |
|---|---:|
| $Z_2$ | 0.596879636100618 |
| $Z_1$ | 0.718828848912511 |
| $G_0$ | 1.051124022439979 |
| $G_1$ | 0.956211885788884 |
| Single-power control $\int P\Lambda\sec x/Z_1$ | 1.082090958089848 |
| Original mode $\int P\sec x$ | 1.214351158235489 |

The relative spatial multiplier still exceeds one. Its variance under $P_*$ is $0.00714537$, strictly positive. Multiplication by $\sec x$ therefore still couples to other normal directions. The signed reflected density $P_*(|z|)/2$ is continuous with derivative jump $-2/[(\pi-2)Z_2]$ at $z=0$, since $\Lambda(0)=1$ and $\Lambda'(0)=0$. Reflection of this carrier leaves the cusp.

The old normal equation is $A_\eta u_0=0$ with $A_\eta=\partial_s+\tfrac12\partial_s\log J-\partial_s\log\sin f_\eta$. On either open half $A_\eta u_*=(\partial_s\Lambda)u_0/\sqrt{Z_2}$. Thus

$$
 |\langle u_0,u_*\rangle|^2=\frac{Z_1^2}{Z_2}\simeq0.865694,\qquad
 R^2\|A_\eta u_*\|^2=\frac{1}{Z_2}\int P(\Lambda')^2dx
 \simeq(1.069823)^2 .
$$

This residual uses the two matched half profiles and their ordinary first derivatives. It excludes identifying the multiplied input as the old stationary mode. Stable transport under the full normal Hamiltonian still requires its return into all excited components. The action does not select the reflected input merely because the final measure is integrable.

## What changes at the pole

Write $c=8/(3\pi)$ and $d=1/(\pi-2)$. Since $P\sim d\rho^2$ and $\Lambda\sim c\rho^3$, the two new powers are $P_*\sim dc^2\rho^8/Z_2$ and $b_*\sim dc^2\rho^7/Z_2$. The [gauge form tests](wall_measure.md#a-finite-form-source-with-singular-acceleration) now give an integrable acceleration norm. The unsupported single-power control also passes that test with $P\Lambda/Z_1=O(\rho^5)$. Endpoint finiteness alone cannot choose between them.

This change of trial would even multiply the [rejected EC integrand](../theory/ae32_c2_einstein_cartan_lr_action.md#endpoint-domain-no-go) by $\Lambda^4/Z_2^2$, changing its power from $-2$ to $10$. The historical rejection still applies to its original stationary zero mode. No replacement stationary spinor or Einstein–Cartan solution has been established here.

## A test of field growth at formation

Use the frozen step problem of the [wall calculation](wall_measure.md) with $b_*$ in place of $b$. Write $p_g=\Lambda\cos x$, $q_g=4\Lambda/\cos x$ and $L a=p_g^{-1}[-(p_g a')'+q_g a]$ with reflection Neumann condition at $x=0$ and finite-energy closure at the pole. The equation is

$$
 a_{tt}+La=(F/Z_0)r,\qquad
 r=\frac{b_*}{p_g}=\frac{2\Lambda}{Z_2(\pi-2)(1+\sin x)} .
$$

Here $t$ is conformal elapsed time, $F$ the signed constant load and $Z_0$ the combined positive inertia factor. Take empty field data. The acceleration profile $r$ vanishes cubically at the pole. It belongs to the kinetic and form spaces, with

$$
 K=\int p_g r^2\,dx\simeq2.24496151762550,\qquad
 Q=\int (p_g r'^2+q_g r^2)\,dx\simeq15.0492712491955.
$$

For an effective connection $\int b_* a\,dx/G_0$ the corresponding gain is $K/G_0^2\simeq2.03189367156832$. At the median $r'(0)=-r(0)\ne0$, so the acceleration misses the operator boundary condition. This does not violate the weak equation for $a$. It affects the first nonanalytic term in its energy. For positive time, using the even continuation of the constant-load response to display the regularity,

$$
 \mathcal E(t)=\frac{F^2}{Z_0}
 \left[\frac{K t^2}{2}-\frac{Q t^4}{24}
 +\frac{r'(0)^2 |t|^5}{120}+O(|t|^{11/2})\right].
$$

To derive the expansion put $G_t=L^{-1}(1-\cos(t\sqrt L))$. After removing $F^2/Z_0$ the energy is $E=\langle r,G_t r\rangle_{p_g}$. Spectral differentiation gives $E''(0)=K$ and $E^{(4)}(0)=-Q$. Integration by parts in the energy form gives $Lr=h-r'(0)\delta_0$, where $\delta_0$ denotes boundary evaluation and $h$ is the ordinary interior expression. Near the pole $h=O(\rho)$ so $h\in L^2(p_g\,dx)$. Consequently

$$
 E^{(4)}(t)-E^{(4)}(0)=\langle Lr,G_t Lr\rangle.
$$

The $h$ term is $O(t^2)$ by the scalar cosine bound. The boundary term uses $\langle\delta_0,G_t\delta_0\rangle=|t|+O(|t|^3)$, the [unit Neumann step trace](parent_launch.md) for $p_g(0)=1$ and $p_g'(0)=0$. This identity computes the effect of differentiating the cusp. It introduces no physical boundary load. Positivity of $G_t$ bounds the mixed term by $O(|t|^{3/2})$. Four integrations yield the result. The tests independently check the sign and factor $1/120$ with a flat half-line wave.

The calculation fixes the incoming state, material and metric during a frozen response. A moving profile, other initial fields and normal-mode evolution need their own variational calculation.
