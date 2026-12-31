# Charge in a persistent differential

[Main study](BHSM_DIFFERENTIAL.md) · [Tied solution](renewal_profile.md) · [Gauss law](depth_local.md) · [Calculation](../src/bhsm/systems/differential_charge.py) · [Checks](../tests/test_systems_differential_charge.py)

**A circulating current can persist while every enclosing cut reads zero charge.** This is what the saved solution does. Separating its signed occupations would change the angular and electrical currents together. This test measures how much charge the same pattern can accommodate and what the surrounding field would have to supply.

## Read the charge without counting the current as a source twice

Use the [common generator convention](slice_current.md) in which an electron has charge $-1$. This unit is an input. The two extreme states of the stationary doublet have projectors $A$ and $B$ with $\Delta=A-B$. Electric charge uses $-\mathbf 1$ on this sector. The matrices called $Q_i$ in the [contact calculation](return_contact.md) enter the **spatial** current. The weak and neutral charge constraints are separate.

With the same depth density $P$ for both partners,

$$
 \rho_e=-P\,\operatorname{Tr}\Delta=0,\qquad
 j_i=-P\,\operatorname{Tr}(\Delta Q_i).
$$

At the saved phase the first spatial coefficient divided by $P$ is $-0.107656109$. Rotating the two states together or reversing a field direction leaves the trace unchanged. A nonzero handedness or angular flux alone cannot assign an electric charge. For this shared profile, any unitary evolution preserves the zero charge reading. A [moving enclosure](enclosure_balance.md) can change its charge only by actual current or charge swept across the wall. A circulating tangential current crossing neither wall cannot change that reading. The closed parent requires zero total electric charge.

## What has to accompany local separation?

For a necessary test let the two unsigned profiles $P_+,P_-$ change while their directions and the existing axial angular density stay fixed. Each profile integrates to one over the two caps folded onto $0\le x\le\pi/2$. Put $s_\pm=\langle S/2\rangle_{A,B}$ and $v_\pm=\langle Q\rangle_{A,B}$. The signed charge density is $d=P_--P_+$. Then

$$
 s_{+,z}P_+-s_{-,z}P_-=(s_{+,z}-s_{-,z})P
 \quad\Longrightarrow\quad
 P_+=P-\alpha d,\quad P_-=P+\beta d ,
$$

where $\alpha=s_{-,z}/(s_{-,z}-s_{+,z})$, $\beta=1-\alpha$. Both coefficients are 0.5 to the reported precision. They follow from the signed directions. No charge-dependent parameter is fitted.

The additional local readings per unit signed charge are

$$
 \delta j/d=\alpha v_++\beta v_-\simeq(0,0,-0.99855018),\quad
 \delta s/d=-(\alpha s_++\beta s_-)\simeq(-0.02691403,0,0).
$$

Thus **keeping all three angular components and the old waves unchanged forces $d=0$**. A separated state needs an additional, opposing local angular reaction or a transient imbalance. The two vectors above refer to the stated phase. In particular, the sign of the change in axial current tracks the charge sign in that frame. This is a conditional relation among sources. It supplies neither their dynamics nor a way to quantize charge.

## Measure flux through nested surfaces

Take $x$ outward from the middle, $s=\cos x$, $R=\zeta r$ and $\Lambda=1-F^2$. Use the [local Maxwell normalization](depth_local.md) $N=(64\pi^2/3)R$ as a comparison on the new instantaneous geometry. The lapse and radial scale are fixed, and the [mean shear](renewal_stress.md) preserves the angular volume. Let $Q(x)=\int_0^x d$ be the enclosed charge between the two cuts at $\pm x$, integrated over the complete angular orbits. This is a depth enclosure. An angularly small region whose compensating charge lies at the same depth needs a different test.

In the earlier Gauss convention the two signed displacements differ by $2Q$. Their squared sum is at least $2Q^2$, with equality for equal outgoing shares. Angular averaging likewise minimizes the radial electric energy at fixed flux. Converting the energy from $RH$ to $rH$ therefore gives

$$
 rH_{\rm long}\ \ge\ \int_0^{\pi/2}\frac{Q(x)^2}{2\zeta N\Lambda s^3}\,dx .
$$

The cost is positive for either sign. In particular a plateau of one unit from the saved observation cut $\pi/8$ through a comparison collar of equal width to $\pi/4$ costs at least **0.00232905**. This estimate does not assume the two-profile split. If all of the larger disturbance 0.00040389329 went into this new longitudinal field, the plateau magnitude would be at most 0.41643. At unit magnitude the outer endpoint could reach at most $x=0.50902$ even ignoring field energy elsewhere. The comparison collar is a probe, with no assumed physical electron size.

## Bound all cuts when the axial profile is preserved

Put $u(x)=\int_0^x P=M(F)$, where $M(F)=F(15-10F^2+3F^4)/8$. Nonnegative occupations give $-1/\beta\le dQ/du\le1/\alpha$. With $Q(0)=Q(1)=0$ in this mass coordinate, a negative plateau of magnitude $q$ from $a$ to $b$ needs

$$
 q\le\min\{u(a)/\beta,\ (1-u(b))/\alpha\}.
$$

This limits the single $\pi/8$ cut to 0.65360 and the comparison collar to 0.07971. To reach one unit requires $a=b$ and $u(a)=\beta$. This gives the unique depth $x=0.272084$ and complete separation of the supports. The ideal step costs 0.00062611 in radial field energy alone. The step is a limiting density, with no regular spinor asserted. The opposite sign interchanges $\alpha,\beta$.

A bound that allows the cut to move follows without assuming monotonicity of the material density. If $Q=-q$ at $u_0$, its magnitude dominates the triangle with peak $q$, left slope $1/\beta$ and right slope $-1/\alpha$, truncated below at zero. Since $F'=\sin^2(2f)/\int\sin^2(2f)$, $F'\le D=F'(0)$ and $x\ge F/D$. The energy kernel in the mass coordinate is bounded below by the increasing function

$$
 \frac{1}{2\zeta N\Lambda s^3 P}
 \ \ge\ \frac{4\sec^3(F/D)}{15\zeta N D\Lambda^3}.
$$

Hence the earliest allowed triangle, $u_0=\beta q$, gives a lower bound for all cuts. For $L_q(u)=\max(0,\min(u/\beta,(q-u)/\alpha))$, this is

$$
 rH_{\rm long}\ge
 \int_0^{M^{-1}(q)}
 \frac{L_q(M(F))^2\sec^3(F/D)}{2\zeta N D(1-F^2)}\,dF .
$$

At $D\simeq1.04805806$ this bound gives 0.00056610 for one unit. Inverting it at the larger disturbance gives an upper bound of **0.92871** at any symmetric depth cut. The formulas are analytic under the stated assumptions. Numerical values use the reconstructed 40-wave, 28-shear profile and two quadrature orders, without a continuum error certificate.

These are requirements for storing a new longitudinal field. A pre-existing charged preparation, energy released from the parent or altered angular and normal states would change the budget. The tests do not identify an excitation as a physical electron or derive its measured charge.
