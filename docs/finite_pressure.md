# What pressure can a finite moving surface sustain?

[Finite surface study](BHSM_FINITE_SURFACE.md) · [Calculation](../src/bhsm/systems/finite_pressure.py) · [Checks](../tests/test_systems_finite_pressure.py)

**Expansion and contraction can change the instantaneous pressure. For the saved material prescription, a returning motion within the bounds below still requires an additional opposing moment.** The result permits arbitrary rates of expansion and axial deformation. It follows the common field through moving faces and keeps its momentum storage term.

The two tests here extend the [round fixed-field virial](electromagnetic_pressure.md) and the [static pole calculation](flow_pressure.md). One asks for bounded stress per volume. The other asks whether a field can be smooth at both poles. Passing either alone is insufficient.

## Keep both sides of the moving contact

Use the [existing exponential metric](retarded_caps.md#coefficients-on-the-causal-region) with proper time $dt=R\,d\eta$, depth $x$ increasing from the median to $\pi/2$ on both sides, $c=\cos x$, $f=c^2$, radius $R(t)>0$ and axial strain $s(t)=\log(C/A)$. The horizontal and axial lengths are $Rc\,e^{-sf/3}$ and $Rc\,e^{2sf/3}$. There is no shift in this control. The common kinetic factor $K(t)>0$ can follow the fiber law $K\propto R^5$, stay fixed or vary independently of depth. It is held fixed in the local material variation. Variations of a separately evolving fiber would add their own equation and stress.

Keep the identity material coordinate from the [normalized variation](material_reaction.md) and the same [distributed reading](volume_source.md#current-and-stress-from-the-same-variation) for the field and its source. Use
$$
 F=(2x+\sin 2x)/\pi,\quad \tau=F'=4c^2/\pi,\quad \Lambda=1-F^2,
 \quad w=F^2/\Lambda,\qquad P=15\tau\Lambda^2/8 .
$$
The common scale cancels in the normalized material coordinate. Averages over the two cap integrals are understood. The constants $C_i=8\pi^2,40\pi^2/3$ already include both caps. The electric trace has no gap or separate sheet source. Define
$$
 \beta_z=\frac{P e^{zf}/c}{\int P e^{zf}/c},\quad
 z_X=4s/3,\quad z_Y=-2s/3,\quad A_z=4\int w\beta_z-1.
$$
Subscripts $X,Y$ on $\beta,A$ below select these arguments. The connection read by the particle is $q_i=\int\beta_Y u_i$ and $d_i=\beta_Y D_i$, $D_i=\partial H_m/\partial q_i$ at the instantaneous canonical state. Use the intrinsic transverse and axial pressures $P_t,P_l$ and $\Pi=2P_t+P_l$. These and the derivatives $D_i$ can vary with time. No temporal matter trajectory is stipulated.

Let $M$ denote the mean pole moment. For the incremental radial pressure per depth the coefficient of $(\pi/2-x)^2$ is $-4M/\pi$. Bounded stress on both caps requires $M=0$ since volume per depth falls cubically. Smooth direct gauge stresses fall faster than quadratically. For the matter contribution the direct radial pressure is
$$
 p_x^m=P\Pi-\beta_X P_t-\beta_Y[P_t+P_l+\sum_i D_i(u_i-q_i)] .
$$
The normalization adjoint gives $M_m=-4\int w p_x^m$. Since $\int wP=1/4$,
$$
 M_m=A_X P_t + A_Y(P_t+P_l)+4\sum_i D_i\,\mathrm{Cov}_{\beta_Y}(w,u_i).
$$
The common angular ruler and the state variation enter together. The opposite orientation of the second normal does not cancel equal scalar pressures at the two poles.

## The time derivative and the moving faces

Write $p_s=\Lambda c e^{-4sf/3}$, $V_s=4e^{8sf/3}/c^2$, $Z_i=R K C_i p_s$, $v_i=\partial_\eta u_i$ and $H_s=p_s w'$. Primes are depth derivatives. The reciprocal bulk wave equation and the material contribution of the field per depth are
$$
 \partial_\eta(Z_i v_i)-(Z_i u_i')'+Z_i V_su_i=-R d_i,\qquad
 m_i=KC_i p_s w [ (u_i')^2+V_su_i^2-v_i^2].
$$
This is the full radial equation on the retained angular sector. A projected solution with an omitted radial residual has a further source pairing. The field term includes the carrier variation at fixed canonical momentum. Counting the same work again as an imposed normal stress would alter the balance.

Multiply the wave equation by $w u_i$ and use the product rule. For a moving subinterval $[a(\eta),b(\eta)]$, define $I_i=\int_a^b wZ_i u_i v_i\,dx$. Then
$$
 \int_a^b m_i\,dx+\frac{d I_i}{dt}
 =\int_a^b\left(\frac{KC_i}2 H_s' u_i^2-w d_i u_i\right)dx
 +\left[KC_i\left(wp_s u_i(u_i'+x_\eta v_i)-H_su_i^2/2\right)\right]_a^b .
$$
Here $x_\eta$ is the conformal speed of the relevant cut. All time derivatives of $K,R,s$ stay inside the storage derivative. The surface sweep term follows from differentiating the integral with moving limits. The same endpoint enters with opposite signs in adjacent regions. Their reunion cancels it when the trace and normal flux agree. This is a virial transfer. The energy and momentum fluxes have their own [normal balance](normal_balance.md).

The median gives zero endpoint term because $w=H_s=0$. At each pole $wp_s=O(c)$ and $H_s\to3$. Regular $u_i,v_i=O(c^2)$ and $u_i'=O(c)$ suffice. Let $I$ sum the whole-cap storage over both fields and $M=M_m+\sum_i\int m_i$. For $H_s'>0$ in the interior put $J=\beta_Y(3w-1-A_Y)$, $B_s=\int J^2/H_s'$ and $\gamma=\sum_i D_i^2/(KC_i)$. Completing the square **before averaging** gives
$$
 M+\frac{dI}{dt}= A_XP_t+A_Y(P_t+P_l)-\frac{B_s}2\gamma
 +\sum_i\frac{KC_i}2\int H_s'\left(u_i+\frac{D_iJ}{KC_i H_s'}\right)^2 .
$$

## A rate-independent bound for axial strain

A useful sharp threshold for the sign of the spatial term is $s=-9/40$. Indeed
$$
 H_0=\frac{8Fc^3}{\pi\Lambda},\qquad
 \frac{H_s'}{H_s}=\frac{\tau}{F(1+F)}
 +\frac{\tau}{1-F}-3\tan x+\frac83s c\sin x .
$$
The middle difference is $3/c$ times the mean of $\sin y-\sin x$ with weight $\cos^2 y$ on $x<y<\pi/2$. Substitute $u=\cos y/c$. The difference of sines is at least $c^2(1-u^2)/2$. The weight becomes proportional to $u^2/\sin y$, so the mean of $1-u^2$ is at least $\sin x\int_0^1u^2(1-u^2)du/\int_0^1u^2du=2\sin x/5$. Consequently for $s\ge-9/40$,
$$
 H_s'\ge e^{-4sf/3}\frac{32c^5}{\pi^2\Lambda(1+F)} >0 .
$$
Conversely $H_0=3-9c^2/10+O(c^3)$ near a pole, so $H_s'/H_s=(3/5+8s/3)c+O(c^2)$. More negative strain loses the sign there. This is a limit on the inequality. It does not demonstrate pressure balance beyond the threshold.

For a uniform estimate take $-9/40\le s\le1/4$. Using the previous [material moments](flow_pressure.md#material-work-and-the-cost-of-a-return) gives $A_0=3675\pi^2/(43264-3675\pi^2)-5$ between $0.186$ and $0.187$. Integration by parts yields
$$
 A_z=\int \beta_z \frac{F}{\tau}\tan x(1-2zf).
$$
Since $e^{-|z|}\le\beta_z/\beta_0\le e^{|z|}$ and $|z|\le1/3$, both $A_X,A_Y>1/25$. Also $|z_Y|\le1/6$ implies $A_Y<0.187(6/5)(4/3)<0.30$.

In $B_s$, the factor $e^{-4sf/3}$ cancels against the squared numerator of $\beta_Y$. Its normalization costs at most $e^{1/3}\le3/2$ relative to $\beta_0$. Use $\int P/c\ge1$, $\Lambda\le c^3$ from the [cap bound](family_caps.md), and $dx=\pi dF/(4c^2)$. With $a=1+A_Y$,
$$
 B_s\le\frac{225\pi}{512}\frac32
 \int_0^1 (1-F^2)(1+F)[3F^2-a(1-F^2)]^2dF
 =\frac{225\pi}{512}\frac32\frac{163a^2-198a+249}{280}<2.
$$
In the integral bound $\Lambda^3/c^5\le\Lambda$ was used. The last quadratic is increasing for $1\le a\le1.30$. Hence if $P_t\ge0$ and $P_t+P_l\ge0$,
$$
 \boxed{\qquad M+\frac{dI}{dt}\ \ge\ \Pi/25-\gamma .\qquad}
$$

## What a continuing parent has to supply

The following numbers reuse the [saved trace and source norms](../artifacts/systems/flow_support.json). They are conditional thresholds if the proper-time mean trace is at least the saved trace and the proper-time mean $\gamma$ is at most the saved value. The separate signs of the two pressure combinations above are also required. The calculation does not infer a moving trajectory from a stationary reading.

| Occupancy | Trace control | Source norm control | Minimum mean $M$ for returning storage, rounded down |
|---|---:|---:|---:|
| Electron | 3.00818 | 0.0191923 | 0.10113 |
| Muon | 3.00275 | 0.0191230 | 0.10098 |
| Tau | 2.12680 | 0.0095801 | 0.07549 |
| All three | 8.09821 | 0.1402240 | 0.18370 |

For an interval of proper duration $T$, holding $M=0$ without other material terms would instead require storage growth at least $T$ times the last column. A periodic motion returning $I$ cannot do that. The same obstruction holds in a long-time mean for bounded $I$ with those mean loads. A further parent contribution must have opposite mean moment of at least that magnitude or change the assumed bounds or profile. A smooth stress simply added per physical volume contributes too late in pole distance. A variation of the normalized material state can alter the leading coefficient.

## A separate condition for a regular field

Freeze only a reference strain $s_*$ and choose $\phi$ solving $-(p_*\phi')'+p_*V_*\phi=0$ with $\phi(0)=1,\phi'(0)=0$. The positive growing solution has $\phi=O(c^{-4})$ by the [tip argument](flow_pressure.md#two-independent-linear-coefficients). Set $L_i=\int\phi Z_i v_i$ over the cap pair. Testing the wave and subtracting the reference homogeneous equation gives
$$
 \frac{dL_i}{dt}+D_i\int\phi\beta_Y
 =-KC_i\int[(p_s-p_*)\phi'u_i'+(p_sV_s-p_*V_*)\phi u_i] .
$$
The median terms cancel across the pair. The pole boundary terms are $O(c)$ for smooth $u_i=O(c^2)$ and the displayed integrals converge. If shape is constant choose $s_*=s$. Then any returning $L_i$ requires zero proper-time mean of each $D_i$. A strictly one-way electric derivative cannot satisfy this, even for an expanding and contracting radius. With changing shape the right side specifies the correlation of strain and field required to cancel that reading. Zero mean alone does not establish smoothness.

The tests compare a manufactured moving field on each side of a sliding cut, including a changing kinetic coefficient, against the differential wave source. They check the sharp sign threshold, the completed-square coefficient and a truncated singular test with its boundary term. The missing physical response remains the coupled motion of the material, normal state, fields and geometry.
