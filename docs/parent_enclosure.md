# Which enclosure can be recovered from a round spatial history?

The [AE3 enclosure](../theory/ae3_reciprocal_join_localization_enclosure.md) follows a material level set on a parent orbit. The [diagonal quotient](BHSM_AETHER_DIAGONAL_SP1_M4_ATTACHMENT_V15_50.md) turns its $S^3_u\times S^3_v$ orbit into the entire spatial $S^3$ of $M_4$. **A change of the spatial radius alone cannot locate a particle wall within that sphere.** It does determine the volume change and the work on an intrinsic source with known stress trace.

## The material surface

Use the active degree-one odd-FR branch with an oriented full join $0\le\chi\le\pi/2$. Set

$$
d\ell=C\,d\chi,\qquad
w=C\sin^2 f\cos^2 f,\qquad
\sigma(t,\chi)=-\tfrac12+\frac{\int_0^\chi w\,d\chi}{\int_0^{\pi/2}w\,d\chi}.
$$

At the median $c(t)$ where $\sigma=0$, assume $w(c)>0$. Let $\dot M_L,\dot M_R$ be the partial time derivatives of the integrals to the left and right, keeping the splitting coordinate fixed during differentiation. For metric $-N^2dt^2+C^2(d\chi+\beta\,dt)^2$ in these two coordinates,

$$
\dot c=\frac{\dot M_R-\dot M_L}{2w(c)},\qquad
v_n=\frac C N(\dot c+\beta).
$$

This follows by differentiating the equality of the two masses. The first rate is a coordinate rate. The second speed is relative to the normal observers of the spatial foliation. Relabeling the orbit changes the first rate and the shift in opposite directions. A timelike surface requires $|v_n|<1$.

On the reflected identity branch $f=\chi$, $w(\pi/2-\chi)=w(\chi)$, so $c=\pi/4$. The [post-cut chart](BHSM_AETHER_POST_CUT_NONROUND_LORENTZIAN_CAP_V15_48.md) fixes that endpoint and the [normal shift](BHSM_AETHER_POST_CUT_DIRAC_CONSTRAINT_REDUCTION_V15_49.md) vanishes there. In this branch $v_n=0$. Smooth traces have equal one-sided fluxes and the opposite-normal variations cancel. This permits through-flow and supplies no independent sheet of stress. At the surface $\Lambda(0)=1$ and $\Lambda'(0)=0$ for the AE3 weight $\Lambda=1-4\sigma^2$.

## Apply the same radius and stress

Write $A,B$ for the two parent sphere radii at the material boundary. The attachment gives

$$
R=\frac{AB}{\sqrt{A^2+B^2}},\qquad
L_F=\sqrt{A^2+B^2},\qquad
A^2=R^2(1+k^{-2}),\quad B^2=R^2(1+k^2),\qquad k=B/A .
$$

Thus $R$ leaves $k$ free. For rates on a common boundary clock and integrated intrinsic spatial trace $\Pi$, define $\omega_A=B^2/(A^2+B^2)$ and $\omega_B=1-\omega_A$. The work transmitted by the intrinsic scale variation is

$$
-\Pi\,\frac{\dot R}{R}
=-\Pi\omega_A\,\frac{\dot A}{A}
 -\Pi\omega_B\,\frac{\dot B}{B}.
$$

These two terms distribute **one** energy change. Including it again as a separate surface contribution would double the work. In a variational calculation these are just the projections conjugate to the two logarithmic radii. The parent equations still need their other geometric, lapse, profile, constraint and field terms. In particular the background mechanical connection already occurs in the parent curvature. This pullback gives no license to add its energy again or identify it with the electromagnetic response.

One conditional lift takes a round parent of radius $2R$, hence $A=B=\sqrt2 R$, $L_F=2R$ and $C=2R$. A boundary rate $\dot R$ then gives

| Quantity | Value | Rate |
|---|---:|---:|
| Pole to boundary proper distance | $\pi R/2$ | $\pi\dot R/2$ |
| Parent spatial interface area | $32\pi^4R^6$ | $192\pi^4R^5\dot R$ |
| Intrinsic spatial volume | $2\pi^2R^3$ | $6\pi^2R^2\dot R$ |

The surface can grow in area while its normal speed remains zero. The [calculation](../src/bhsm/systems/parent_enclosure.py) keeps the displayed factors of $\pi$ outside rational coefficients. The symmetric lift illustrates the incidence of a supplied round history. It proves no parent solution, even when the intrinsic equations are solved. A nonround intrinsic metric would need its own attachment.

## A conditional lift of the axial geometry

The [directional gravity test](axis_gravity.md) uses intrinsic lengths $A,A,C$. In this subsection only, these replace the **intrinsic** round radius. To distinguish the parent quantities, use $C_\chi$ for its radial scale and $F$ for its fiber radius. The old round product ansatz cannot produce unequal principal lengths by changing the two parent sphere radii. A useful compatibility test is to lift a supplied intrinsic metric horizontally while preserving the diagonal connection. This is a trial parent metric beyond the archived chart, with no new action or field equation.

For the quotient $g=uv^{-1}$ define $\theta_u=u^{-1}du,\ \theta_v=v^{-1}dv$. The intrinsic invariant coframe pulls back as
$d g\,g^{-1}=\operatorname{Ad}_u(\theta_u-\theta_v)=\xi$.
It is unchanged by simultaneous right multiplication. With $R=(A^2 C)^{1/3}$, choose $F=C_\chi=2R$, $\omega=\cos^2\chi\,\theta_u+\sin^2\chi\,\theta_v$, and $w=\sin^2(2\chi)$. The resulting parent spatial metric is

$$
 F^2d\chi^2+F^2|\omega|^2+
 R^2 w\sum_{i=1}^3\left[1+w\left(\frac{a_i^2}{R^2}-1\right)\right]\xi_i^2,
 \qquad (a_1,a_2,a_3)=(A,A,C).
$$

The bracket is positive. At the median the induced horizontal metric has exactly the requested lengths. At the round point the whole expression recovers the original round join. The relative deformation tapers by $w$, so its absolute coefficient has a double factor $w^2$. To check smoothness, put $X=\cos\chi\,u$, $Y=\sin\chi\,v$ in the ambient quaternion coordinates. Then

$$
w\xi=4\left[|Y|^2\operatorname{Im}(dX\,\bar X)
-X\operatorname{Im}(\bar Y\,dY)\bar X\right].
$$

Thus the added terms $(a_i^2-R^2)(w\xi_i)^2$ extend smoothly through both collapsed orbits. With the identity profile, unchanged radial scale on each slice and zero shift, $\sigma=0$ still selects $\chi=\pi/4$ with zero normal speed. That remains an entire boundary orbit.

At the median, in the common rotated frame, each axis contributes the square of the half-sum of the two parent forms weighted by $F^2$ and the square of their difference weighted by $a_i^2$. Its two-by-two metric has cross entry $F^2/4-a_i^2$ and determinant $F^2a_i^2$. The axial cross entry differs from the transverse one by $A^2-C^2$. This exhibits the missing term in any purely diagonal parent product lift. The six-dimensional interface area is $4\pi^4F^3 A^2 C$. The chosen fiber volume scale is conditional. Other choices or tapers require separate parent tests.

Use $h=\dot A/A$, $k=\dot C/C$ on one proper clock and integrated per-axis pressures $p_t,p_l$. The intrinsic metric work in `axis_lift` obeys

$$
 -2p_t h-p_l k
 =-\frac{(2p_t+p_l)(2h+k)}{3}
  -\frac{2(p_l-p_t)(k-h)}{3}.
$$

The two terms separate the volume and shape contributions to the **same** work. For $h=1/5$, $k=-2/5$, $p_t=3$, $p_l=5$ the area rate vanishes and the work rate is $4/5$. The pullback therefore detects a stress invisible to the radius-only calculation. Neither the kinematics nor the work identity enforces the discarded parent metric equations, fixes the fiber evolution or determines how the original material profile reacts to the new metric.

## A motion test beyond the reflected chart

To see exactly what an intrinsic radius misses, keep a round full parent of radius 2 with unit lapse and zero shift. Compare the smooth trial maps $f=\chi+\epsilon(t)\sin(2\chi)$ for opposite signs of $\epsilon$, with $|\epsilon|<1/2$. These are kinematic controls on the full join outside the fixed half-cap ansatz. They supply no independent physical $\eta$ initial data. Reflection gives $c(-\epsilon)=\pi/2-c(\epsilon)$. Both induced radius histories $R=\sin(2c)$ and the induced lapse factors $\sqrt{1-4\dot c^2}$ therefore agree for timelike motion.

At $\epsilon=0$ the density is $w(c)=1/2$ and $\partial_\epsilon w=2\sin^2(2\chi)\cos(2\chi)$. The left and right integrals of the latter are $1/3$ and $-1/3$. Hence $\dot c=-2\dot\epsilon/3$. For $\dot\epsilon=\pm3/20$ this gives opposite normal speeds $\mp1/5$. A conserved unit test density at rest in that fixed parent has outward flux per unit area $-v_n$. The integrated outward rates divided by $4\pi^4$ are $\pm8/5$. Direct differentiation of the enclosed amount from the volume form $2^7\sin^3\chi\cos^3\chi\,d\chi$ in the same units gives $\mp8/5$. This is a passive transport test. No charge in an intrinsic particle state is inferred from the tracer.

## A separate condition for a localized particle

Any scalar built covariantly from fields sharing a transitive group of spatial symmetries is constant on that group's orbit. Even a chosen invariant Hopf axis can preserve a transitive subgroup. On a homogeneous $M_4$ slice such a scalar cannot have a regular two-dimensional zero set since its spatial gradient vanishes. A coordinate latitude inserted by hand would violate that conclusion's hypotheses. To compute a local trajectory one needs symmetry-breaking field data and a physical level-set or transport law on the appropriate domain. The [enclosure inventory](enclosure_balance.md) tests the resulting transfers once those data are available. The smooth AE3 cut, a localized material region and a reset event have different incidence and balance requirements.

[Independent median, flux and work tests](../tests/test_systems_parent_enclosure.py)
