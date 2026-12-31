# How the changing current feeds the surrounding field

[Relaxation](BHSM_RELAXATION.md) · [Angular comparison](localization_motion.md) · [Contact energy](renewal_stress.md) · [Calculation](../src/bhsm/systems/relaxation_transverse.py) · [Checks](../tests/test_systems_relaxation_transverse.py)

The moving charges produce a transverse field with a measurable energy exchange in the model. **About 96% of the peak sampled wave storage leaves those modes again by the first refocusing.** The largest charge isolatable at midpoint remains near 45% of one unit. There is no evidence of lasting separation from this exchange alone.

Use the same two preparations and common electric generator as at `99e49a6c`. Retain the prescribed homogeneous rotating fields, scalar, material and geometry, and update the angular Gauss field with the two moving spinors. Add initially empty **nonuniform** common Maxwell modes. Time is proper time divided by $r$ and energies are in $rH$. This control separates the effect of the current from any adjustment of the material.

## The response follows from the same energy

Let $s=\cos x$, $p=\Lambda s$, $h=\operatorname{diag}(e^{-w},e^{-w},e^{2w})$ the principal stretch, $\zeta=R/r$, $C=64\pi^2/3$ and $P$ the probability per folded depth. Use probability Haar measure for angles. The [invariant field energy](axial_drive.md) extends to angular covector components $U$ by taking the angular exterior derivative before contracting the magnetic field. In the reference frame its dual is

$$
 (\mathcal D U)_i=2U_i+\sum_{ab}\epsilon_{iab}E_aU_b .
$$

Here $E_a$ are invariant derivatives with $J_a=-iE_a/2$. The constant term reproduces the homogeneous curl. With zero radial potential, choose $U=h^2 W$ and $\sum_i E_i W_i=0$. Then the transverse velocity satisfies the weighted Gauss constraint at every depth. The energy and the reading in the spinor Hamiltonian are

$$
 E_T=\frac12\int p\left(
 |h\dot W|^2+\zeta^{-2}|h^{-1}\partial_x(h^2W)|^2+
 (\zeta s)^{-2}|h\,\mathcal D(h^2W)|^2\right)\,dx\,d\mu ,
 \qquad
 A=\int\frac{P\,hW}{\sqrt{Cr}\,\zeta^2 s}\,dx .
$$

The dot is the inertial derivative. The link to the signed angular columns $a,b$ is $-\int j\cdot A\,d\mu$ with $j_i=b^\dagger Q_i b-a^\dagger Q_i a$ and $Q_i=T S_i$. Differentiating the signed action gives $+\sum_i A_i Q_i$ on **both** columns and the transpose drive on the field. This is a reciprocal interaction. The constant angular current already contributes to the saved contact, so only nonconstant scalar degrees enter the added waves.

For degree $n$ and active scalar index $j=0,\ldots,n$, add the spin-one polarization weight $m=-1,0,1$. At fixed $j+m$, the curl has diagonal $2+m(2j-n)$ and adjacent entry $\sqrt{2j(n-j+1)}$ from $(j,m)$ to $(j-1,m+1)$. Keep the orthogonal complement of its gradient kernel. Nonzero curl eigenvalues are $n+2$ and $-n$, the latter absent for $n=1$. This gives a gap of two, including all polarizations. A Cartesian construction independently checks the signs and divergence. Use the [even depth basis](renewal_profile.md) for $W$ with a generalized symmetric eigenproblem from the displayed energy. This is a variational space with the inherited endpoint behavior. The radial and angular-gradient polarizations of a general transverse field are outside this simulation.

In normal coordinates $A=Bq$, with eigenfrequencies $\nu$ and total angular weight $l=j+m-i$ including spectator index $i$. Write $u$ for the inertial momentum in rotating coordinates and $f=B^\dagger j$. At rotation speed $\Omega$,

$$
 \dot q=u+i\Omega l q,\qquad
 \dot u=-\nu^2q+i\Omega l u+f,
 \qquad
 E_T=(\|u\|^2+\|\nu q\|^2)/2,\qquad
 J_T=-\operatorname{Re}\langle u,ilq\rangle .
$$

Thus $\dot E_T=\operatorname{Re}\langle u,f\rangle$ and $\dot J_T=-\operatorname{Re}\langle f,ilq\rangle$. The rotating energy adds $E_T-\Omega J_T-\operatorname{Re}\langle q,f\rangle$ to the previous functional. The local spin reading is distinct from angular momentum exchanged with these waves.

## How much storage could keep one charge isolated?

Here the transverse field can have arbitrary history, including incoming waves. First consider the tangential sector above. Let $\Pi$ be round angular projection off gradients. Since $W=\Pi W$,

$$
 \|hW\|_2^2=\langle W,\Pi h^2W\rangle
 \le \frac{\|hW\|_2}{\min_i h_i}\,\frac{\|\mathcal D h^2W\|_2}{2}.
$$

With $D=Cr\zeta^2$, Cauchy in depth then gives

$$
 \|A\|_2\le G_T\sqrt{2E_T},\qquad
 G_T^2=\frac1{4D}\int\frac{P^2}{p(\min_i h_i)^4}\,dx .
$$

A more general bound allows the radial covector component $U_x$. Keep the same angular matter reading, with no extra radial matter current or independent scalar response. Work in weighted spatial Coulomb gauge, orthogonal to exact forms for the norm $\int p(s^2|U_x|^2+|h^{-1}U|^2)$. Assume regular fields and gauge transformations with natural end conditions so this representative minimizes that norm. Reflect about the equator. Only the even tangential part contributes to the depth average. Its radial partner is odd.

For a comparison representative subtract $d\chi$ with $\partial_x\chi=U_x$, leaving angular components $V$ and radial component zero. The magnetic energy controls $\int p(|h^{-1}\partial_xV|^2+s^{-2}|h\mathcal D V|^2)/(2\zeta^2)$. Decompose $V$ into round divergence-free and gradient parts. Control the first by the curl gap. Choose the remaining depth-independent gradient so the second has zero mean with weight $s^{a+1}$, $a=1+(\sqrt{33}-1)/4$. In that weight the first positive even Neumann eigenvalue is $2(a+3)$. Indeed substituting $t=\sin x$ gives the symmetric polynomial operator $-(1-t^2)\partial_t^2+(a+2)t\partial_t$ with diagonal $k(k+a+1)$ on powers. Even polynomials are dense and the first nonconstant degree is two.

Assume $0.75\le\Lambda/s^a\le1.5$ and $h_-=e^{-0.013}\le h_i\le e^{0.013}=h_+$. These loose envelopes contain the samples at all 288 depth nodes. This check does not certify intervening values. The gradient part has weighted Poincaré constant at most $K=2/[2(a+3)]$. Using the minimizing property of the physical representative before bounding its angular reading gives

$$
 \|A\|_2\le G\sqrt{2E_T},\qquad
 G=\frac{1}{h_-}\sqrt{\frac1D\int\frac{P^2}{p s^2}\,dx}
 \max\left\{\frac1{2h_-},h_+\sqrt K\right\}.
$$

This estimate covers all spatial Maxwell polarizations under the stated gauge and unchanged matter projection. It does not extend to an independent radial Dirac current.

In the [previous comparison](localization_motion.md#remove-the-angular-cutoff-from-the-exclusion), keep the full Hermitian vector potential in the norm-preserving generator of the error. Only its action on the linear comparison states remains as forcing. The matrices obey $(A\cdot Q)^2=|A|^2 I$, so the extra rate is bounded by $M G\sqrt{2E_T}$, where $M$ is the sum of the linear sup-norm bounds. Let $I$ denote the saved required impulse after removal of the factor $e^{\gamma T}$. Retaining its time weighting and applying Cauchy gives the necessary condition

$$
 I\le M G\int_0^T e^{-\gamma t}\sqrt{2E_T(t)}\,dt,
 \qquad
 \overline E_T\ge
 \frac12\left(\frac{I}{MGT}\right)^2\frac{2\gamma T}{1-e^{-2\gamma T}} .
$$

For the tangential restriction use $G_T$. These bounds use energy stored on average over the specified interval, distinct from total work supplied. For matched finite starts use degree-six linear comparison states with the same normalized projection as the evolution. Their initial discrepancy vanishes. The old comparison helper subtracts the initial tail allowance in the required impulse, so add that allowance back for this matched case.

| Mean wave energy needed for 90% contrast | Apart through $\pi/2$ | Together, reaching it by $\pi$ |
|---|---:|---:|
| Full angular starts, general transverse field | 0.010938 | 0.027753 |
| Full angular starts, tangential modes | 0.012871 | 0.032655 |
| Degree-six starts and evolution, tangential modes | 0.023631 | 0.051593 |
| Coupled degree-six calculation, measured mean | 0.002853 | 0.00002061 |

Values are rounded numerical evaluations. A low measured response for the tangential simulation cannot bound all possible incoming fields or all polarizations.

## Follow the transferred energy

Use exact free half steps around a midpoint interaction step. The angular current through degree $2L$ is retained for spinor cutoff $L$. The wave work and torque summed over kicks agree with the corresponding storage changes to $10^{-12}$ or better. Mean wave energy integrates the constant storage on each free half step. With $L=6$, six depth functions and 128 steps to $\pi$, sampled rotating energy drift stays below $9.3\,10^{-6}$ and the Gram matrix error below $10^{-11}$. Halving the step reduces that energy drift by roughly four. This checks conservation in the projected evolution, leaving continuum error open.

For the separated preparation, sampled storage reaches 0.004206, falls to 0.001967 at midpoint and ends at 0.000178 in $rH$. The difference of 0.004028 after the peak goes back through the current coupling. This is reversible work in the retained system. No irreversible loss or material absorption has been assumed. The added state at midpoint carries axial spin −0.25392 and orbital reading −0.24597. The wave axial momentum there is about $1.34\,10^{-6}$.

The previous degree-six midpoint contrast was 0.450370. With the new waves it is 0.450344 at the same time step and 0.450345 on refinement. Raising the depth basis to ten changes the midpoint wave energy by less than $10^{-8}$. Raising the spinor cutoff to eight gives contrast 0.454405 and wave energy 0.001934. The initially overlapping run reaches sampled contrast 0.02365. These trials support an exchange of energy with the surrounding field while the charge distributions still mix.
