# Winding on the entire perturbed sphere

[Recovery](BHSM_RECOVERY.md) · [Rational checks](../src/bhsm/systems/recovery_margin.py) · [Independent tests](../tests/test_systems_recovery_margin.py)

For the [antipodal preparation](parent_antipode.md) with [weight disturbance](induction_winding.md)
$|s|\le\mu_0/30,\ p=(1+s)/2$, the occupied pair retains relative
degree **−1** everywhere through $0\le\tau\le1/40$ under the bounds
below. The two occupied rest blocks each have least singular value
$>0.010\mu_0$ in the normalized frame. This covers 50 times the
saved short interval. The electric field evolves with all four legs.
The new estimate uses temporal gauge so the initial electric displacement
affects the wave through a time integral. A common gauge phase cancels
from the relative polar map.

## Inputs and convention

Use the saved moving radius $R=R_0(1+\epsilon\sin^2\pi\tau)$,
$0\le\epsilon\le1/128,\ \mu=mR$. Prescribe a smooth metric
$R^2(-N^2d\tau^2+h)$ in zero shift with positive lapse and positive
spatial metric. Use the saved negative invariant round frame $e_j$,
an oriented spatial frame $E_i{}^je_j$ orthonormal for $h$, and
half-densities $f=\sqrt{2\pi^2R^3}(\det h)^{1/4}\psi$.
At launch take precisely the four saved half-density legs with the
same weights for both spins and opposite high-mode signs on the deficits.
The common positive density factor and common spatial spin rotation
cannot change relative winding.

Write $\alpha_i=X\otimes\sigma_i,\ P=NE-I,\ I+M=Nh/\sqrt{\det h}$.
In charge-scaled temporal gauge the Dirac equation reads

$$
 i\partial_\tau f=
 (H_0-i\alpha_iP_i{}^je_j+U-\alpha\cdot(I+P)A)f,\qquad
 H_0=-i\alpha_j e_j-3X/2+\mu Z_r .
$$

Here $U$ includes **all** connection and half-density remainders
after the round term is removed, and the real mass difference
$(NRm_{\rm loc}-\mu)Z_r$. The full Hamiltonian must be formally
self-adjoint. The connection remainder by itself need not be Hermitian.
A further electrically neutral Hermitian matrix potential acting within
the same charged space can be included in $U$ for every leg if it
preserves the same continuity equation and adds no Maxwell sources.
This covers a longitudinal neutral term only for trajectories satisfying
the stated norm budget throughout. Hermiticity alone supplies no such
bound. Use a common temporal gauge realizing the initial bounds.

With $D,B$ round-volume vector densities for displacement and
magnetic induction, the conformal Maxwell equations are

$$
 A'=-(I+M)D,\quad D'=\operatorname{curl}((I+M)B)
 -\lambda(I+P)^T j,\quad B'=-\operatorname{curl}((I+M)D).
$$

Indeed the spatial constitutive map lowers the density index with
$Nh/\sqrt{\det h}$. Here $\lambda=q^2/(2\pi^2Z)=1/(32\pi^2)<1/300$,
$j_i=\sum_\pm\pm f^\dagger\alpha_i f,\ \rho=\sum_\pm\pm|f|^2$,
with both spins counted. Require $\operatorname{div}D=\lambda\rho$
and $B=\operatorname{curl}A$ initially. Local continuity with current
$(I+P)^Tj$ and Faraday evolution preserve these constraints.

## Analytic budget

Use a lifted sum $u=\sum_{n\ge0}u_n$ of polynomial bands of degree
at most $n$ in the four embedding coordinates, with normalized round
Haar norms. Define

$$
 \sigma=(21/20)e^{-\tau}>1,\quad c_n^2=\sum_{j=0}^n(j+1)^2,\quad
 |u|_*=\sum_n\sigma^n c_n\|u_n\|_2,\qquad
 L(u)=\sum_n n\sigma^nc_n\|u_n\|_2 .
$$

Take joint Euclidean norms for spinors and the field pair, and sum
entry norms for $P,M$. For $U$ sum scalar coefficient norms in
a decomposition against fixed unit-operator-norm matrices. Require
continuous coefficient lifts satisfying

$$
 W=|P|_*+|U|_*\le0.00004,\quad
 C=|M|_*+L(M)\le0.01,\quad
 F(0)=|(D,B)(0)|_*\le0.009,\quad a(0)=|A(0)|_*\le0.00001.
$$

By the round addition formula each band has supremum at most
$c_n\|u_n\|_2$. Assign products to the sum of grades, taking the
smaller grade in supremum. Since $c_{2n}/c_n\le\sqrt8$, the product
constant is below 3. The real vector contraction $\alpha\cdot A$
has norm $|A|$, and the Euclidean current bilinear with real part
obeys the same bound by duality. Use real field lifts.

Compare each leg to its exact free $H_0$ evolution. Each free
leg has unit RMS, supremum at most $\sqrt2$, and degree one.
Multiplying by it costs at most 2.5 by
$\sqrt2\sigma c_{n+1}/c_n\le1.05\sqrt{28/5}$ for $n\ge1$
and $\sigma c_1$ for constants. The same holds for each invariant
derivative of that leg because only the linear unitary factor varies.
Free signed current and density have only cross terms by opposite
signs and hence degree one and supremum at most 4. Their separate
norms are below 10. With $e$ the maximum leg error in this norm,
each source changes by at most $(20+12e)e$ from the eight mixed
and four quadratic terms.

The round Dirac and Maxwell generators preserve bands and are
unitary in evolution. The invariant gradient costs
$\sqrt{n(n+2)}\le2n$, and curl costs at most
$2+\sqrt{2n(n+2)}\le3(n+1)$, including the frame term.
Differentiating the weight gives $-L(u)$. The derivative of a
spinor error multiplied by $P$ costs at most $6W L(u)$.
Curl of a metric correction costs at most $9C(F+L((D,B)))$
by weighting a grade $j,n$ product with $9(1+j+n)$.
Both losses are absorbed. For $F\le0.01,\ e\le b=0.000012$
the upper derivatives therefore satisfy

$$
 F'\le9CF+\lambda(1+3W)(10+(20+12b)b),\quad
 a'\le(1+3C)F,\quad
 e'\le2.51[W+(1+3W)a].
$$

Here $2.5+3b<2.51$. At $T=1/40$ integration gives
$F<0.00987$ and
$e\le2.51[WT+(1+3W)(a(0)T+(1+3C)0.01T^2/2)]<b$.
This closes the bootstrap. For rigor apply these inequalities first
to finite prefixes of the lifted error equations with the free signed
source assigned grade one. Products never decrease grade, so each
prefix solves a closed finite ODE consistent with longer prefixes.
Uniform weighted bounds give convergence with all spatial derivatives
at any strictly smaller radius above one. The summed system solves
the equations, with smooth uniqueness by the difference energy estimate
using the Dirac inner product and positive Maxwell symmetrizer
$\operatorname{diag}(I+M,I+M)$. No angular cutoff is assumed.

## Remaining gap and launch test

For each free rest spinor let $z_i$ be upper minus lower probability.
Its change from $\mu_0/\sqrt{k_i^2+\mu_0^2}$, $k_i=3/2,5/2$,
is at most $2\mu_0T/128$ by unitary comparison to constant mass.
Thus $\Delta=z_1-z_2>0.265\mu_0,\ |z_i|<\mu_0$.
Writing $Z_s=z_1+z_2$, the squared amplitude differences
$[s(2\pm Z_s)\pm\Delta]/4$ have opposite signs. Divide their
absolute values by the amplitude sums, each below 1.001 by
Cauchy–Schwarz. Subtract $\sqrt2 b$ for the two-column error.
The result exceeds $0.010\mu_0$, so continuity preserves the
launch degree. The free dipole $\int t\rho$ starts at least
$\sqrt{1-s^2}(1-\mu_0^2)$ and has speed at most one by the
unit difference of the two free Hamiltonians. Subtracting the
source error still leaves $>0.974$. Gauss tested against
$t=-w_3$, with gradient RMS $\sqrt3/2$, gives displacement
RMS $>0.0035$.

At launch $A=B=0,\ D=-(4\lambda/3)(\int t\rho)\nabla t$
fits the field budget. Additional transverse data must be checked
separately. For the saved linear conformal launch with $N=1$,
$h=e^{2\psi}I,\ \psi=\gamma[a_0+b_0(t^2-1/4)]$,
the launch formulas give $|a_0|<1.334,\ |b_0|<0.0003$
using $E_1+E_2+|s|<4.0001$. To first order $P=M=-\psi I$
and the spatial operator $e^{-\psi/2}D_0e^{-\psi/2}$ gives
$U=3\psi X/2+i\alpha\cdot\nabla\psi/2$.
The quadratic harmonic has RMS $1/4$, weighted norm below 1.04
and derivative multiplier below 3 per direction. For
$0<\gamma\le1/200000$ the linear metric alone costs
$W<0.000031,\ C<0.000021$. Higher orders and other responses
must fit the remaining budgets.

This last check concerns only the initial linear data. No physical
coupling is selected. Estimates for the evolving parent geometry,
material and neutral responses remain necessary before applying the
interval to a self-consistent solution. It gives neither a return
estimate nor a restoring force or full-period stability.
