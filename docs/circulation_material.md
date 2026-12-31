# Can changing the material supply the holding current?

[Circulation study](BHSM_CIRCULATION.md) · [Moving material](relaxation_motion.md) · [Carrier and strain](renewal_stress.md) · [Calculation](../src/bhsm/systems/circulation_material.py) · [Checks](../tests/test_systems_circulation_material.py)

**The common field can turn with the charged state. In the tested parent, the angular momentum required for that motion limits how strong the field can stay.** The recorded common connection is about 0.0556. Even allowing arbitrary rates of width and shear motion in a box around the previous launch, a coherent planar wave with the stated energy and angular budget cannot maintain a reading above 0.0571 through a complete cycle. The spatial rest comparison would need at least 1.4854.

This is the [folded parent](renewal_profile.md) with its own radius, stiffness, depth distribution and time unit. The [optical comparison](binding_contact.md) has different coefficients. The two current requirements cannot be combined. The spatial rest condition is one benchmark for a candidate holding field. A moving electron need not retain it.

## Vary the same field once

The [source variation](closure_source.md) leaves the material, scalar phase and neutral difference without additional direct common charge in the retained sector. The material changes both the displacement and the way the charged state reads the field. A polarization current computed from the changing coefficients is already in that variation.

Use the earlier $s=\cos x$, $w=s\Lambda$, $\zeta=R/r$, $C=64\pi^2/3$, depth probability $P$ and principal stretches $h$. In the 40 saved depth modes let $U=e^Ty$, $\Pi=w_0 e^Tp$ with $e$ orthonormal in the reference weight $w_0$. Use one such canonical pair per axis and suppress its index. Put

$$
 d=\frac{w}{\zeta^2 h^2},\quad b=\frac{4wh^2}{\zeta^2s^2},\quad
 l=\frac{P}{\zeta^2 s h\sqrt{Cr}},\quad v=\frac{w_0^2h^2}{w}.
$$

Write $K=\int(d e'e'^T+b ee^T)$, $V=\int v ee^T$, $g=\int l e$ and $a=g^Ty$. The integrals use the same folded half and 288 quadrature nodes as the stationary solve. In the calculation the diagonal coefficients include quadrature weights. The common energy and motion in inertial axes are

$$
 H_w=\tfrac12(p^TVp+y^TKy),\qquad H_{\rm int}=-Ja,\qquad
 \dot y=Vp,\quad\dot p=-Ky+gJ.
$$

Here $J=-\langle Q_i\rangle$ and the norm of the vector of currents is at most two for one occupied column and one subtracted column. A single added column contributes at most one. No particular phase evolution of the current is required. This comparison frees all 40 common depth modes instead of keeping only the earlier moving trial shape.

For a material coordinate $z$, the force from these terms is $-(p^TV_zp+y^TK_zy)/2+Jg_z^Ty$. Indeed $\dot H_w=J g^T\dot y+(p^T\dot Vp+y^T\dot Ky)/2$. The charge supplies field work and the changing coefficients exchange work with the material. Counting that reciprocal work again as free current would break this energy account.

## Work backward from a required contact

In the homogeneous common spatial block $T(\kappa+\boldsymbol\sigma\cdot\mathbf a)$, the old zero would need $|\mathbf a|=\kappa=\int P\sum_i h_i^2/(2\zeta s)$. This test isolates that block. Other angular states or a different interaction law must supply their own criterion.

At fixed shape, a static solution has $y=K^{-1}gJ$, response $\chi=g^TK^{-1}g$ and reading $a=\chi J$. Holding $\kappa$ requires $J_*=\kappa/\chi$ and the least field energy is $\kappa^2/(2\chi)$. Differentiating gives the force of the constrained minimum,

$$
 F_z=\frac{J_*^2}{2}(2g_z^Tu-u^TK_z u)-J_*\kappa_z,\qquad u=K^{-1}g .
$$

For fixed applied current the total minimized energy including the coupling is $-J^2\chi/2$, hence $F_z=J^2\chi_z/2$. These different controls explain the final term above.

| Test at the saved pressure launch | Transverse | Axial |
|---|---:|---:|
| Static current needed | 993.42 | 1,065.80 |
| Minimum static field energy | 744.57 | 798.82 |
| Width force at fixed current 2 | −0.00109 | −0.00102 |
| Width force to follow the spatial zero | −442.93 | −474.88 |
| Shear force at fixed current 2 | +0.00968 | −0.01811 |
| Shear force to follow the spatial zero | +2,324.64 | −5,211.78 |

Energy is in $rH$ and forces are per unit dimensionless width or shear displacement. The table gives the common contribution and the cost of tracking the prescribed target. It excludes the remaining material, scalar and gravitational terms. It does not assign a pressure jump by dividing by an arbitrary area.

## Release the frequency

Let every depth turn in the same plane at rate $\omega$, with the same direction up to a signed depth amplitude. For a stationary shape and a rigid profile, write $M=V^{-1}$ and $S=g^TVg$. The angular generator is $L=\omega y^TMy$. Hence $|L|\ge|\omega|a^2/S$. We ask if the homogeneous signed pair can balance this motion without further counterrotation. Its two spin contributions can supply at most one unit together. Width and axial strain have no azimuthal momentum on this branch. Impose $|L|\le1$ as a conditional inventory. Additional orbital or field motion can change it.

At the saved rate the launch target would require at least **725.30** units. Choosing a new rate cannot solve the same problem. The rigid equation implies

$$
 a^2/\chi\le y^TKy=Ja+\omega L\le 2|a|+S/a^2 .
$$

The largest possible transverse reading from this inequality is 0.056484. A fixed axial direction only allows $2\chi=0.002813$. These are necessary limits, with no claim of an attainable optimum.

## Let the material and the wave profile move

Take the balanced width and shear from the pressure record. Allow respective excursions up to 0.001 and 0.0025, wider than the recorded sample changes including the small width kick. This is a specified comparison domain. The numerical histories do not guarantee the bounds between samples. The following argument covers **every** history in the box, regardless of its rate. It permits the depth profile to change and the angular velocity to change sign. It requires a common direction $\mathbf n=(\cos\phi,\sin\phi)$ at all depths, or a fixed axial direction, and a positive maintained reading $a\ge A$ in that direction.

Use the fixed launch dual $u$. For the planar profile the canonical momentum parallel to $\mathbf n$ is $p_\parallel=M\dot y$, and the perpendicular part is $\dot\phi My$. With $X=u^Tp_\parallel$ the equation projected onto the moving direction gives

$$
 a=-\dot X+(u^Tg)J_\parallel+\dot\phi^2 u^TMy+(g-Ku)^Ty.
$$

Here $y$ is the instantaneous signed depth amplitude. No derivative of the moving coefficients was discarded because the equation uses canonical momentum. Let $j,m,S,\epsilon$ bound $|u^Tg|,\sqrt{u^TMu},g^TVg,\sqrt{(g-Ku)^TK^{-1}(g-Ku)}$ over the box. Since $|L|=|\dot\phi|\,y^TMy\le1$ and $y^TMy\ge A^2/S$, the rotation term is at most $m S^{3/2}/A^3$. It vanishes in the axial test. For wave energy bounded above by $E$ throughout a time interval of length $T_0$,

$$
 A\le 2j+\frac{m S^{3/2}}{A^3}
       +\left(\epsilon+\frac{2m}{T_0}\right)\sqrt{2E}.
$$

Drop the endpoint allowance $2m/T_0$ only if $X$ returns. A complete return of the canonical configuration in its moving frame suffices. The open interval uses $T_0=2\pi$. The budget 2.0583246936 is the sampled maximum common energy in the old separated run, imposed here as a cap on a new test. The energy floors invert the inequality at the smallest target in the box and do not assume that energy cap.

| Bound in the moving box | Planar | Axial |
|---|---:|---:|
| Cyclic maintained reading, upper | 0.05710 | 0.00415 |
| Open interval maintained reading, upper | 0.06061 | 0.01558 |
| Peak energy needed for spatial zero, cyclic, lower | 6,305,345 | 2,621,079 |
| Peak energy needed for spatial zero, open interval, lower | 26,451 | 27,887 |

A turning pattern with opposite motions at different depths need not satisfy the planar angular bound. The table does not apply to such an arrangement.

### How the coefficient bounds are obtained

Use monotonicity of $\sin^2(2f)$ on the angle range to bound the normalized density, then apply the tail matrix to its center and the absolute matrix to its radius. Bound $\Lambda=1-(1-\mathrm{tail})^2$, $P$, the two stretches and each diagonal coefficient before matrix multiplication. Write $\delta$ for maximum absolute change from launch, with subscripts $-,+$ denoting lower and upper envelopes. Cauchy gives

$$
 \epsilon^2\le\int\frac{(\delta l+\delta b\,|e^Tu|)^2}{b_-}
          +\frac{(\delta d\,|e'^Tu|)^2}{d_-}.
$$

The calculation uses the square root of the right side. Similarly $j=\chi+\int\delta l|e^Tu|$ and $m^2=u^T(\int v_- ee^T)^{-1}u$. To bound $\sqrt S$ take $\sqrt{\int v_+(e^T g_0)^2}$ plus
$\|\int w_0 ee^T\|\sqrt{\max(v_+/w_0)\int(\delta l)^2/w_0}$. The second term bounds the changed reading by the weighted Gram norm. All inequalities concern the prescribed discrete forms. Their numerical evaluations use ordinary floating point, without interval certification or an angular convergence claim.

## Pressure even when the support moves

Let $B_i=\int b_iU_i^2/2$ be the angular magnetic part alone. At fixed canonical data, vary principal lengths by a depth-independent trace-free strain. The coefficient for direction $i$ in $\delta(H_w+H_{\rm int})/\delta\log h_i$ is

$$
 p_i^TV_i p_i-\int d_i(U'_i)^2+2B_i+J_i a_i
 =\frac{d}{dt}(y_i^Tp_i)+4B_i .
$$

This holds with changing $w$ and $h$. The pressure has the opposite sign. If each virial product returns, the average axial pressure minus mean transverse pressure from this part is $2\langle B_x+B_y\rangle-4\langle B_z\rangle$. At any instant $B_i\ge a_i^2/(2\int l_+^2/b_-)$. Holding the spatial zero in the plane alone therefore requires a cyclic gap **at least +1,267.30**. Holding it along the axis alone gives a gap **at most −2,712.21**. These are alternative loads integrated through depth in $rH$. A mixture can cancel a mean gap only with the corresponding energy and current in both channels. A separate force equation must support the residual in the material and geometry.

The prior moving field is close to the permitted scale for a coherent weak reading. Its existence gives no independent reason to demand the much larger spatial zero. To go further, test localization with the weaker moving contact or account explicitly for opposing circulations, their energy and their pressures before assuming a stronger field.
