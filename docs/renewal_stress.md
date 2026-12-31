# How curvature carries the mean axial pressure

[Renewal study](BHSM_RENEWAL.md) · [Earlier formation test](support_formation.md) · [Weighted parent geometry](axial_tensor.md) · [Code](../src/bhsm/systems/renewal_stress.py) · [Checks](../tests/test_systems_renewal_stress.py)

**A small change in the shape of the differential can carry the mean axial load.** In a stationary calculation the spacetime pattern stretches by about 1.40% along the axis and contracts by 0.69% in each transverse direction near the middle. The charged state and circulation readjust together. Pressure still varies within each turn, and the ends fail a smoothness test.

The geometry varied here belongs to spacetime around the seed. The pure-energy seed gains no mechanical spin. Keep the intrinsic mass parameter, electric orientation, radius $r$, lapse, normal carrier $\Lambda$, scalar reduction and signed spectrum from the earlier trial. The calculation tests a possible stationary pattern. It supplies no time law for selecting that pattern.

## One variation gives the load and the restoring force

Use [the previous clock and measure](axial_shift.md) with energy $rH$, signed depth $x$, $s=\cos x$, $p=\Lambda s$ and $\langle\cdot\rangle=\int(\cdot)\,dx/2$. Stretch principal lengths by $h_i=\exp(A_i q)$ with $A=(-1,-1,2)$. This preserves angular volume. The angular scalar curvature of the [invariant metric](axial_tensor.md) before dividing by $s^2$ is $8e^{2q}-2e^{8q}$. At fixed determinant its radial second fundamental form contributes $6q'^2$ to the shape cost. In the weighted cap comparison $I_\tau/(2\zeta^2)=\pi^2 r$. The change in geometric energy from the undeformed cap is therefore

$$
 H_g=\pi^2r\left\langle p\left[6s^2 q'^2+6-8e^{2q}+2e^{8q}\right]\right\rangle .
$$

The potential starts as $48 q^2$, consistent with the quadratic shear law. This uses the earlier fixed weighted Einstein coefficient, with the same lapse and shape restriction. The formula excludes the background cost of changing radius and any independent material energy.

For wave profiles $U,V$ in each gauge direction the [canonical field energy](axial_drive.md) is

$$
 H_w=\tfrac12\left\langle p\sum_i\left[
 h_i^2(V_i^2+4U_i^2/(\zeta s)^2)+U_i'^2/(\zeta h_i)^2\right]\right\rangle .
$$

Use the same probability $P$ in the rotational, gauge and spin readings. Keep $\zeta=\langle P/s\rangle$ as the radius convention. With the two previous coefficients $C=64\pi^2/3,5\pi^2$ the spin-connection scalar and each gauge reading are

$$
 K=\left\langle\frac{P}{2\zeta s}\sum_i h_i^2\right\rangle,\qquad
 a_{C,i}=\left\langle\frac{P U_{C,i}}{\sqrt{Cr}\,\zeta^2 s h_i}\right\rangle .
$$

Substitute $K$ for $3/2$ in the [projected doublet](return_contact.md). Differentiate its matter and scalar energy together with both waves at fixed canonical data and $P$. Define $d_i$ by $\delta H_{\rm source}=\langle p\sum_i d_i\,\delta\log h_i\rangle$. In particular the neutral scalar force enters the difference current once. For any trial depth variation $v$ the mean axial equation is

$$
 0=\left\langle p\left[(A\cdot d)v+
 \pi^2r\{12s^2 q'v'+16(e^{8q}-e^{2q})v\}\right]\right\rangle .
$$

The source gap is $-\langle p A\cdot d\rangle/2$. The axial variation commutes with rotations about its axis, so this part of the force is steady. This leaves the rotating planar components outside the shape solve.

## Recalculate the field with the strain

For each transverse mode matrix, let $M$ multiply canonical momenta and $D$ multiply positions in the quadratic energy. Factor $M=LL^T$ and diagonalize $L^TDL$. The position and momentum then transform by a matrix and its inverse transpose. In these variables the saved stationary solve applies with the new frequencies, readings and $K$. Use the separate axial stiffness for the static axial fields.

The canonical momentum is distinct from the coordinate velocity when $q\ne0$. Compute the unit return density from the normalized **canonical** angular current,

$$
 P=\frac{p\sum_C(U_C\times V_C)_z}
 {\langle p\sum_C(U_C\times V_C)_z\rangle}.
$$

This replaces the former signed distribution. It adds no extra angular current. Alternate the inverse update, the circular solve and a curvature Newton step in the even weighted shear basis. At each pressure variation $P$ is fixed. Its subsequent update imposes angular compatibility and leaves its own material equation open.

| Quantity | 32 wave and 16 shape modes | 40 wave and 32 shape modes |
|---|---:|---:|
| $R/r$ | 1.08496048 | 1.08496049 |
| Angular frequency | 2.03107068 | 2.03107065 |
| Source axial pressure gap | 1.86453312 | 1.86453316 |
| Half of total variation, $v=1$ | $-1.84\times10^{-6}$ | $-7.26\times10^{-8}$ |
| Half of total variation, $v=s^2$ | $6.46\times10^{-9}$ | $8\times10^{-11}$ |
| Strain energy | 0.01233408 | 0.01233409 |
| Source plus strain energy | 5.04394832 | 5.04394829 |

The constant probe checks the integral, with no regularity inference at the tips. Independent smooth probes use $s^2,s^4,s^6$. The original axial gap was 1.97136. The projected source energy falls from 5.05796689 to 5.03161420 while deformation costs 0.01233409. The net decrease 0.01401860 is an energy difference between preparations. A dynamical explanation must track where this difference goes.

## Three outstanding forces

1. **Within each turn.** The half variation against $s^2\operatorname{diag}(1,-1,0)$ at the chosen phase is $-0.10250730$. It averages to zero over rotation but persists instantaneously. The axisymmetric metric cannot carry this component.
2. **Near a tip.** A smooth collapse with $q=O(s^2)$ gives a geometric force divided by $p$ of order $s^2$. Write $U_{C,i}=s u_{C,i}+O(s^3)$ in the finite wave expansion. The projected readout forces vanish at the tip. The field contribution to $A\cdot d$ tends to $3\sum_{C,i} A_i u_{C,i}^2/\zeta^2$. It is about $-2.85$ and $-2.87$ on these grids. This precludes a smooth extension with those slopes and no other stress. Weak convergence of integrated pressure does not control the endpoint.
3. **Across depth.** Independently vary $P\to P(1+\epsilon f)$ with $f=s^2(s^4-a-bs^2)/(1+|a|+|b|)$. Choose $a,b$ by $\langle Pf\rangle=\langle Pf/s\rangle=0$. This preserves probability and radius, and suppresses the change at the tips. At fixed fields and shape the derivative of source energy is $-2.57\times10^{-8}$ per unit $\epsilon$. The [angular shift cost](axial_shift.md) has zero first derivative at exact axial cancellation. Even this small redistribution needs an opposing force if the distribution can move freely. An independent centered variation checks the sign and magnitude. A moving material can have other forces and must be tested with its own conserved energy.

These are numerical comparisons in the retained sector. Neither the full parent constraints nor restoration after disturbance follow from a mean pressure balance.
