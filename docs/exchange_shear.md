# The shear work needed to keep a pressure rhythm

[Level exchange](BHSM_LEVEL_EXCHANGE.md) · [Earlier zero-loss conditions](cycle_shear.md) · [Angular work](cycle_drag.md) · [Calculation](../src/bhsm/systems/exchange_shear.py) · [Independent checks](../tests/test_systems_exchange_shear.py)

**The shear work in a repeating one-trip response depends on only two pressure combinations.** Over trips 37 through 288, applying this formula separately to each saved pressure window gives a sum 0.17% above the shear loss in the evolving system. The individual differences go both ways. The actual motion carries information from one trip into the next.

This calculation uses the existing continuous-age model, two reflected shear components, fixed optical flight time $T=2\pi$, isotropic ray weights and one meridian with $0<\epsilon<1$. The prescribed-pressure comparison asks how much work that subsystem alone would need. The pressure in the coupled motion comes from the charged pair and electromagnetic field.

## What has to be supplied?

Use positive complex coefficients $P_{j,n}=T^{-1}\int_0^T e^{-int}P_j(t)\,dt$ of the raw pressure derivatives for shear degrees $j=0,2$. A real oscillation includes the conjugate negative frequency. Define the two complex differences
$$
 \delta_2=P_{2,2}+\frac{\sqrt{14}}{504}P_{0,2},\qquad
 \delta_4=P_{2,4}-\frac{\sqrt{14}}{756}P_{0,4}.
$$
At the saved quarter reflection the **exact loss per flight on the periodic response** is, with coefficients rounded,
$$
 E_s=0.00004838780735\,|\delta_2|^2+0.0001760384665\,|\delta_4|^2.
$$
The combinations include the relative phases. The previously derived pressure ratios are the null directions of this quadratic cost. All other integer harmonics, including the mean, contribute zero shear loss in the periodic response. The angular, diagonal, charged and field equations impose separate requirements.

## Derive the complex response

Follow the [same transport and shear equations](cycle_shear.md#what-the-cut-can-detect). Use $q=1-2\epsilon$, scaled displacement $a$, incoming trace $g=\ell(T)$ and age $r$. Put $K(r)^T=\sum_m F_m e^{imr}$, where the columns of $F_m$ are functions on the cut labels, $m=0,\pm2,\pm4$. Products with a dagger include integration in the normalized face measure. At a positive temporal harmonic $n$ suppress the temporal subscript on $a,g$. Let $S=F_{-n}$, zero outside the retained harmonics. The characteristic of $\ell=h+K^Ta$ gives
$$
 \ell(r)=e^{-inr}\left(qg+in\int_0^r e^{ins}K(s)^Ta\,ds\right),
 \qquad g=\frac{inT}{1-q}Sa .
$$
If $n\ne2,4$ the cut has no mismatch. The [earlier inversion](cycle_shear.md#uniqueness-and-recovery-with-a-given-source) supplies the unique lossless response, even near harmonic seven. At zero frequency $\ell=0$.

For $n=2,4$ the resonant term of the integral is $rSa$. Projecting $h$ onto age harmonics gives
$$
 h_m=-\frac{mF_m+nS}{n+m}a\quad(m\ne-n),\qquad
 h_{-n}=\left(\frac{inT(1+q)}{2(1-q)}-1\right)Sa
          -\sum_{m\ne-n}\frac{nF_m}{n+m}a .
$$
Only the five retained $h_m$ enter the pressure moment. Inserting the expressions in the strain equation yields
$$
 \left[\begin{pmatrix}44/5&0\\0&244/5\end{pmatrix}-n^2\mathbf1
 +\left(\frac{inT(1+q)}{2(1-q)}-1\right)S^\dagger S
 -\sum_{m\ne-n}
 \frac{mF_m^\dagger F_m+n(F_m^\dagger S+S^\dagger F_m)}{n+m}
 \right]a=-\sqrt\gamma P_n .
$$

Here $S$ has only its degree-two column. Write $f_m$ for the degree-two column of $F_m$. The norms $\|f_m\|^2$ in order $|m|=0,2,4$ are $8/35,4/21,2/21$. The degree-zero column is constant in age and its face product with $f_{-n}$ is $c=\sqrt{14}/105$. The needed products $f_m^\dagger f_{-n}$ follow by expanding the [two shear polynomials](cycle_shear.md#what-the-cut-can-detect) with the same face measure.

| $n$ | $m=-4$ | $m=-2$ | $m=0$ | $m=2$ | $m=4$ |
|---:|---:|---:|---:|---:|---:|
| 2 | $32/3003$ | $4/21$ | $232/15015$ | $82/3003$ | $6/1001$ |
| 4 | $2/21$ | $32/3003$ | $74/5005$ | $6/1001$ | $20/3003$ |

The first row of the strain matrix is $(44/5-n^2,-c)$. The lower left entry is also $-c$. Eliminate degree zero to get
$$
 z_n a_{2,n}=-\sqrt\gamma\,\delta_n,\quad
 \operatorname{Re} z_2=\frac{4780445}{108108},\quad
 \operatorname{Re} z_4=\frac{5302285}{162162},\quad
 \operatorname{Im} z_n=\frac{4T}{21}\frac{1-\epsilon}{\epsilon}.
$$
The positive imaginary part gives invertibility. Squaring the trace, integrating the two conjugate harmonics and using the exact cut loss rate gives
$$
 E_{s,n}=(1-q^2)\|g_n\|^2
 =\frac{2nT\gamma\,\operatorname{Im}z_n}{|z_n|^2}|\delta_n|^2 .
$$
The same expression follows by integrating the work $-\sqrt\gamma\,P^T\dot a$. The tests independently integrate the characteristic for four reflection fractions and compare both expressions. The scale $\gamma$ is inherited from the [optical convention](../src/bhsm/systems/binding_contact.py).

Orthogonality in time makes the sum exact for any smooth one-flight periodic pressure. Piecewise smooth windows also give a finite-energy periodic response by Fourier approximation. The large integer harmonics have strain of order $|P_n|/n^2$ and uniformly bounded age transfer from strain. Solution differences at the same pressure satisfy the unforced shear equations and settle by the earlier energy argument. Their integrated loss is finite, so the long-run mean cost per trip is the periodic value. For a pressure repeating over several flights the two integer lines give a sharp lower bound on the mean per trip. Additional frequencies can dissipate too.

## What can be said without assuming a period?

**A long-window bound.** Suppose the shear displacement, velocity, bulk intensity norm and pressure stay bounded. Use a single Fourier coefficient at each of $n=2,4$ over an entire interval of $N$ flights, normalized by $NT$. Denote the resulting differences by $\delta_n^{(N)}$ and the exact coefficients above by $k_n$. Then
$$
 \frac{\text{shear loss over the interval}}{N}
 \ \ge\ \sum_{n=2,4} k_n|\delta_n^{(N)}|^2-O(N^{-1}).
$$
Indeed the age equation for the window coefficient acquires the extra source $-\Delta h/(NT)$ from the two time endpoints, taking phase relative to the start. The strain equation acquires $-(\Delta\dot a+in\Delta a)/(NT)$. The characteristic integral of the first is bounded in face norm by Cauchy–Schwarz on the fixed age interval. The two finite harmonic inverses then give the same trace formulas up to $O(N^{-1})$. Project the loss onto the two positive frequencies and their conjugates by Bessel's inequality. A periodic drive attains equality without endpoint corrections. Taking magnitudes separately on each flight loses the inter-flight phases needed for this bound.

**A sliding test for finite total loss.** Assume instead that $P$ is bounded and that the total shear loss over the future is finite. Take a locally finite-energy solution regular enough for the characteristic formulas, with derivatives below understood distributionally. The following result needs no convergence assumption on the pressure. Define
$$
 \mathcal D_n f(t)=T^{-1}\int_0^T e^{inr}f(t-r)\,dr,\qquad
 (\partial_t-in)\mathcal D_n f=\frac{f(t)-f(t-T)}{T}.
$$
With $d_n=44/5-n^2$ we obtain
$$
 \boxed{\mathcal D_n(P_2+c P_0/d_n)(t)\longrightarrow0,\qquad n=2,4 .}
$$

1. Finite total loss gives $g\in L^2$ in time and face norm. In the [one-flight identity](cycle_shear.md#what-the-cut-can-detect) the independent face columns therefore make $a(t)-a(t-T)$ square integrable. They also make the frequency 2 and 4 integrals of $\dot a_2$ square integrable. Integration by parts shows that $U_2=\mathcal D_n a_2$ is square integrable for either $n$. Set $U=\mathcal D_n a$ and $R=(\partial_t-in)U$. Both components of $R$ are square integrable. These statements can discard a finite starting interval.
2. Transport from the most recent departure gives
$$
 h(r,t)=qg(t-r)-K(0)^Ta(t-r)
          -\int_0^r K'(s)^Ta(t-r+s)\,ds .
$$
Apply $\mathcal D_n$. All terms involving $g$ or $U_2$ are square integrable in time and bulk norm. The remaining term is $-K_0 U_0(t-r)$ because the degree-zero symbol $K_0$ is age independent. Integrating $(\partial_t-in)U_0=R_0$ replaces $U_0(t-r)$ by $e^{-inr}U_0(t)$ up to another square-integrable remainder. Consequently $\langle K\mathcal D_n h\rangle=(0,-cU_0)^T$ up to such a remainder.
3. In the filtered strain equation substitute $U''=-n^2U+inR+R'$. Add $c/d_n$ times the first row to the second. The $U_0$ terms cancel, so the boxed expression is a sum $f+b'$ with $f,b\in L^2$ on the tail. Each fixed smooth compactly supported time convolution therefore lies in $L^2$ by moving the derivative to the kernel. The unfiltered pressure is bounded, so the boxed expression is Lipschitz by the sliding derivative identity. Each smoothed version is also Lipschitz and tends to zero. Smooth approximate identities converge uniformly to the Lipschitz expression, proving the limit.

If both pressures are also uniformly continuous, the derivatives of the two sliding differences are uniformly continuous and tend to zero by averaging over a short interval. The derivative identity and $c/d_2\ne c/d_4$ then imply $P(t)-P(t-T)\to0$ componentwise. This permits slow changes from flight to flight and gives no rate. A finite total loss follows for an unpowered trajectory with live energy bounded below. Boundedness of the entire signed extension is not assumed.

## Check the saved flights

The [record](../artifacts/systems/recurrence_history.json) saves the two absolute pressure differences and integrated shear loss on each trip. No trajectory is rerun. Each hypothetical comparison repeats just that trip's pressure indefinitely, retaining no previous transient. The sums below are diagnostics of the measured pressure histories. Only the actual column belongs in the evolving energy ledger.

| Trips | Actual shear loss | Sum of independent periodic costs | Trips with larger periodic cost |
|---|---:|---:|---:|
| 37–144 | 0.00886341 | 0.00898313 | 98 of 108 |
| 145–288 | 0.00952962 | 0.00944156 | 50 of 144 |
| 37–288 | 0.01839303 | 0.01842469 | 148 of 252 |

The ratio on individual trips ranges from 0.94765 to 1.05328. Of the summed periodic costs, 0.01701505 comes from frequency two and 0.00140964 from frequency four. Agreement of the sums partly reflects cancellations. The response is calculated in optical units and supplies no physical conversion or additional source of energy.
