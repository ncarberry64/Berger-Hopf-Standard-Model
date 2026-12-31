# Can the angular geometry transmit the missing pressure?

[Redistribution](BHSM_REDISTRIBUTION.md) · [Previous pressure test](cycle_transfer.md) · [Calculation](../src/bhsm/systems/redistribution_geometry.py) · [Independent checks](../tests/test_systems_redistribution_geometry.py)

**The pressure depends on how the angular radius varies with depth.** Two cap geometries can give the same effective angular ruler and the same normal cost, yet require different derivatives of the energy to keep the stress bounded. In the common angular deformation tested below, supplying the missing cycle pressure with the two saved terms alone would require the median angular radius to fall below **69.7% of the radial scale** somewhere along the path. A separate test bounds how much unequal angular stress would be needed to do the job through shear.

## Keep the energy and momentum equations together

Use the [folded Ward equations](normal_balance.md) with zero shift. Write $u$ for coordinate time, $y$ for depth, $L$ for lapse, $B$ for radial length per depth and $r e^{-S/3},r e^{-S/3},r e^{2S/3}$ for the three angular lengths. All four functions may vary with time and depth. The spatial volume factor is $\mu=4\pi^2 B r^3$ for the two equal caps. Use integrated energy $\epsilon=-\mu T^u{}_u$, momentum $M=L\mu T^u{}_y$, radial pressure $p$ and single transverse and axial pressures $P_t,P_l$, the last three including $\mu$. Define
$$
 \Theta=2P_t+P_l,\qquad \Delta=\tfrac23(P_l-P_t),\qquad
 C_i=p\,\partial_i\log B+\Theta\,\partial_i\log r+\Delta\,\partial_i S.
$$
For the total symmetric stress, with no external source, the mixed divergence gives
$$
 \partial_u(L\epsilon)+\partial_y(L^2 M/B^2)=\epsilon\,\partial_u L-L C_u,
 \qquad
 \partial_u M+\partial_y(Lp)=-\epsilon\,\partial_y L+L C_y .
$$
In particular a lapse increasing toward the pole opposes outward acceleration for positive energy. The lapse enters both the transported flux and the force.

Take vanishing endpoint energy flux, zero pole traction and returning momentum and lapse-weighted energy. Multiplying the second equation by $y$ and integrating both equations over depth and a cycle gives
$$
 \oint du\int (L C_u-\epsilon\,\partial_u L)\,dy=0,\qquad
 \oint du\int [Lp+y(L C_y-\epsilon\,\partial_y L)]\,dy=0 .
$$
The median traction term has zero lever arm. Interior faces cancel after rejoining, including the sweeping contributions of a moving cut. Time-dependent shear has both a force $\Delta S_y$ and a work term $\Delta S_u$. Meeting the second integral alone leaves the first to check.

## Change the load and the tip derivative together

Use the [fixed identity material](cycle_width.md) with $-0.2\le a\le0$, probability $P_a$ pushed by $\tan y=e^a\tan x$, $F=(2y+\sin 2y)/\pi$ and $\tau=F'$. Keep the probability per label $P_a/\tau$ fixed during a material variation. Put
$$
 r=R(u)\cos y\,e^{h(y,u)},\quad
 l=\tan y-h_y,\quad \zeta_h=\int P_a\sec y\,e^{-h}dy,\quad
 \beta_h=P_a\sec y\,e^{-h}/\zeta_h .
$$
Here $h$ is smooth and even at the median and vanishes quadratically at the pole. In the numerical comparisons $B=R$, $L=1$. Continue the saved inverse angular length and assume the [normal cost](flow_normal.md) $N$ in half-density variables is unaffected by the angular probe. The latter is a conditional extension off the round geometry. Other explicit angular terms in the normal operator would change the test.

Let $\Pi>0$ be the integrated angular trace, $\Theta=\Pi\beta_h$. At fixed canonical data let $\chi$ be the normal energy derivative. The angular coefficient of the probability variation is $\Pi\sec y\,e^{-h}/\zeta_h$ up to a spatial constant. Differentiating in depth gives the factor $l$. Thus the [label adjoint](material_reaction.md) has leading coefficient proportional to
$$
 \Pi A_h+\chi J,\qquad
 A_h=\int\beta_h (F/\tau)l\,dy,\qquad
 J=\int F(P_a/\tau)(-G_a''/G_a)'\,dy,\qquad G_a=\sqrt{P_a}.
$$
As in the saved comparison require bounded stress with the remaining explicit terms regular. Then $X_h=\chi/\Pi=-A_h/J$. The normalized label pressure still integrates to zero. Grant the same explicit inverse-square radial scaling of the entire cost, giving $\int p\,dy=2N\Pi X_h$. Define $K=-2N/J$ and
$$
 {\cal D}_h=\int \beta_h l\,[y-K F/\tau]\,dy .
$$
For zero shear the remaining cycle condition is $\oint\Pi {\cal D}_h\,du=0$. This compares angular thrust against the **updated** pressure. Retaining the round $X$ would give a different condition.

For a more general history the exact amount to find can be read off from the same moment. Use $\delta\Theta=\Theta-\Pi\beta_h$ and $\delta P=\int p\,dy-2N\Pi X_h$ relative to this comparison. Then
$$
 \oint\Pi{\cal D}_h\,du=\oint du\left\{\delta P+\int
 \left[-yl\,\delta\Theta+(L-1)(p-yl\Theta)
 +yL(p\,\partial_y\log B+\Delta S_y-\epsilon\,\partial_y\log L)\right]dy\right\}.
$$
Changes of label, normal operator or lapse-dependent energy belong in these differences where applicable. This subtraction makes no assumption that a nonuniform radial metric preserves the identity profile.

## How much deformation would suffice for the integrated moment?

Use the [saved angular probe](parent_work.md) $h=q\cos^2 y$ with $q\le1/2$ and $S=0$. Write $t=\cos^2 y$ and $f_q(t)=e^{-qt}(1+2qt)$. The unnormalized deficit is
$$
 D(a,q)=\zeta_h{\cal D}_h=
 \int P_a\sec y\tan y\,[y-K F/\tau] f_q(t)\,dy .
$$
For each width the bracket changes from positive to negative exactly once. Indeed $0<K<1$ and $F/(y\tau)=(\sec^2 y+\tan y/y)/2$ increases from one to infinity. The round integral is positive by the [cycle bound](cycle_transfer.md). Consequently multiplying its integrand by any positive increasing function of $t$ preserves positivity, by comparing to that function at the sign change. This applies to $f_q$ for $0\le q\le1/2$ and to $\partial_q f_q=t(1-2qt)e^{-qt}$ in the interior for every $q\le0$. In particular $D$ increases strictly in $q$ on the negative half-line.

| Log width | Bracket for $q$ with zero deficit |
|---|---|
| $0$ | $(-0.524898,-0.524897)$ |
| $-0.2$ | $(-0.361298,-0.361297)$ |

At release the first zero even requires reversing the angular slope near the median, since $l=\tan y(1+2qt)$. Throughout the second bracket $\partial_a D>0.004$ on the full width interval. Thus the second zero gives the least contraction that can produce a nonpositive deficit at any allowed width. Positive trace and returning momentum require $q<-0.361297$ somewhere, hence $r(0,u)/R(u)<0.697$. The result concerns a necessary excursion. It gives no dynamics for $q$.

In the [homogeneous angular projection](BHSM_CYCLE.md#can-changing-width-alone-move-the-field-far-enough), the round $\beta_0$ mean of $t$ exceeds $0.893$ at every width. Jensen's inequality at that excursion gives $\zeta_h/\zeta_0(a)>e^{0.361297(0.893)}>1.3807$, where subscript zero means $h=0$. With round release, $\zeta_0(0)/\zeta_0(a)<1.022$ and relative parent-radius excursion at most $1/128$, the effective radius $R/\zeta_h$ is then below $0.746$ times its launch value. For fixed local mass this term alone shifts the dimensionless mass by more than $0.00011$. Other terms could compensate it. The [rank test](cycle_rank.md) needs the full operator budget and has a specific time interval. No protection of winding follows from this excursion.

## What could shear supply instead?

Set $h=0$, $S=s(u)t$ and retain the round $\Theta$, $X$ and integrated radial pressure. If shear is the only remaining term in the moment, it must contribute through $-2s\Delta\, y\sin y\cos y$. A bound $-s\Delta/\Theta\le m$ throughout would leave at least
$$
 \frac{\Pi}{\zeta_0}\left[D(a,0)-2m\int P_a\sec y\tan y\, y t\,dy\right]
$$
unpaid at each time. For $m=0.0261984$ the bracket is positive at $a=-0.2$ and has derivative above $0.01$ throughout. Therefore $-s\Delta/\Theta>0.0261984$ somewhere is necessary under these restrictions. Shear with isotropic stress pays nothing. The angular response of a physical sheared parent could also change the trace and the normal variation.

## Can a single energy depending only on the two saved readings cover the change?

At a round slice let $c=\langle t\rangle/\langle t^2\rangle$ with averages in $\beta_0$. Take $\delta h=t-ct^2$. This smooth direction preserves $\zeta$ and $N$ to first order. It is tangent to an exact constant-$\zeta$ path by the implicit function theorem since varying the coefficient of $t^2$ has nonzero derivative. Yet
$$
 \delta X=\frac{3c\langle(F/\tau)\tan y\,t^2\rangle-
                       \langle(F/\tau)\tan y\,t\rangle}{J}<-0.014 .
$$
This follows by varying both $e^{-h}$ and $l$ in $A_h$. At release $c\simeq1.09606060$ and $\delta X\simeq-0.02377378$. A differentiable ratio $H_N/H_{\log\zeta}$ of a smooth energy depending only on those two readings at fixed other data cannot have that derivative. Requiring tip regularity in an open set of these angular geometries therefore needs additional geometric information or a change in the assumptions. A single constrained trajectory need not explore this independent direction.

## Verification

The [calculation](../src/bhsm/systems/redistribution_geometry.py) reuses the pole-regular integrands for $J$, $J'$, $N$, angular thrust and label variation. It covers 48 closed cells in log width by ball integration at 112-bit precision. In original depth coordinates $\partial_a t=-2t(1-t)$. The derivative of the unweighted thrust integrand equals itself times $2-t$ plus the saved width integrand, using $\partial_a y=\sin y\cos y$. The angular weights are differentiated before integration. The [tests](../tests/test_systems_redistribution_geometry.py) instead vary inverse angular length on a destination grid, differentiate the pushed half-density directly, check both metric divergence signs and repeat the fixed-ruler variation. No coupling, empirical fit or parent history was selected.
