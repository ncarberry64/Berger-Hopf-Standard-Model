# Can the initial link survive the first breathing period?

[Cycle study](BHSM_CYCLE.md) · [Earlier protected interval](recovery_margin.md) · [Calculation](../src/bhsm/systems/cycle_rank.py) · [Independent evolution](../tests/test_systems_cycle_rank.py)

**For a specified range of small responses, the upper occupied rest block becomes singular somewhere between conformal times 0.06 and 0.80.** This holds even for equal initial weights. The [relative polar winding](induction_winding.md) requires both blocks to be invertible everywhere. At that event the winding is undefined. This does not determine its value afterward, the topological class of a different observable, or the lifetime of any particle.

## A target for a stronger parent response

The proof below also gives an inverse test outside the small-response range. Keep the same reference and initial state. Suppose the second diagonal entry remains nonzero on the rectangle, and the early real sign and both angular imaginary signs of the reduced scalar persist. To avoid a zero, the reduced scalar must then be strictly positive in real part **somewhere** on the late face. The free motion plus the retained field correction there has real part below
$$
 0.000038+0.0000023-0.000203+0.011(0.003/24)+4\cdot10^{-10}<-0.000161.
$$
A viable response in this case must supply a positive real correction greater than $0.000161$ at some offset, including any change from spin mixing in the elimination. A larger norm with the wrong sign will not suffice. If the other faces or the diagonal pivot change, follow both singular values on the full sphere again. This necessary target is expressed in normalized spinor amplitude in the specified frame.

## Exact conditions

Use the [same four-leg system and analytic norms](recovery_margin.md#inputs-and-convention), opposite-side launch, $|s|\le\mu_0/30$, zero initial photon potential and magnetic induction, longitudinal displacement specified below, and no additional charge or photon sources. Use the fixed round chart, temporal gauge and aligned rest frame throughout. Maintain a nonvanishing scalar and the smoothness, self-adjointness, real lifts and continuity hypotheses of the earlier estimate.

Use constant $\mu_0$ for comparison. Include **all** subsequent dimensionless mass drift, connections and extra neutral terms in $U$. For $0\le\tau\le T=0.8$ take
$$
 \sigma=1.05 e^{-0.01\tau},\qquad
 W=|P|_*+|U|_*\le0.00005,\qquad
 C=|M|_*+L(M)\le0.0001 .
$$
Here $P$ changes the spatial Dirac operator and $M$ changes Maxwell's constitutive matrix. $L$ counts polynomial grade. The two bounds are assumptions on a continuing solution. Earlier initial bounds alone cannot establish them. There is no restriction to axially symmetric disturbances.

## Compare with the driven electric and magnetic field

Write the group coordinate as $uI+i\sigma_jw_j$ using Pauli matrices, and $T_q=i\sigma_3(uI+i\sigma_jw_j)=tI+i\sigma\cdot v$, so
$$
 t=-w_3,\quad v=(w_2,-w_1,u),\quad
 g=\nabla t=(w_2,-w_1,-u),\quad h=v-g/3.
$$
With $E_i=\sqrt{k_i^2+\mu_0^2}$, $k_i=3/2,5/2$, the exact massive free legs $f_0$ have signed sources
$$
 \rho_0=4d\cos(\omega\tau)t,\qquad j_0=-4d\omega\sin(\omega\tau)v,
 \qquad d=\sqrt{1-s^2}\,\alpha_1^\dagger\alpha_2,\quad\omega=4/(E_1+E_2).
$$
The $\alpha_i$ here are the two normalized rest vectors. Put $v_0=1/(24\pi^2)=4\lambda/3$. Initially $D=-v_0 d g$. For the **massless equal-weight comparison** $f_m$ both $d$ and $\omega$ are one. The potential driven by its full signed current is
$$
 A_*=v_0(\sin\tau\,g-\tfrac12\sin^3\tau\,h),\qquad
 (D_*,B_*)=(-A_*',\operatorname{curl} A_*).
$$
Indeed $g$ is longitudinal, $\operatorname{curl} h=-3h$, and the transverse part solves the oscillator of squared frequency nine. The two vectors are orthogonal in the integrated norm with squared norms $3/4,2/3$.

For each leg retain its exact massive free motion and add the first field correction $l$, defined by
$$
 i\dot l=XD_{\rm sp}l-\boldsymbol\alpha\cdot A_* f_m,\qquad
 D_{\rm sp}=-i\sigma_j e_j-3/2,\qquad l(0)=0 .
$$
Here $X$ exchanges rest components and $\boldsymbol\alpha=X\otimes\boldsymbol\sigma$. The error $r=f-f_0-l$ includes the full nonlinear feedback. No truncation of this error is made.

## Bound the remainder

Write $c_n^2=\sum_{j=0}^n(j+1)^2$. The lifted norm sums $\sigma^n c_n$ times the RMS of each band of degree at most $n$. The fields above have grade one and obey $|A_*|_*\le a\tau$, $|(D_*,B_*)|_*\le F_*$ with $a=0.0093,\ F_*=0.02$. The squared RMS of $A_*/(v_0\tau)$ is at most $3/4+T^4/6$. The product $\boldsymbol\alpha\cdot A_* f_m$ has RMS equal to that of $A_*$ since the nonconstant term in $|f_m|^2$ is odd and $|A_*|^2$ is even under the antipode. Give the product a single grade two. Unitarity and $\sigma^2 c_2\le1.05^2\sqrt{14}$ give $|l|_*\le L_0\tau^2$, $L_0=0.0082$.

The RMS shift from $f_m$ to $f_0$ is bounded by $\bar\mu/3+\bar\mu^2/3+\bar\mu/59$ with $\bar\mu=0.00045$. The three terms bound the rest half-angle, phase drift and change in the two square-root weights. For the latter the squared norm is $2-\sqrt{1+s}-\sqrt{1-s}$. Thus $|f_0-f_m|_*<0.0004$. Also $1-\alpha_1^\dagger\alpha_2\le\bar\mu^2$ and $1-\omega\le\bar\mu^2/4$. The free current error is below $10^{-5}$ in grade one and the initial field error below $5\cdot10^{-9}$.

Let $Z$ bound the largest $|r|_*$, $F$ the Maxwell pair error and $A$ the potential error relative to the starred solution. Bootstrap $Z\le0.000225\tau$, $F\le0.001$. Put $e=0.000225\tau+L_0\tau^2\le0.0055$. Use the [band product and derivative estimates](recovery_margin.md#analytic-budget). The weight absorbs $6W$ and $9C$ derivative losses. The current changes by at most $(20+12e)e\le20.1e$ relative to the massive free current. Upper derivative bounds are
$$
\begin{aligned}
 F'&\le9C(0.001+2F_*)+[(1+3W)(20.1e+10^{-5})+30W]/300,\\
 A'&\le(1+3C)F+3CF_*,\\
 Z'&\le2.5W+(\bar\mu+13W)L_0\tau^2+0.0012a\tau+
       1.8a\tau e+2.52[(1+3W)A+3Wa\tau].
\end{aligned}
$$
For the last inequality, multiplication by a free leg or its invariant derivative costs at most $1.05\sqrt{28/5}$. This leaves room inside 2.5 for $3Z$ from $U r$. Differentiating the grade-two correction costs at most four before the product constant three. The mass acts on $l$ directly. The term $0.0012a\tau$ pays for using $f_m$ in the forcing. Multiplication by $A_*$ costs at most $1.8|A_*|_*$ because for $n\ge1$ one bounds the grade-one factor in supremum and $c_{n+1}/c_n\le\sqrt{14/5}$. For grade zero use the constant factor in supremum. The full leg multiplier is below $2.5+3e<2.52$.

Integrate the positive polynomial bounds in the order displayed with $Z(0)=A(0)=0$. Checking the endpoints suffices for $F$ and $Z/\tau$ because all coefficients are nonnegative. Exact rational arithmetic closes both trials and gives
$$
 Z(0.06)<0.000008,\qquad Z(0.80)<0.000150 .
$$
One can first use finite prefixes as in the earlier proof, assigning the known free source grade one and the retained correction grade two. All products respect the filtration. The uniform estimates at $\sigma>1$ give convergence at a smaller radius and smooth uniqueness identifies the result.

## Evaluate the correction on a moving circle

On the axis $T_q=\operatorname{diag}(e^{i\theta},e^{-i\theta})$ use $\theta=\pi+\tau+\delta$, $|\delta|\le0.003$. The occupied upper matrix of $f_m$ is $e^{-3i\tau/2}(I+e^{-i\tau}T_q)/2$ and $X=-1$ on this state. Only the comparison and its first correction need be diagonal here.

For $k=0,1$ form $V=\boldsymbol\sigma\cdot(A_1 w_2,-A_1 w_1,B_1u)T_q^k$. Use $(A_1,B_1)=(1,-1)$ with weight $\sin\tau$ and $(2/3,4/3)$ with weight $-3\sin\tau/8+\sin(3\tau)/8$. After spatial differentiation on the **whole** sphere, the upper spin entry and its spatial Dirac derivative on the axis are
$$
 V_{11}=B_1u e^{ik\theta},\qquad
 (D_{\rm sp}V)_{11}=[i(2A_1-B_1)t+(-2A_1+\tfrac32B_1(2k-1))u]e^{ik\theta}.
$$
The entry's constant part is $c=ik(2A_1+B_1)/4$. The rest belongs to harmonic degree $k+1$. Since $D_{\rm sp}^2+D_{\rm sp}=-\Delta+3/4$, the parts indexed by frequencies $\Omega=0,k+3,-k-1$ in the $e^{3i\tau/2}$ frame are
$$
 V_0=c,\quad V_{k+3}=\frac{(D_{\rm sp}V)_{11}+3c/2+(k+5/2)(V_{11}-c)}{2k+4},
 \quad V_{-k-1}=V_{11}-c-V_{k+3}.
$$
For each weight $w_m\sin(m\tau)$ sum
$$
 -\frac{v_0}{4}\sum_{\Omega,\,j=\pm1} j w_m V_\Omega e^{i\Omega\tau}
                    \int_0^\tau e^{i(jm-k-\Omega)z}\,dz .
$$
The [independent test](../tests/test_systems_cycle_rank.py) generates the signed current, differentiates spatial polynomials, and evolves Maxwell and the driven Dirac equation directly. It also checks the earlier fourth-order limit.

## Force a zero without assuming axial symmetry of the solution

Rotate the true upper matrix by $e^{iE_1\tau}$. Its free first entry is
$$
 p-q e^{i(\delta+(1-\omega)\tau)},\quad
 p=\tfrac12\sqrt{(1+s)(1+\mu_0/E_1)},\quad
 q=\tfrac12\sqrt{(1-s)(1+\mu_0/E_2)} .
$$
Here $0.000021<p-q<0.000038$ by dividing the difference of squares by $p+q$. The extra angle is below $5\cdot10^{-8}$. The free real increase above the gap is below $0.0000023$ and the imaginary magnitude at either angular edge exceeds $0.00149$ with sign opposite to $\delta$.

The other diagonal entry has free phase $-(1+\omega)\tau-\delta$. Its magnitude stays above 0.05 after both corrections, by bounding the sine on this interval. Eliminate this entry from the determinant by taking the first entry minus the off-diagonal product divided by the second entry. Only $r$ contributes to the off-diagonal entries. The elimination costs at most $0.00015^2/0.05$. Rotating $l$ from its computational frame costs less than $4\cdot10^{-10}$. Together these cost less than $0.0000005$.

Evaluate the correction by complex balls at 112 bits on the boundary. Its real part is above $-0.0000005$ at the early time and below $-0.000203$ at the late time on a grid spaced 0.00025 in offset. At the angular edges its imaginary magnitude is below 0.00042 on a grid spaced 0.02 in time. The angular derivative is bounded by $2L_0T^2$ by the trigonometric degree-two bound. Along the moving ray use $6L_0T^2+2L_0T$ from angular motion, generator norm at most four in the rotating frame and the forcing. Apply each bound over half a grid step.

After all errors the reduced scalar has positive then negative real part on the two time faces and opposite imaginary signs on the angular faces, with margins greater than $10^{-5}$. The two-dimensional intermediate value theorem on the rectangle gives an interior zero. Thus the original matrix loses rank. No continuation through this event is assumed. Keeping the same winding defined throughout recovery requires escaping at least one hypothesis **before this obstruction**, and merely leaving the bounds is insufficient to demonstrate protection.
