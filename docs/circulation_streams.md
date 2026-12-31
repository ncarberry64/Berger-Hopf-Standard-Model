# Which passing paths supply the missing pressure and momentum?

[Circulation study](BHSM_CIRCULATION.md) · [Moving matter](circulation_stress.md) · [Earlier streams](support_streams.md) · [Gravity convention](axis_gravity.md) · [Calculation](../src/bhsm/systems/circulation_streams.py) · [Checks](../tests/test_systems_circulation_streams.py)

**A single positive distribution of neutral rays can match the computed energy, pressure in every direction and opposite momentum under the inverse assumptions below.** The charged motion supplies the electric current. We use the earlier principle of populating passing paths with conserved weights. Here those paths are null geodesics on the local optical comparison. No population or coefficient from the folded material is transferred.

The test would fail if the population needed negative weights, changed along a free path or missed a component of the field equations. It leaves open how BHSM selects the distribution and the gravitational parameters.

## Determine the stress the parent must carry

Put $g=R^2s(y)^2[-d\tau^2+d\Omega_3^2]$. Use the mass input and signed pair of the [moving calculation](circulation_moving.md). Write $D$ for the pair and electromagnetic stress in optical units, $m$ for its scalar density. For the local comparison $G+\Lambda g=\kappa T$, define $\gamma=\kappa/(2\pi^2 R^2)$ and $\ell=\Lambda R^2$. In the orthonormal frame of the **reference** cylinder with Minkowski metric $\eta$, the required optical source is
$$
 S=(s^2G[g]+\ell s^4\eta)/\gamma .
$$
Use contravariant energy flux throughout. The static metric requires zero total momentum locally. The rays must supply $S-D$.

Null streams have zero trace. The massive sector gives $D_{00}-\operatorname{tr}D_{\rm space}=\mu s m$. Using $R^2\mathcal R[g]=6(s-\Delta s)/s^3$ gives
$$
 6s-6\Delta s-4\ell s^3=\gamma\mu m .
$$
Even the small trace matters. At exactly $s=1$ the right side varies in space and no constant cosmological term can correct it. With $\langle s\rangle=1$, zero cosmological term requires $\gamma\mu\langle m\rangle=6$. For a normalized pair $|\langle m\rangle|\le2$, excluding that choice at the comparison coupling.

Set $s=1+\gamma u$, $\ell=3/2+\gamma\delta$ with mean-zero $u$. Then
$$
 6(-\Delta-2)u=\mu m+18\gamma u^2+6\gamma^2u^3+4\delta s^3 .
$$
Choose $\delta$ from the mean equation and invert in nonconstant Legendre modes with $-\Delta=4k(k+1)$. Update the mass term to $\mu sM$ and solve the charged system again. Carry $u,\delta$ separately to resolve the small changes.

In the radial and two phase directions the diagonal Hessian entries $a_i$ of $s$ are $\Delta s-2(1-2y)s',2(1-y)s',-2ys'$. With $b=4y(1-y)(s')^2$ one obtains
$$
 \begin{aligned}
 \gamma S_{00}&=3s^2-2s\Delta s+b-\ell s^4,\\
 \gamma S_{ii}&=-s^2-2s a_i+4b\,{\bf1}_{i=r}+2s\Delta s-b+\ell s^4 .
 \end{aligned}
$$
Mixed components vanish. Subtract the constant radiation tensor $I_C=\operatorname{diag}(C,C/3,C/3,C/3)$ with $C=3/(2\gamma)$. Set $W=D-(S-I_C)$. By trace compatibility and conservation, $W$ is trace free and satisfies the [optical radial divergence equation](circulation_stress.md) with zero right side. At the two axes the shrinking-circle and radial pressures coincide.

## Populate complete paths

At $y$ a reference ray has unit direction $(v_r,v_1,v_2)$. Its conserved phase momenta per unit optical energy are
$$
 L_1=\sqrt y\,v_1,\qquad L_2=\sqrt{1-y}\,v_2,\qquad |L_1|+|L_2|\le1 .
$$
These are the Killing ratios $p_{\phi_i}/(-p_\tau)$. Conformal scaling preserves the null paths. In optical time each ray advances along $X(\tau)=X_0\cos\tau+V_0\sin\tau$. Proper intensity scales as $s^{-4}$, with one power from energy redshift and three from the local momentum measure. The same weights move through each cut with uniform orbital phase.

In probability measure $d\Omega_v/(4\pi)$, intensity $F$ gives energy $\int F$, momentum $\int Fv_i$, stress $\int Fv_iv_j$. Find a signed function $B$ producing $W$ and set the physical population to **$F=C-B$**. The constant intensity has moments $I_C$.

Set $D_1=W_{11}-W_{rr}$ and $r'=D_1/(2y)$ with $r(1/2)=W_{rr}(1/2)/2$. Reflection and radial conservation give $r(y)+r(1-y)=W_{rr}(y)$. Then
$$
 e(y)=3r+4D_1+2yD_1' .
$$
Indeed $e(L_1^2)$ gives radial and second pressures $\int_0^1(1-t^2)e(yt^2)\,dt/2$, first pressure $\int_0^1t^2 e(yt^2)\,dt$ and energy $3r+D_1$. Differentiating the energy integral recovers $e$.

For momentum $\sqrt y\,j(y),-\sqrt{1-y}\,j(1-y)$ and shear $W_{12}=\sqrt{y(1-y)}H(y)$, put
$$
 o=(3+2y\partial_y)j,\qquad h=(3+2y\partial_y)(5+2y\partial_y)H .
$$
The first moment multiplies $y^k$ by $1/(2k+3)$. The mixed second moment multiplies it by $1/[(2k+3)(2k+5)]$ because the mean of $v_2^2$ conditional on $v_1=t$ is $(1-t^2)/2$. Hence
$$
 B=e(L_1^2)+e(L_2^2)+L_1o(L_1^2)-L_2o(L_2^2)
 +\tfrac12L_1L_2[h(L_1^2)+h(L_2^2)] .
$$
The shear term uses reflection symmetry of $H$. Parity removes all unintended moments. The trace determines the energy component. This inverse holds for smooth profiles with the stated symmetry and regularity. The numerical profiles are checked by integrating back over the full sky.

## What the flow costs

Use $C=9/(2\lambda)=1421.2230$, the old held magnetic field energy, as one explicit **comparison scale**. This does not establish that such a reservoir is available or that magnetic energy turns into rays. It sets $\gamma=\lambda/3$. Solving gives $\ell\simeq1.49999999998385$. Neither coefficient has been derived from the BHSM action. In particular this changes the earlier zero cosmological term comparison.

The absolute sum of Chebyshev coefficients bounds a polynomial on its fitting interval. At least one $L_i^2\le1/4$ and $|L_1L_2|\le1/4$. With $b(f)$ this sum on $[0,1]$ and $b_s(f)$ the sum after restriction to $[0,1/4]$,
$$
 |B|\le b(e)+b_s(e)+b(o)+[b(h)+b_s(h)]/8 .
$$
The numerical polynomial bound is 1161.497, leaving minimum intensity above 259.72 at the precision tested. This is sufficient for the fitted polynomials. At the same target profiles Cauchy–Schwarz requires $(C-W_{00})(C/3-W_{11})\ge W_{01}^2$. Even that component requires $C$ above about 138 at the sampled cuts. Changing the coupling or state requires recomputing the target.

| Optical quantity | Value |
|---|---:|
| Mean parent energy | 1408.22356 |
| Pair and field energy | 12.99947 |
| Largest magnitude of parent momentum sampled | 35.95606 |
| Constant contribution to pressure | 473.74101 |
| Parent normal pressure at $y=1/2$ | 473.55330 |
| Energy per optical time crossing the cut each way | 355.03033 |
| Net power through the cut | 0 |

The forward power is $\sqrt{4y(1-y)}\int_{v_r>0}v_r F\,d\Omega_v/(4\pi)$. The opposite direction carries the same amount by evenness in $v_r$. The pressures add because $v_r^2$ is positive in both directions. At the middle the pair and field supply about 0.188 additional normal pressure.

The sampled scale change lies between $-4.3\times10^{-13}$ and $9.1\times10^{-13}$. Calculations use spinor orders 12 and 18, stream and trace orders 16 and 20. Component errors are below $10^{-8}$ on the tested grid. This is a numerical check of the coupled source. The [fixed optical existence result](circulation_moving.md) is separate.

The inferred neutral flow couples gravitationally, with a small metric correction. No scattering rule at a spike, angular selection law or recovery mechanism has been supplied.
