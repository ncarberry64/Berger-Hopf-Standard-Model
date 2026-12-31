# Angular motion of the spacetime differential on the join

[Main study](BHSM_ANGULAR_SUPPORT.md) · [Angular constraint](axial_tensor.md) · [Available energy](axial_shift.md) · [Calculation](../src/bhsm/systems/support_join.py) · [Tests](../tests/test_systems_support_join.py)

**Angular momentum belongs to the spacetime differential.** In Norman P. Carberry’s clarification the geometry of the excitation can redirect the flow without itself spinning. The displacement used here is a test of relative motion on the spacetime side. It assigns no velocity, inertia or angular momentum to the pure-energy geometry. The earlier signed projector enters only through its saved contribution to the angular constraint.

The [retained join](../theory/ae3_reciprocal_join_localization_enclosure.md) contains a material label and a Hopf phase. The radial label has no angular velocity. The selected odd-FR ray has $\langle J\rangle=0$ and $\langle J^2\rangle=1/4$. The second moment contributes an energy. It supplies no directed current. To test a possible angular response, allow an angular variation of the map already present in the [Lorentzian join comparison](BHSM_AETHER_LORENTZIAN_CHILD_GALERKIN_V15_44.md). This goes beyond the radial truncation. Its identification with the actual differential around a spike or inside a gap is open.

## Which displacement is observable?

Use the round lift at the saved radius, $R=\zeta r$, $R_F=2R$, $\tau=t_{\rm proper}/r$. Define signed depth $x=\pi/2-2\chi$, $s=\cos x$, $A=\cos^2\chi=(1+\sin x)/2$, $B=1-A$ and $AB=s^2/4$. Brackets denote integration over both sides with $dx/2$. On unit quaternions $u,v$ the [diagonal quotient](BHSM_AETHER_DIAGONAL_SP1_M4_ATTACHMENT_V15_50.md) has $q=uv^{-1}$. For an imaginary unit $i$ set
$$
 a=B\theta+\gamma,\quad d=-A\theta+\gamma,\qquad
 \eta=\left(\cos\chi\,e^{-ia/2}u,\,
             \sin\chi\,v u^{-1}e^{-id/2}u\right).
$$
A common right multiplication of $u,v$ carries both outputs by that same right multiplication. The quotient reads $e^{-i\theta/2}q$ and is independent of $\gamma$. The half factor uses the angular generator convention of the shift constraint. At fixed $\gamma$ the $\theta$ tangent is horizontal at the identity. Its two weighted components cancel against every common-right tangent, since $AB-BA=0$. Its squared norm is $AB/4=s^2/16$. The $\gamma$ tangent has squared norm $1/4$. Hold the spacetime coordinate frame and the connection convention fixed in taking this variation. A simultaneous relabeling of the map and spacetime coordinates could not supply an additional source.

The squared moduli of the two output quaternions are unchanged. The join label $F=(2x+\sin 2x)/\pi$ and weight $\Lambda=1-F^2$ therefore stay fixed. This isolates an angular response without adding a second width variation.

## Variation of the existing kinetic and gradient terms

Use the same [bare material response](return_material.md) as the earlier width test. Define
$$
 V_0=\pi^4 R_F^7/2,\quad X=7/R_F^2,\quad K=1+X^3,\quad
 I_H=V_0 K\langle\Lambda s^3\rangle .
$$
For $L(X)=-V_0\langle\Lambda s^3(X/2+X^4/8)\rangle-1/(8I_H)$ the derivative is $-V_0\Lambda s^3(K-3X^2/(4I_H^2))/2$ relative to the bracket measure. The FR subtraction occurs once. Assume the angular derivatives enter the same $X$ using the identity-map metric and no independent change in the background angular connection. Time conversion and the horizontal tangent norm give
$$
 m=m_0 W,\quad W=\Lambda s^5,\quad
 m_0=\frac{V_0}{16r}\left(K-\frac{3X^2}{4I_H^2}\right),\qquad
 m_\gamma=\frac{4m_0}{s^2} W .
$$
In the angular shift convention of the [constraint calculation](axial_tensor.md), the horizontal velocity in the normal frame is $\dot\theta+b_\tau$, with $b_\tau$ twice the metric shift in the unit invariant frame. The incremental kinetic energy is $\langle m(\dot\theta+b_\tau)^2+m_\gamma\dot\gamma^2\rangle/2$. A constant change of rotating frame can trade a constant term between $\dot\theta$ and $b_\tau$. It cannot change their sum.

For a prime denoting $\partial_x$, the additional radial gradient is proportional to $Aa'^2+Bd'^2=AB\theta'^2+(\gamma'-A'\theta)^2$. There is also a derivative of the second quaternion along the first sphere. Differentiating $u^{-1}e^{-id/2}u$ along its three unit directions gives a sum of squared commutators $8\sin^2(d/2)$. The extra contribution to $X$ is $8B\sin^2(d/2)/(A R_F^2)$. Together they give the quadratic spatial cost in $rH$ units
$$
 V_2=\frac1{2\zeta^2}\left\langle m_\gamma\left[
 AB\theta'^2+(\gamma'-A'\theta)^2+\frac{2B}{A}(\gamma-A\theta)^2
 \right]\right\rangle .
$$
The expression is nonnegative. It vanishes for constant $\theta$ and $\gamma=A\theta$, the rigid left rotation of $u$. Freezing the companion at $\gamma=0$ leaves $\langle m(\theta'^2+3\theta^2)\rangle/(2\zeta^2)$. Its apparent restoring term even for constant $\theta$ depends on that restriction. It would be incorrect to infer a spring for the unrestricted rigid mode.

The canonical current is $j=m(\dot\theta+b_\tau)$. In the enlarged angular tangent, invariance under $\delta\theta=\epsilon,\ \delta\gamma=A\epsilon$ conserves $\langle j+A m_\gamma\dot\gamma\rangle$ when there is no external torque and no flux at the tips. A nonuniform horizontal transient generally sources the companion equation through $(m_\gamma A'\theta)'-2m_\gamma B\theta$ at $\gamma=0$. Its continuation would have to include the fiber connection and the full constraint. The torque-free stationary comparison below has $\theta=\gamma=0$, for which both spatial derivatives of the potential vanish. Its total angular current is zero by construction.

## Work backward from the saved mismatch

Hold both the positions **and velocities** of the projected waves fixed in this test. Call the saved angular density per $dx/2$ $\mathcal L_0$. It integrates to zero. Redistribute the angular current with no net addition. Define
$$
 \mathcal D=-W^{-1}\partial_x(W\partial_x),\quad
 I_\tau=\zeta\,2\pi^2 R,\quad
 \ell=\mathcal L_0/W,\quad u_j=j/(m_0 W).
$$
The [eliminated angular shift](axial_shift.md) has energy derivative $\xi=-b_\tau$. Its weak equation is $\mathcal D\xi=8(\ell+m_0u_j)/I_\tau$. Choose the weighted mean of $\xi$ to vanish. Use the regular weighted even modes of $\mathcal D$, normalized with $W\,dx/2$ and omitting the constant. The 48-function polynomial comparison removes the constant after diagonalization. Its mass and derivative matrices come from the same weak form. No shifted trajectories from the earlier calculation are repeated.

For mode $\lambda>0$, the energy of the differential current and remaining shift is
$$
 H_\lambda=\frac{m_0}2 u_{j,\lambda}^2+
     \frac{4}{I_\tau\lambda}(\ell_\lambda+m_0u_{j,\lambda})^2 .
$$
Stationarity at fixed generator requires $u_{j,\lambda}+\xi_\lambda=0$. Thus the unique quadratic minimum gives
$$
 m_0u_{j,\lambda}^*
 =-\frac{a_0}{\lambda+a_0}\ell_\lambda,\qquad a_0=\frac{8m_0}{I_\tau}.
$$
Here $m_0u_{j,\lambda}^*$ is the coefficient of $j_*/W$ in the weighted basis. This current is selected by the response of the differential to the imbalance. Its coordinate displacement is stationary, while the velocity relative to normal observers is generally nonzero. The result suppresses broad variations more strongly than rapidly changing ones. The tested share is $-\langle \sin^2x\,j_*\rangle/\langle\sin^2x\,\mathcal L_0\rangle$. It measures an angular moment. The fraction of flow transmitted by an opening is a different quantity.

## What the energy comparison depends on

The earlier [bare join inertia](axial_material.md) uses $\kappa_1=1$. The [projected wave comparison](retarded_caps.md) freezes $K_{F5}=1$. Their relation is consequential. The raw [fiber coefficient](BHSM_AETHER_DIAGONAL_SP1_M4_ATTACHMENT_V15_50.md) at $\kappa_1=1$ is $C=\pi^2 R_F^5\approx414.45$. Four sensitivity checks keep the **saved wave and shift equations** fixed and vary only how the join coefficient would be expressed in them. No convention here is chosen by agreement with the required moment.

| Normalization used for the tangent | $m_0$ | Opposing share | Combined shift and motion cost $rH$ |
|---|---:|---:|---:|
| Earlier bare join | 2789.05 | 98.03% | 0.00002380 |
| Divide the quadratic action by $C$ | 6.72949 | 10.70% | 0.00098601 |
| Also absorb the frozen weight $K$ into the coefficient | 1.38240 | 2.40% | 0.00107414 |
| Set the linear $X$ coefficient to $1/C$ and keep the quartic coefficient fixed | 2217.49 | 97.53% | 0.00002973 |

In the last row recompute $I_H$ with $K=1/C+X^3$ as in the [general kinetic derivative](BHSM_AETHER_CYCLE_SIGMA_COEFFICIENT_RECONSTRUCTION_V15_10.md). These are inequivalent comparisons. Dividing the full action by a constant would in general also change how charges, the FR term and other sectors are normalized. The table alone does not identify a common physical action. The larger saved extra energy is 0.00040389. The first and fourth comparisons pass this particular energy and moment test, while the other two fail. The unchanged wave fields have yet to be varied together with this current.

## Why availability does not imply recovery

In the restricted horizontal transient with $\gamma=0$ and the weighted mean of $\theta$ fixed, $\dot\theta=u_j+\xi$ and $\dot u_j=-(\mathcal D+3)\theta/\zeta^2$. Each nonconstant mode has
$$
 \omega_\lambda^2=\frac{(\lambda+3)(1+a_0/\lambda)}{\zeta^2},\qquad
 u_{j,\lambda}(\tau)=u_{j,\lambda}^*(1-\cos\omega_\lambda\tau)
$$
for an initial state of zero material displacement and zero normal current. The original shift energy, 0.00109960, is already larger than the saved disturbance budget. The shift, current and deformation conserve this sum. The bare comparison overshoots the required moment and returns toward zero support during the two trips. Its stationary minimum would have to be prepared beforehand or reached by transferring energy elsewhere. The horizontal transient is a control, with neither a full vertical equation nor physical damping.

A second obstruction concerns regularity. At pole distance $\rho$, $W$ vanishes as $\rho^8$ while the projected wave load begins at order $\rho^6$. In the stationary equation $(\mathcal D+a_0)\xi=8\ell/I_\tau$, the finite mass term does not remove the logarithmic leading shift. The compensating current behaves as $\rho^8\log\rho$ and leaves the leading load in place. The other local homogeneous branch has divergent shift energy. Cancelling the full leading density by setting $j=-\mathcal L_0$ would instead require normal angular velocity of order $\rho^{-2}$. A regular joint solution needs the wave load, the near-tip domain or the supporting degrees of freedom to change. The stationary estimates establish neither a microscopic origin for the available paths nor restoration of an electron.
