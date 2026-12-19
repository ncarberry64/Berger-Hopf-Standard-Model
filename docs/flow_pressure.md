# Can returning flow remove both pole defects?

[Parent flow and support](BHSM_FLOW_SUPPORT.md)

**Redistributing a current of one sign leaves a linear field at a pole. Adding a purely odd return can fix one pole only.** A more general return can satisfy both pole conditions in a static inverse calculation, but it needs much more local current than the saved probability supplies under unit transmission. The example below keeps the total current and projected field fixed.

Two conditions need separate checks. A regular angular one-form on a four-ball cannot have a linear coefficient in the pole distance. Independently, the incremental radial pressure per depth must vanish quickly enough for division by the physical volume. The second test includes work done on the material carrying the state.

## What changes in this calculation

Keep the fixed round geometry and the material variation of the previous pressure test. Write $0\le x\le\pi/2$, $s=\sin x$, $c=\cos x$, $t=\tan x$, $\rho=\pi/2-x$, and

$$
 F=(2x+\sin 2x)/\pi,\quad \tau=F'=4c^2/\pi,\quad
 \Lambda=1-F^2,\quad p=\Lambda c,\quad V=4/c^2,\quad k=F/\tau .
$$

Integrals below use the average of the two cap integrals, with each $x$ measured outward from the median. This equals a single folded integral on the even branch. The field coefficients $C_i=8\pi^2,40\pi^2/3$ already include both caps. For asymmetric profiles a symmetric material variation tests the **mean** of the two pole coefficients. Failure of this test excludes regularity at both.

Let $P=\tau g(F)$ be a nonnegative normal probability, $\zeta=\int P/c$, $\beta=P/(\zeta c)$. Allow the angular connection to be read with a different signed transmission $T_i(F)$,

$$
 j_i=\beta T_i,\qquad q_i=\int j_i u_i,\qquad
 d_i=D_i j_i,\qquad D_i=\partial H_m/\partial q_i .
$$

The original observation has $T_i=1$. The signed test uses the same positive normalization in every reading. It transports $g$ and $g T_i$ on the material labels under a material variation. They may differ between caps. The pressure result depends on that transport rule. An independently evolving normal state has its own work term. No term selecting $T_i$ has been derived. In the inverse example we also require $\int j_i=1$, so the signed part added to the original reading integrates to zero.

The static field equation with the old energy normalization is

$$
 C_i L u_i=-d_i,\qquad L v=-(p v')'+pVv .
$$

Use finite energy, continuous fields and matched flux across the median. To discuss regular tips assume $g,gT_i=O(\rho^6)$ or faster there, with a regular expansion in pole distance. The saved probability and the smooth inverse example satisfy this restriction.

## Two independent linear coefficients

For $Lv=j$ split the solution and source into even and odd components. For each parity solve $L\phi=0$ with initial values $(\phi,\phi')=(1,0)$ or $(0,1)$ at the median. Both tests are positive for $x>0$, since $(p\phi')'=pV\phi$. Near the pole $p\sim\kappa\rho^4$, $\kappa=8/(3\pi)$. The exponents solve $a(a+3)=4$, giving $1,-4$. The growing test has $\phi\sim b\rho^{-4}$ with $b>0$ because the other homogeneous branch tends to zero. For each matching parity the finite energy response has $v\sim a\rho$ when its linear coefficient is nonzero. Integration of the Wronskian gives

$$
 5\kappa b\,a=\int_0^{\pi/2}\phi j\,dx .
$$

The forcing is $O(\rho^7)$, so after the linear term is removed its particular response begins at order at least five. The actual two linear coefficients are $a_{\rm even}\pm a_{\rm odd}$. Both parity tests must vanish. For a nonzero one-sign load the even test has a strict sign, regardless of the normal distribution. A strictly odd correction cannot change that test. Even passing both tests does not guarantee smooth Cartesian extension. The inverse fields below have the stronger form $c^6$ times a polynomial in $c^2$.

## Material work and the cost of a return

Let $\Pi=2P_t+P_l$ be the intrinsic matter pressure trace at fixed canonical state. Define $A=\int\beta kt>0$ for a probability of positive spread. In the material variation at fixed spatial metric the effective radius is proportional to $1/\zeta$. Thus

$$
 \delta H_m=(\Pi-\sum_i D_iq_i)\delta\log\zeta+
 \zeta^{-1}\sum_iD_i\,\delta\!\int \tau g T_i u_i/c .
$$

Use $\delta(\tau h)=[h(F)\delta F]'$ on each side. Integration by parts in the normalized material variation gives the pole moment by weighting the derivative of the spatial reading by $F h$. For $1/c$ this yields $A$ after normalization. For $u_i/c$ it gives $\int j_i k(u_i'+t u_i)$. Including the field variation, the mean coefficient of $\rho^2$ in the radial pressure is $-4M/\pi$, where

$$
 M=A\Pi+\sum_i\left[
 A C_i\int p(u_i'^2+Vu_i^2)
 + C_i\int F^2c(u_i'^2+Vu_i^2)
 + \int d_i k(u_i'+t u_i)\right].
$$

Here $\sum_i D_i q_i=\sum_i\int d_i u_i$ was eliminated using the static field equation. With $T_i=1$ and $g_0=15\Lambda^2/8$, integrating the last term by parts recovers the old covariance with $4F^2/\Lambda$. Separately normalizing a signed reading would generally change the first term inside the brackets. The inverse profiles also satisfy $\int j_i kt=A$, so the two normalizations agree for this particular pole test.

A bounded stress requires $M=0$ because physical volume per depth is of order $\rho^3$. Completing the two squares against $C_i F^2c$ and dropping only the nonnegative $A$ field energy gives a necessary condition valid for either parity,

$$
 \boxed{ M\ \ge\ A\Pi-
 \sum_i\frac1{4C_i}\int\frac{d_i^2}{\tau^2 c}
            (1+s^2/4)\,dx . }
$$

This expression applies directly to a changed probability and a changed signed source. For the saved observation $\beta_0=K\Lambda^2c$, $K=15/(2\pi\zeta_0)$, $\zeta_0=512(43264-3675\pi^2)/(11025\pi^5)$. If $|T_i|\le T$, the subtracted amount is less than $0.40\,T^2\gamma$, with $\gamma=\sum_i D_i^2/C_i$. Indeed $\Lambda\le c^3$ and $\int c^9=128/315$ give the coefficient ceiling $K^2\pi^2(5/4)(128/315)/64<0.40$. For $\beta_0/h\le\beta\le h\beta_0$ with $h\ge1$ and $\Pi>0$ the corresponding floor is $A_0\Pi/h-0.40\,T^2h^2\gamma$, where $A_0=0.1865778657\ldots$.

| Saved load | Lower bound on $M$ at $T=1$ and $h=1$ | Necessary $T$ above, rounded down |
|---|---:|---:|
| Electron | 0.55358 | 8.55 |
| Muon | 0.55259 | 8.55 |
| Tau | 0.39298 | 10.17 |
| Joint | 1.45485 | 5.19 |

These figures use the stored $\Pi,\gamma$. Even $h=2$ excludes cancellation with $T=1$ at those loads. If the state changes, recompute both quantities. A different material law or additional stress requires a fresh variation. The numbers bound local multipliers of the gauge derivative. They do not measure speeds.

## Can the saved particles supply the return?

The magnitudes can also be bounded **from the state**, without postulating unit transmission. Keep the saved radius $r=1$, the same normal probability per leg, $N$ occupied and $N$ subtracted normalized legs, and the [projected scalar gradient](coupled.md#common-preparation). Let $S=\sum z_f>0$. The archived loads have integrated electric derivative $2S$. On the [charged block](round_stress.md#keep-the-same-spinor-and-spatial-direction) the generators are $T_3=(Z-I)/4$ and $Y=-(3I+Z)/4$. The axial velocity has operator norm one. Each leg thus supplies at most $\beta_0/2$ in the weak channel, $\beta_0$ in hypercharge, and $\beta_0$ in their sum because $T_3+Y=-I$. Taking absolute values permits arbitrary local reorientation, even if the two legs would have to move independently.

If the two readings share one signed multiplier, the neutral scalar cancels from their sum. Then $2S|T|\beta_0\le 2N\beta_0$. This excludes the signed inverse below even without using the independent channel bounds. For separate readings keep the scalar current on its original profile with opposite signs and magnitude $tS\beta_0$. From the [static solution](joint_caps.md#the-shared-response-law), $t=Wa^2(w-b)/(4S)$ lies between 0 and $1/4$. Hence
$$
 |d_3|\le (N+S/4)\beta_0,\qquad |d_Y|\le (2N+S/4)\beta_0 ,
$$
$$
 M\ge A_0\Pi-0.40\left[\frac{(N+S/4)^2}{8\pi^2}
                 +\frac{(2N+S/4)^2}{40\pi^2/3}\right] .
$$

| Saved load | Common multiplier ceiling $N/S$, rounded up | Remaining moment floor for independent currents, rounded down |
|---|---:|---:|
| Electron | 1.000001 | 0.53795 |
| Muon | 1.001812 | 0.53695 |
| Tau | 1.415401 | 0.37539 |
| Joint | 1.109876 | 1.30703 |

Thus even the joint occupation cannot pay the pole pressure by redirecting this inventory of charged currents alone. This statement fixes the pressure trace, normalization and material variation. A new normal distribution, extra material stresses, an independent moving background or changes in lapse and geometry can alter the bound. The moment is a dimensionless coefficient of a near-pole expansion, not a measured pressure.

## A regular inverse test that crosses zero pressure

Can there be a mathematical obstruction for **every** signed transmission, even with no local bound? Keep the positive probability unchanged. Use one signed reading in both directions and start with a regular field $v$. Set $j=Lv$, $u_i=-D_i v/C_i$ and impose

$$
 \int j=1,\qquad \int jkt=A_0,\qquad
 E(v)=\int p(v'^2+Vv^2)=\int jv=\chi .
$$

Here $\chi$ is the old static gain. The three conditions preserve the integrated derivative, the normalization contribution and the static readings $q_i=-\chi D_i/C_i$. The field energy stays $\chi\gamma/2$. This keeps the old static matter equations. It need not preserve their propagation or linear stability. The remaining moment is $M=A_0\Pi+\gamma Q(v)$ with

$$
 Q(v)=A_0 E(v)+\int F^2c(v'^2+Vv^2)-\int (Lv) k(v'+t v).
$$

The pressure target $-A_0\Pi/\gamma$ lies between $-50$ and zero for each archived load. A continuous family of smooth fields reaches the entire interval. The following five functions are an inverse test space. Large powers concentrate the last two near the pole.

$$
 (1-s^{16})^3,\quad(1-s^{32})^3,\quad c^6,\quad c^6s^{1024},\quad c^6s^{2048}.
$$

All have the form $v=c^6 b(s)$ for an even polynomial $b$. In particular $j=O(\rho^8)$ and $j/\beta_0=O(\rho)$ at the pole. Once the moment vanishes the remaining tail of the material integrand is $O(\rho^4)$ or smaller, so its integral times $\tau$ contributes $O(\rho^7)$ per depth. The direct static gauge pressure is $O(\rho^{14})$. This removes the divergent incremental radial stress in this symmetric comparison.

Use the first two functions to lift any prescribed pair $(\int j,\int jkt)$ by a two by two solve. Call the lift of $(1,A_0)$ the base $v_0$. Subtract the lift of its own pair from any trial direction to obtain a tangent to both constraints. Use the third function for the first direction. For the second take the fourth minus the fifth times the ratio of their second observations, then apply the same subtraction. Normalize both in $E$. Their absolute energy inner product is below one, so their straight interpolation $w$ is never zero. With $l=E(v_0,w)$, $q=E(w)$ and $E(v_0)<\chi$, take

$$
 v=v_0+\frac{\sqrt{l^2+q[\chi-E(v_0)]}-l}{q}w .
$$

Endpoint interval evaluation gives $Q>0$ and $Q<-50$, uniformly for $0.365\le\chi\le0.39$. The continuum upper gain bound is inherited from the separate cap proof. For the lower bound use its concavity estimate $\Lambda/c^3\le1-0.1s^2$. The trial $c$ has load $\int\beta_0 c=1-\int\beta_0(1-c)>0.94$ and cost $\int\Lambda c(4+s^2)<2.42$ by substitution of that upper weight. Thus $\chi>0.94^2/2.42>0.365$. Continuity suffices for existence. The numerical examples solve for each target separately. **No single universal signed profile is inferred.** In fact with the same $\chi$ and the same probability a fixed $Q$ cannot equal the four different targets.

The construction is expensive in local transmission. At seven sampled depths each recovered profile takes both signs and reaches $|j|/\beta_0>1.7\,10^8$ somewhere. That is a property of these inverse examples, not a minimum. The small absolute probability near a pole makes the ratio especially large. Neither a current supply nor a law choosing that profile, paying its cost and sustaining it over time is supplied by the inverse test.

## Reproduction

`flow_pressure.audit(prior, electron)` takes the complete knot response and electron records. For the interval calculation write $d=(1-s^2)b_s-6sb$ and $e=4b-(1-s^2)d_s+6sd$. Then $v'=c^5d$ and $Lv=c^5[\Lambda e+8F c^3d/\pi]$. All entries reduce to $I_{a,n,m}=\int(\pi F/4)^a s^n c^m\,dx$ with $a\le3$, $a+n$ even and $a+m$ odd. Integrating a derivative gives, for $n>0$,

$$
 (n+m)I_{a,n,m}=(n-1)I_{a,n-2,m}+a I_{a-1,n-1,m+3}.
$$

Discard terms multiplied by zero. For $n=0$ use $m I_{a,0,m}=(m-1)I_{a,0,m-2}-a I_{a-1,1,m+1}$ when $m>1$, and $I_{a,0,1}=(\pi/4)^a-aI_{a-1,1,2}$. The implementation uses 58 decimal places of interval arithmetic for the endpoint signs and ordinary high precision for the interpolated examples. The tests differentiate the original five fields directly at two independent quadrature orders and compare all observations, energies and pressure to the recurrence calculation. No parent trajectory is rerun.
