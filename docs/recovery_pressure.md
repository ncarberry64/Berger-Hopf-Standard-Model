# Can the same material response hold the width and regularize the poles?

[Recovery](BHSM_RECOVERY.md) · [Material variation](material_reaction.md) · [Normal form](flow_normal.md) · [Calculation](../src/bhsm/systems/recovery_pressure.py) · [Tests](../tests/test_systems_recovery_pressure.py)

**For the retained profile, one dependence on the squared normal cost cannot simultaneously hold the width fixed and cancel the leading pole pressure.** The gap persists for any positive angular pressure. This test concerns the folded material model. The four-dimensional launch solution does not supply its missing normal law.

## Use one normalized profile

Let $x$ be the depth from median to pole, $c=\cos x$, $s=\sin x$ in this note only. Keep the identity material, $\tau=4c^2/\pi$, $F=(2x+\sin 2x)/\pi$, $\Lambda=1-F^2$, $g=15\Lambda^2/8$ and $P=\tau g=G^2$ with $G=\sqrt{15/(2\pi)}\,c\Lambda$. The inverse angular ruler is proportional to $\zeta=\int P/c$. Hold the complete angular canonical data fixed, including the electric field energy once. Let $\Pi$ be its integrated angular pressure trace. Test the hypothesis that every extra profile force comes through the saved normal form $N=\int |G'|^2-1/4$. Allow its energy derivative $\chi=\partial H/\partial N$ to depend on the state. No value is assumed.

At fixed geometry, for admissible probability variations,
$$
 \delta H=\int(\Pi\sec x/\zeta+\chi V)\,\delta P,\qquad
 V=-G''/G=1+\frac{32c^4/\pi^2-32Fsc/\pi}{\Lambda}.
$$
The additive normalization constant drops out. Under a material-label variation $\delta P=(g\,\delta F)'$. The prefactor $g$ vanishes to order six at the pole, so the $V$ term has no endpoint contribution even though $V$ itself is singular.

## First test the pole

The [normalized material adjoint](material_reaction.md) gives a leading pressure coefficient $-4(\Pi A+\chi J)/\pi$ multiplying squared pole distance. A regular local stress per depth starts at cubic order. This comparison assumes any other explicit metric terms are regular there. The two moments are
$$
 A=\int Fg(\sec x)'/\zeta=\frac{10(2205\pi^2-21632)}{43264-3675\pi^2},
 \qquad J=\int Fg V'=-\frac{25(120\pi^2-539)}{24\pi^4}.
$$
To evaluate $A$, integrate by parts to get $-\int (g+Fg_F)\tau/c$ before dividing by $\zeta$. For $J$ write $V=1+D/\Lambda$, then $gV'=15(\Lambda D'+2F\tau D)/8$. Both integrands are polynomials in $x,\cos x,\sin x$. The tests perturb the bulk cumulative label by $\delta F=-F$ and differentiate the normalized half-density directly. Pole regularity requires $\chi/\Pi=-A/J=0.02703546407\ldots$.

## Now test the width

The regular pushforward $\tan x_\epsilon=e^\epsilon\tan x$ has derivative
$$
 \partial_\epsilon H=\Pi B+\chi D_N,\quad
 B=\frac{\int P s^2/c}{\zeta}=\frac{2547456-229075\pi^2}{385(43264-3675\pi^2)},\qquad
 D_N=-\frac{75}{2\pi^2}+\frac{1463}{96\pi^4}.
$$
Here $D_N$ is the [saved broadening derivative](flow_normal.md). Width stationarity would require $\chi/\Pi=-B/D_N=0.02921682077\ldots$. Rational bounds using $3.1415926<\pi<3.1415927$ put the two ratios respectively in $(0.02703,0.02704)$ and $(0.02921,0.02922)$.

Choosing the tip condition leaves a positive width derivative of $0.00794689\Pi$. Under the additional common angular projection of the [round neutral load](recovery_scalar.md), that is about $0.06359/R_0$. Conversely holding the width still leaves a pole moment of $-0.0150540\Pi$. Adding a second copy of the same normal form or making its coefficient state dependent does not change these two local derivative tests. A dynamic width, another normal variation or different material transport could change them. Any broader solution must account for the residual force and the work it does without counting the intrinsic fields again.
