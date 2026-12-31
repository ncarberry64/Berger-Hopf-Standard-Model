# What energy can count as the mass?

[Family study](BHSM_LEPTON_ENVIRONMENT.md) · [Lowest screened mode](hopf_zero.md) · [Shared pressure](sm_surface_response.md) · [Calculation](../src/bhsm/systems/lepton_pressure.py) · [Checks](../tests/test_systems_lepton_pressure.py)

**Letting the same pressure select a different scale for each mode is not enough to get their masses right.** The positive energy of a screened pair and its surroundings brings the two energies closer together in ratio. Subtracting a massless occupied pair changes the direction, but then the tau comparison fails. These are conditional exclusions of particular mass assignments. The [actual parent subtraction](BHSM_ENVIRONMENT.md) requires the response with and without the excitation under matched external conditions.

[The next calculation](BHSM_PARENT_ENERGY.md) evaluates the unoccupied reference, matches entire moving cycles and tests a common signed correction in addition to the tree contribution.

## One screened branch that can be followed at every mass

For an analytic test use the lowest mode of the [single Hopf connection](hopf_zero.md), separately from the winding-five [linked fields](lepton_optical.md). Take one particle and the corresponding reference deficit. Their electric charge cancels and their currents add. Identify the same dilation scale in the optical energy and the flat pressure law as a comparison only. Put $x=mR$, $\kappa=3/2$, $d=1/(4\pi^2 Z)$ with the retained stiffness $Z=16$. Minimize the dimensionless energy over the screened connection $t$,
$$
 H=\min_t\left(2\sqrt{x^2+(\kappa+t)^2}+t^2/d\right).
$$
For $0<d<\kappa$ the minimum lies at $t=-dz$, where $u=\kappa-dz$, $E=\sqrt{x^2+u^2}$, $z=u/E$ and $s=x/E$. The stationarity equation is strictly monotone in $t$ and the minimum has positive $u$, including at $x=0$. The free limit sets $d=0$. The pair current magnitude is $2z$, the scalar derivative is $H_x=2s$ and $H=2E+dz^2$. Thus $H_x^2+(2z)^2=4$. The outward work coefficient and its slope are
$$
 L=H-xH_x=(2\kappa-dz)z,\qquad
 h=-\partial_{\log x}L=\frac{2uzs^2}{1+ds^2/E}.
$$
The denominator includes the response of the field. For positive finite mass $0<h<L$. The equality of the two squared projections to four becomes an inequality for the distributed optical modes.

In the [work law](lepton_dilation.md) take fixed $C\ge0$ for any additional distinct flow, $\sigma>0$, $p_0\ge0$. Define $A=4\pi\sigma R^3$, $P=4\pi p_0R^4$, $D=6A+4P$. The stationary work and force balance are
$$
 W_*=\min_{R>0}\frac{A+P/3+C+H(mR)}R,\qquad 2A+P=C+L .
$$
The left side of the balance increases from zero to infinity. The right side is positive and nonincreasing. The unique solution is radially restoring, with
$$
 \frac{d\log R}{d\log m}=-\frac{h}{D+h}\in(-1/4,0).
$$
Indeed $D\ge3(C+L)>3h$. Heavier modes contract, yet $mR$ still increases. Their currents decrease, and the magnitude of the finite-curl coefficient of the pair $b_K=Rz$ decreases. Since $m b_K=xz=u s$ increases, $1<b_{K,e}/b_{K,\mu}<m_\mu/m_e$. This proves the ordering for every positive common tension and nonnegative outside pressure in this branch.

## Which reference is being subtracted?

1. **Total work.** At the stationary scale $W_*'=2s>0$. Therefore $R(W_*-m W_*')=A+P/3+C+L>0$. The total grows more slowly than the input mass in fractional terms. The same strict inequality holds for $W_*-W_{\rm ref}$ when $W_{\rm ref}$ is constant across families and at most the minimum of the empty work $(A+P/3+C)/R$. An actual constrained parent need not meet this condition.
2. **Contained energy.** Remove the external pressure work $P/(3R)$ to obtain $M_c$. Then $M_c'>0$ and $R(M_c-mM_c')=3A+PD/(D+h)>0$. Consequently both candidate ratios are smaller than the retained input ratio 202.07291134. The archived post-comparison requires 206.76828299, a 2.32360% increase over the input. The input is 2.27084% below the reference. The two percentages have different denominators.
3. **A massless occupied state.** Subtract $W_*(0)$, retaining the circulating pair in the reference. The resulting difference has increasing derivative $2s$. It amplifies the ratio. The following bound checks whether it can give just the required amplification for both adjacent pairs. This comparison cannot identify the unoccupied parent.

### An independent test with the tau

Let $y=x/u$, $g(y)=y/\sqrt{1+y^2}$, $F(m)=[W_*(m)-W_*(0)]/(2m)$. By integration,
$$
 F(m)=\int_0^1g(y(mv))\,dv,\qquad
 \eta=\tfrac34(1-d/\kappa)<\frac{d\log y}{d\log m}
 =\frac{D}{(D+h)(1+ds^2/E)}\le1 .
$$
The lower bound uses $u\ge\kappa-d$ and $E\ge u$. Put $r=m_\mu/m_e$ and $a=r^\eta$. Then $y(m_\mu v)\ge a y(m_e v)$, and $g(ay)/g(y)$ decreases with positive $y$. Thus $F_\mu/F_e\ge g(a y_e)/g(y_e)$. To achieve the first required lift $T=1.02323602711$ one needs
$$
 y_\mu\ge a y_e\ge\sqrt{\frac{a^2-T^2}{T^2-1}}\simeq246.106 .
$$
But $y(m_\mu v)\ge v y_\mu$ implies $F_\mu\ge(\sqrt{1+y_\mu^2}-1)/y_\mu$. Since $F_\tau<1$,
$$
 \frac{F_\tau}{F_\mu}<\frac{\sqrt{1+y_\mu^2}+1}{y_\mu}
 \le 1.004072 .
$$
The archived tau-to-muon comparison requires **1.010274**. This rejects the proposed massless reference for the entire fixed-amount branch at the saved magnetic stiffness. It does not assume an absolute pressure scale, and uses no fit. The [earlier concavity test](family_concavity.md) concerned an affine dependence at fixed state. The present dispersion is nonlinear before relaxation.

## An independent check on a magnetic shortcut

Suppose, only for a test, the pair's finite-curl coefficient were proportional to the physical moment with the same proportionality for both families. Write $M$ for a proposed physical mass and require the archived mass ratio. Then $M_\mu b_{K,\mu}/(M_e b_{K,e})>1.023236$. The [previous conditional two-loop projection](family_magnetic.md) gives $(1+a_\mu)/(1+a_e)=1.000005858$ on its own assumptions. This shortcut cannot meet both targets. It compares the moment itself, distinct from its field derivative in the [dilation study](lepton_dilation.md). The loop value is a consistency target for this projection only.

Even allowing $C$ to adjust, the needed ratio of widths in this shortcut is severe. The two targets require $b_{K,e}/b_{K,\mu}=w\simeq206.7671>r$. Strict increase of $xz$ forces $x_e>x_\mu$, hence $z_e<z_\mu$, $L_e<L_\mu$ and $R_e/R_\mu>w$. At common $\sigma,p_0$, the pressure equation then gives $C_e/L_e>w^3-1$, over 8.83 million. This is a necessary condition for a proposed identification, not an estimate of a physical amount of spacetime.

For a differentiable common supply $C_*(R)$ set $f=dC_*/d\log R$. Then $d\log x/d\log m=(D-f)/(D+h-f)$. With the [single-rate feedback](sm_surface_response.md) a reversal of the ordering on a continuous stable branch requires $D<f<D+h$ somewhere. The unit-slope example $f=C$ cannot do that. Even if the reversal occurred, the instantaneous contained energy satisfies $M_c/m=(3A+P)/x+2s$. For $R_\mu<R_e$ and $x_\mu<x_e$, both terms are smaller for the muon. Therefore this version of the contained energy still fails the required mass lift. A different parent reference, full kinetic normalization or a distinct magnetic vertex must be calculated from the state before comparing physical masses and moments.
