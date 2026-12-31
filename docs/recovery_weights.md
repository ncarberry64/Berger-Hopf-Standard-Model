# How the disturbed weights first move

[Recovery](BHSM_RECOVERY.md) · [Projected weights](induction_winding.md) · [Neutral loads](recovery_scalar.md) · [Nonlinear launch](recovery_joint.md) · [Bounds](../src/bhsm/systems/recovery_weights.py) · [Tests](../tests/test_systems_recovery_weights.py)

**The disturbed and undisturbed weights initially accelerate toward
each other, while both move toward the higher level.** At the turning
slice, for $|s|\le0.000061$ and $0\le\gamma\le5\,10^{-6}$,

$$
 -.0026<s_{\rm obs}''(0;s)<-.0025,\qquad
 \partial_s s_{\rm obs}''(0;s)<-4\,10^{-6}.
$$

Here $s$ labels different launches at the same coupling. Each launch
has its own constrained metric, charge distribution and scalar velocity.
This is an instantaneous relative response. Equal weights are moving
away from their initial value. The projected probabilities cannot by
themselves establish winding or recovery.

## Fix the measurement before evolving

Use the occupied half densities in the same negative Killing frame,
align the nonzero Higgs phase, then choose the remaining common phase
to put the spatial trace of the total charged connection in Coulomb
gauge. A spatially constant phase drops out. Project onto $I,T$ in
this **fixed round chart**, retaining both rest components and averaging
over the two spins. Denote the probabilities by $P_1,P_2$ and set
$s_{\rm obs}=(P_1-P_2)/(P_1+P_2)$. Neither eigenbasis transport on the
deformed sphere nor rank-zero tracking enters this observable.

Use unit lapse, zero shift, a nonrotating frame, vanishing extrinsic
curvature, and the neutral launch without free transverse data. Write
$a=u^{-2}$ for the spatial coefficient, $\nu=-x u^{-6}/W$,
$r=\sqrt{1-s^2}$, $v_0=4\lambda b/3$, $v=r v_0$, $h=16/15$,
$\ell=2/15$. Define $F(t)=\int_0^t a(y)\,dy$ and
$G(t)=\int_0^t a(y)^2\,dy$. The neutral generators
$(X-I)/4,-(3I+X)/4$ weighted by the sources $-1/4,-3/4$
and divided by the kinetic shares $3/8,5/8$ give $h I+\ell X$.
The radial displacement is fixed by Gauss. Its electric one-form
gets one factor of $a$ from the metric, so its trace part is a pure
gradient. Thus

$$
 H=X\{a,D\}/2+\mu Z+\nu X+hv F,\qquad
 \dot H_{\rm odd}=-\ell v\,\sigma\cdot\nabla G .
$$

The second $a$ in the odd spatial connection rate comes from the
Dirac frame coefficient, and the two $X$ factors multiply to one.
The alignment gradient contributes an even spatial term
$-a\sigma\cdot\nabla\nu$ whose diagonal spin trace vanishes.
Real scalar potential rates give zero probability derivative contribution
because their projected matrix elements are real at launch. The
amplitude and metric have zero first rates.

## Keep the modes that leave the two doublets

Use normalized round averages, $c=\langle tF\rangle$,
$j=\langle tG\rangle$, $d=\operatorname{cov}(tF,2\nu-4a)$.
On a launch mode $i$ the Hamiltonian acts by
$B_i+hvF-iX\sigma\cdot\nabla a/2$ with
$B_i=(\nu-k_i a)X+\mu Z$. Its projected diagonal is
$\overline B_i$, and its off-diagonal is $C=hv c$. The odd
connection rate projects to $-i\ell v j$ in entry 12 by
$\sigma\cdot\nabla G=i[D,G]$ and $k_2-k_1=1$.

The projected **full square** has diagonal
$\overline{B_i^2}+\langle(hvF)^2+|\nabla a|^2/4\rangle I$.
Its cross entry is $hv\langle tF(B_1+B_2)\rangle$ by parity
and cancellation of the two opposite gradient terms. These are inner
products of the full acted modes. Squaring the two-mode compression
would discard leakage.

At launch $P_1=p=(1+s)/2,\ P_2=1-p$, and both first rates vanish.
For $f_i=\Pi_i f$ use the spin-averaged identity
$P_i''=2\|\Pi_i Hf\|^2-2\Re\langle H f_i,H f\rangle+
2\Im\langle f_i,\dot H f\rangle$.
Taking $(1-s)P_1''-(1+s)P_2''$ cancels the shared diagonal leakage.
Since $\alpha_1^\dagger X\alpha_2=-\omega b$ by subtracting the
free eigenvalue equations, the result is

$$
 \frac{s_{\rm obs}''}{1-s^2}=
 4\operatorname{var}(a)-2\operatorname{cov}(a,\nu)
 -4s(hv_0 c)^2
 -2bv_0\,[\omega h(\bar a c+s d)+\ell j].
$$

On the round control $c=j=1/4$, $d=0$, and the uniform rotation
drops out. The chiral rate increases the common acceleration magnitude.
The slope at equal weights is $-(hv_0)^2/4$.

## Control the nonlinear derivative

Differentiate the [conformal fixed point](recovery_joint.md) in $s$.
Write $S=.000061$, $m=.00045$, $g=.000005$. The character norm
bounds the supremum, with $\|1-t^2\|\le3$. The derivatives of the
matter energy, mass source, longitudinal coefficient and scalar kinetic
term are bounded respectively by $2,2m^2,2S(.0031),4m^2/860000$.
Count the mass source twice because the spatial kinetic source subtracts
it. Using the inverse bound $1/24$ and the launch contraction gives

$$
 \|u_s\|\le
 \frac{2g(2+4m^2+6S(.0031)+4m^2/860000)}
 {24(1-.00005)(1-g)^7}<.17g.
$$

The rational check propagates this and $\|u-1\|\le g$ to $a-1$,
$\nu+x/W$ and their derivatives. Constants drop out of covariance.
Use $|\operatorname{cov}(f,g)|\le\|f\|_\infty\|g\|_\infty$
and $\langle t^2\rangle=1/4$ for the primitives. Differentiation
keeps the leading negative term $-4(hv_0c)^2$ and bounds every
other term in absolute value, including the derivative of $1-s^2$.
The result covers the entire stated parameter interval without
choosing a physical coupling. No later pressure balance or return
time follows from the initial sign.
