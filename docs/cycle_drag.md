# How much energy does the observed rhythm require?

[Study](BHSM_CYCLE_TEST.md) · [Allowed angular sources](cycle_source.md) · [Flight identity](organize_flow.md#what-a-repeating-flow-must-do) · [Calculation](../src/bhsm/systems/cycle_drag.py) · [Independent checks](../tests/test_systems_cycle_test.py)

**Even a slowly changing train of pulses cannot retain a nonvanishing local twice-per-flight component forever on a finite mixing budget.** This section treats arbitrary time dependence first, then calculates the least work needed if that component is maintained periodically.

The premises are the existing optical equations at any fixed finite angular degree, a flexible layer of positive inertia on one meridian, $T=2\pi$ and $0<\epsilon<1$. The argument uses angular momentum density $J$ of the charged pair and electromagnetic field. It assumes no prescribed sign of charge or circulation. Pressure can act on the pair. The second angular population can respond without reflection. Both affect the source. Only the first direction is needed in the proof.

## A constraint without assuming convergence

Use $w=w_1$, incoming mismatch $g$, $q=1-2\epsilon$, relative velocity $v$ and $\Delta f=f(t)-f(t-T)$. Define a sliding coefficient
$$
 \mathcal D f(t)=\frac1T\int_0^T e^{2ia} f(t-a)\,da,\qquad
 (\partial_t-2i)\mathcal D f=\Delta f/T .
$$
Its modulus is the absolute positive second Fourier coefficient in the most recent flight. Here and in the power calculation an oscillation is $z e^{int}+\bar z e^{-int}$, so $|z|$ is half the peak amplitude.

Suppose the time integral of the angular loss $2\epsilon(1-\epsilon)\|g\|_\nu^2/T$ is finite. This follows on any unpowered trajectory whose live energy is bounded below, including a bounded smooth orbit in the retained variables. A lower bound over the entire signed extension is [unavailable](organize_cost.md). We use only a bound along the motion. Assume the usual locally finite energy and regularity for the equations below. All statements about square integrability in time may discard a finite starting interval.

**Step 1.** The previous [flight identity](organize_flow.md#what-a-repeating-flow-must-do) is
$$
 g(t)-qg(t-T)=-U\Delta v(t)-\int_0^T k'(a)^T w(t-T+a)\,da .
$$
The two terms on the right use independent columns. The constant-age projections of $U=u e^T$ are independent while the derivative uses only nonconstant harmonics. Each degree has its own independent sine and cosine columns at frequency two. At fixed truncation the finite Gram has a bounded inverse on this span. Thus $\Delta v$ and $W=\mathcal D w$ are both square integrable in time.

**Step 2.** The material cannot hide a persistent component at this same frequency. Put $V=\mathcal D v$, $R=\Delta v/T$ and $P=\mathcal D p$, where $p$ is the impulse rate per unit inertia, a bounded linear map of $g$. The layer equations $v'=-\Lambda^2 x+p$ and $x'=v+Cw$ give
$$
 V'=2iV+R,\qquad
 (\Lambda^2-4)V=-\Lambda^2 CW-2iR+(P-R)' .
$$
The diagonal entries $\Lambda_l^2=4l(l+3/2)$ skip 4, including the rigid entry zero. A derivative on the right need not be square integrable. To avoid assuming it, choose a smooth $\eta$ supported inside $(0,1)$ of integral one and convolve in time with $K(s)=e^{2is}\eta(s)$. The derivative then falls on the kernel and $K*V$ is square integrable. Direct integration of the first equation gives
$$
 V(t)-(K*V)(t)=\int_0^1\eta(a)\int_0^a e^{2is}R(t-s)\,ds\,da .
$$
This too is square integrable by the integrable convolution bound. Hence $V$ has finite squared integral.

**Step 3.** The sky characteristic from the latest departure is
$$
 h(a,t)=U v(t-a)+qg(t-a)-\int_0^a k'(r)^T w(t-a+r)\,dr .
$$
Applying $\mathcal D$ gives a square-integrable history in time and bulk norm since age lies in $[0,T]$. The first angular constraint $J/\sqrt{2Z}=A^{-1}w-\langle k h\rangle-IC^Tv$ now yields
$$
 \boxed{\displaystyle \int_{2T}^\infty \|\mathcal D J(t)\|^2dt<\infty .}
$$
If $J$ is bounded, the derivative identity makes $\mathcal D J$ Lipschitz, hence $\mathcal D J(t)\to0$. If $J$ is also uniformly continuous, $(\mathcal D J)'$ is uniformly continuous and tends to zero by averaging over a short interval. Consequently $J(t)-J(t-T)\to0$ too. This permits a slow drift between successive profiles.

The multiplier on a tone $e^{i\omega t}$ is $e^{-i(\omega-2)T/2}\operatorname{sinc}((\omega-2)T/2)$ with $\operatorname{sinc}(x)=\sin(x)/x$. A fixed small detuning cannot rescue the beat. The only zeros occur at other integer frequencies. This also rules out nonzero long-time Fourier averages at frequencies with nonzero multiplier for bounded $J$, by moving the finite convolution through the average and bounding endpoint terms. No estimate of the decay time follows.

## A sharp price for maintaining the second harmonic

This is a separate **periodic forcing comparison**. The first-plane material and sky return after a flight, and a source supplies the required work. Let $n=2$, $Q$ be the face Gram, $P_m$ the [age columns](cycle_source.md) so $k(a)^T=\sum_m P_m e^{ima}$ in face coordinates. All following maps act on the unknown field coefficient $w_n$. The integrated return and material impulse fix the incident gap, acceleration and velocity maps
$$
 G=\frac{inT}{1-q}P_{-n},\qquad
 F=\frac{1-q}{TI}U^T QG,\qquad
 V=(n^2-\Lambda^2)^{-1}(\Lambda^2 C-inF).
$$
Here $U$ also denotes the matrix of the material functions in the same label basis. The departure value is $UV+qG$. Solve the age equation directly. With $H_m=-mP_m/(n+m)$ for $m\ne-n$ and $H_*=UV+qG-\sum H_m$, the sky per unit field is
$$
 h_n(a)=\sum_{m\ne-n} H_m e^{ima}+ e^{-ina}(H_*+inaP_{-n}).
$$
The term linear in age gives exactly the required contact jump. Projecting on $k$ gives
$$
 M=P_{-n}^\dagger Q(H_*+inT P_{-n}/2)
 +\sum_{m\ne-n}P_m^\dagger Q\left(H_m-\frac{n}{n+m}P_{-n}\right),\qquad
 L=A^{-1}-M-IC^TV .
$$
Thus $J_n=\sqrt{2Z}Lw_n$. The work over one period is the integral of $w^T\dot B$ with $B=J/\sqrt{2Z}$. The contact loss is the integral of $2\epsilon(1-\epsilon)\|g\|_\nu^2/T$. Their equality gives the matrix identity
$$
 inT(L-L^\dagger)=(1-q^2)G^\dagger QG>0 .
$$
Strictness follows from the independence of the $P_{-2}$ columns. Hence $L$ is invertible. The implementation checks the identity and the tests independently integrate the complex age equation at four reflection fractions.

Write $D=(L^{-1})^\dagger(1-q^2)G^\dagger QG L^{-1}/(2Z)$. Orthogonality in time makes each frequency contribute nonnegative cost. At given spatial degree-one source coefficient $z=J_{n,1}$,
$$
 E_{\rm cut}\ \ge J_n^\dagger D J_n\ \ge\
 \frac{|z|^2}{(D^{-1})_{11}} .
$$
The second equality case has $J_n=z D^{-1}e_1/(D^{-1})_{11}$. This optimizes over all other spatial currents, including their phases. A pure tone with this source attains equality in the driven first subsystem. The transparent and charged equations may impose additional conditions. The same bound applies per flight on average over any integer number of flights of a periodic response, by projecting onto frequency two over that full period.

| Angular degree | Minimum cost per squared amplitude | Cost for degree one alone |
|---:|---:|---:|
| 3 | 0.000695144 | 0.000699316 |
| 5 | 0.000694774 | 0.000699366 |
| 7 | 0.000694640 | 0.000699373 |
| 9 | 0.000694570 | 0.000699375 |

These values use $I=1/48$ and $\epsilon=1/4$. At the saved winding-five sixth-flight coefficient 5.97422 the periodic comparison costs at least **0.02479** per flight. Actual transient first-plane loss there was 0.03081. During a transient previously stored energy can flow in either direction, so this comparison is **not** a lower bound on each transient flight. In the first saved flight the periodic price already exceeds the observed loss. The sliding theorem above handles the long-time question without that substitution.
