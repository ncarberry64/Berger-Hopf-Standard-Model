# What must fade on a finite energy budget?

[Level exchange](BHSM_LEVEL_EXCHANGE.md) · [Energy bound](exchange_budget.md) · [Shear cost](exchange_shear.md) · [Angular cost](cycle_drag.md) · [Allowed angular sources](cycle_source.md)

**Every sliding one-flight window must approach the allowed angular and shear relations.** The statement covers all seven retained angular resonances together. It does not assume a repeating charged state or require that the limiting waveform be unique.

## Scope of the result

Consider any global continuation of the closed optical equations on the saved side of the [energy barrier](exchange_budget.md#prevent-a-false-escape-to-large-fields). Keep unit norm in both mass blocks combined, winding five, radial order ten, angular degree seven, all four tensor modes, $I=1/48$, quarter reflection and $T=2\pi$. The first angular inventory includes the material momentum. The second population retains its rigid orbit means. Diagonal tensor orbit means stay zero. The applied stress is the full charged and electromagnetic stress. There is no external work.

Assume locally finite-energy skies with the characteristic traces and integrated work law of the [material equations](preparation_dynamics.md), and locally absolutely continuous finite coordinates satisfying their equations. Work modulo the rigid angle. The proof is conditional on this model and the finite matrix bounds in the energy study. It requires no uniform estimate as the number of retained modes increases.

For any history write
$$
 f_n(t)=\mathcal D_n f(t)=T^{-1}\int_0^T e^{inr}f(t-r)\,dr,\qquad
 \Delta f(t)=f(t)-f(t-T).
$$
Use $J$ for the seven angular moments of the pair and field, and $P_0,P_2$ for the two shear pressures. Denote by $D_n$ the positive semidefinite one-flight angular work matrix defined below. For the two [shear coefficients](exchange_shear.md#derive-the-complex-response) $k_2,k_4>0$ put
$$
 \delta_2=(P_2)_2+\frac{\sqrt{14}}{504}(P_0)_2,\qquad
 \delta_4=(P_2)_4-\frac{\sqrt{14}}{756}(P_0)_4.
$$
Then
$$
 \boxed{\displaystyle
 \sum_{n=2,4,\ldots,14} J_n(t)^\dagger D_n J_n(t)
       + k_2|\delta_2(t)|^2 + k_4|\delta_4(t)|^2
 \ \longrightarrow\ 0 .}
$$
Each term is the cost of sustaining that Fourier component in the periodic comparison. The actual loss in a transient window is computed from its incident traces. Equality between those two accounts during a transient is unnecessary.

## The energy bound supplies the required regularity

The Maxwell radius stays below nine by continuity. The [connected lower bound](exchange_budget.md) then gives live energy $H\ge -53-0.111$. Write $g$ for the first angular mismatch and $g_s$ for the incident shear trace of the transported intensity plus strain. Since
$$
 H(t_0)-H(t)=\frac{2\epsilon(1-\epsilon)}{T}
 \int_{t_0}^{t}(\|g\|_\nu^2+\|g_s\|_\nu^2)\,ds ,
$$
both traces belong to $L^2$ in time and face norm. In particular the actual loss in any fixed-length sliding window tends to zero. Pointwise decay of the traces is not used.

The norm and radius bound all charged and Maxwell coordinates, hence $J$ and $P$. At fixed charged data the [positive environmental squares](organize_flow.md#what-the-environment-can-restore) bound the departure from the minimizing environment. The minimum is bounded below and its coordinates are bounded on the retained charged set. Thus both sky norms, both angular fields, all relative material velocities, nonrigid material displacements, strains and strain rates are bounded. This controls the right sides of the charged and Maxwell equations, so $J$ and $P$ are uniformly continuous.

Write $w=w_1$ for the contacting field, $h=h_1$ for its sky, $v$ for the material relative velocity and $q=1-2\epsilon$. The material impulse is a bounded linear map of $g$. Integrating transport against the age symbol $k$ gives
$$
 \partial_t\langle kh\rangle
   =\langle k'(h+k^Tw)\rangle
     -\frac{1-q}{T}\int k(0)g\,d\nu .
$$
Here angle brackets average in age and face measure. The bounded bulk term and square-integrable boundary term give a uniform modulus of continuity of order $O(s+\sqrt s)$ on intervals of length $s$. The same estimate holds for $v$, and hence for $w=A(\langle kh\rangle+J/\sqrt{2Z}+IC^Tv)$. This step avoids assuming compactness of arbitrary sky histories.

## Recover the contacting angular response

The [one-flight identity and column independence](organize_flow.md#what-a-repeating-flow-must-do) show that $\Delta v$ and every $(w_j)_{2m}$ with $1\le m\le j\le7$ are square integrable on the time tail. Indeed the return difference of $g$ determines their coefficients through a fixed finite Gram matrix. The material columns have independent constant-age parts and the flight derivative has none. All these quantities are uniformly continuous, so they tend to zero. For any integer $n$,
$$
 (\partial_t-in)f_n=\Delta f/T .
$$
In particular $\mathcal D_2 w$ tends to zero in every spatial row. Its derivative is uniformly continuous by this identity and tends to zero by averaging over a short fixed interval and then shrinking that interval. Thus $\Delta w\to0$.

Let $V=\mathcal D_n v$, $W=\mathcal D_n w$ for a fixed positive integer $n$. For nonrigid modes integrate $\Delta\dot v=-\Lambda^2\Delta x+\Delta p$ over any fixed short interval, where $p$ is the impulse per inertia. The endpoint differences of $v$ vanish and the integral of $\Delta p$ tends to zero by its $L^2$ tail. Uniform continuity of $x$ gives $\Delta x_l\to0$ for $l\ge1$. Applying the sliding identity to the two layer equations gives
$$
 V_l=\frac{\Lambda_l^2}{n^2-\Lambda_l^2}(CW)_l+o(1),\quad l\ge1,
 \qquad V_0=o(1).
$$
The rigid statement follows directly from $\dot v_0=p_0$ and $\Delta v_0\to0$. No return of the rigid position has been assumed. There are no positive integer layer resonances.

For $f=w,v$ the same identity now gives $f_n(t-b)=e^{-inb}f_n(t)+o(1)$ uniformly for $0\le b\le T$. The [departure characteristic](cycle_drag.md#a-constraint-without-assuming-convergence) yields in bulk norm
$$
 \mathcal D_n h(a,t)=e^{-ina} UV
   -\int_0^a e^{-in(a-r)} k'(r)^T W\,dr+o(1),
$$
where $U=u e^T$ on the face. The omitted $q\mathcal D_n g(t-a)$ goes to zero by the square-integrable trace tail. In particular the age wave at $-n$ is fixed by the departure, even when the field has no resonant component. Dropping this wave would change the high spatial rows of the current.

At $n=2,4,\ldots,14$ let $E$ include the first $n/2-1$ spatial coordinates. We proved $W=EE^TW+o(1)$. Substituting the preceding sky and velocity into the contacting angular constraint gives the [lossless source map](cycle_source.md#from-a-permitted-field-to-the-required-source)
$$
 J_n/\sqrt{2Z}=R_n E^TW+o(1),\qquad
 J_n-R_n(E^TR_n)^{-1}E^TJ_n\longrightarrow0 .
$$
At $n=2$ the active set is empty, so the statement is $J_2\to0$. Higher resonances allow nonzero low rows with the remaining source rows determined by them. The computation recovers the contacting response. The transparent field has its own translating waves. Its instantaneous value, the full spatial differential and the charged column cannot be reconstructed from this constraint alone.

## Why this is exactly the vanishing cost test

At each of the seven even frequencies use the [periodic transfer equations](cycle_drag.md#a-sharp-price-for-maintaining-the-second-harmonic) with that value of $n$. Write $L_n W=J_n/\sqrt{2Z}$ for the driven harmonic equation, $G_n W$ for the incident mismatch and $Q$ for the face Gram. The work identity gives
$$
 inT(L_n-L_n^\dagger)=(1-q^2)G_n^\dagger QG_n .
$$
The trace map is $G_n=inT P_{-n}/(1-q)$ in the age Fourier notation of the angular source study. Independence of the resonant columns gives $\ker G_n=\operatorname{ran} E$ in face norm. If $L_n W=0$ the work identity forces $W=Ez$. On these columns $L_n E=R_n$, and $E^TR_n$ is positive definite for a nonempty active set by the [flexing estimate](cycle_source.md#why-the-inversion-is-valid). Thus $L_n$ is invertible even though the loss matrix may be singular. Consequently
$$
 D_n=\frac{1-q^2}{2Z}(L_n^{-1})^\dagger G_n^\dagger Q G_n L_n^{-1},
 \qquad \ker D_n=\operatorname{ran} R_n .
$$
The ranks are $7,6,\ldots,1$. The sliding source relations therefore imply the vanishing angular sum. The [sliding shear argument](exchange_shear.md#what-can-be-said-without-assuming-a-period) applies because $P$ is bounded and $g_s$ is square integrable. It gives both $\delta_n\to0$ and completes the proof.

**What can still change?** Uniform continuity and the sliding derivative identity give $\Delta J\to0$ from $J_2\to0$. Applying the same argument to the two independent pressure combinations gives $\Delta P_0,\Delta P_2\to0$. Slow drift between successive profiles remains possible. These necessary conditions neither prove convergence to a fixed cycle nor guarantee that an allowed source can be produced by the charged equations. They impose no damping theorem on transparent motion and no perpetual sign guarantee on the half-region charge.
