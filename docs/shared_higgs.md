# A common background driven by three charged families

[Main result](BHSM_STATE.md) · [First-order bounds](radial_bounds.md) · [Finite calculation](../src/bhsm/systems/shared_higgs.py) · [Independent tests](../tests/test_systems_shared_higgs.py)

**Formation sets the initial condition. After formation the same state evolves continuously while the field it encounters also changes.** This calculation uses the neutral component of the [existing intrinsic Higgs doublet](../theory/ae31_c2_intrinsic_m4_lepton_action.md) as one explicit shared background. It tests that sector of the proposal. Other contributions to the environment remain possible.

## First send a small signal

The [retarded radial calculation](radial_bounds.md) differentiates the homogeneous field with respect to a small occupation change. It proves a sign for the isolated amplitude response on the supplied short paths, and follows the changed field into a recipient of the same or another family. For $M_H L\le1$ an increase of the specified pair occupation lowers the radial amplitude. The hidden radius variation weakens this decrease and the visible variation strengthens it. The returned radial contribution lowers the recipient's energy and raises its $Z$ expectation for the stated range of recipient mass ratios. The electric current along the chosen axis has the opposite sign to $Z$ for a lepton.

This derivative is evaluated at zero added occupation. The calculation below instead retains one full relative occupation swap per family, evolves the backgrounds and the spinors together and includes the angular equation. The first-order bounds do not enclose the complete finite evolution.

## Keep one scalar and both neutral components

Take $H^0=v_0(a+ib)/\sqrt2$, $v_0^2=2\nu^2$, $g_f=Y_f/\sqrt2$, $m_f^0=g_f v_0$, $k=\lambda_H v_0^2$, $W=Vv_0^2$. Use proper time and the right-positive Pauli convention of the [current calculation](slice_current.md). The off-diagonal entry in the upper right is $m_f^0(a-ib)$, so $h_f=m_f^0(aX+bY)+pZ$. Interchanging the left and right coordinates changes the $Y$ convention as well. Use the positive spatial sign $p=3/(2R)$.

For each family let $s_f=(x_f,y_f,z_f)$ describe the occupied leg and subtract its transported complement on the same spatial spinor. In a prescribed round metric, a classical homogeneous scalar driven by just these finite Dirac differences obeys

$$
\begin{aligned}
\dot s_f&=2(m_f^0 a,m_f^0 b,p)\times s_f,\\
\dot a&=P_a/W,\qquad \dot b=P_b/W,\\
\dot P_a&=-Wk(a^2+b^2-1)a-2\sum_f m_f^0 x_f,\\
\dot P_b&=-Wk(a^2+b^2-1)b-2\sum_f m_f^0 y_f .
\end{aligned}
$$

These are the scalar Euler equations with the two occupation differences evaluated per Pauli axis. The finite matter amplitude multiplies no additional degeneracy. The same $(a,b)$ enters every spinor. The instantaneous local mass parameter is $m_f^0\sqrt{a^2+b^2}$, so a common fractional change cancels from all mass ratios in this sector. It still produces different responses of the normalized legs. Separate changes to the Yukawa weights or dressed vertices would need their own calculation.

This is a prescribed classical source truncation in a fixed temporal frame. We keep the change of the finite occupations and hold the rest of the reference sector out of the field equations. It is not a renormalization of a changing vacuum. Charged scalar components, spatial gauge fields, quantum fluctuations, localized interfaces and metric feedback are omitted. A rotating Higgs component in this frame does not establish a new observable phase.

## Check charge and work independently

Prepare each initial leg on the positive local branch with $(a,b)=(1,0)$ and $P_a=0$. Electric charge and Killing momentum cancel for each pair. Their neutral weak charge need not cancel. In the fixed temporal frame twice the integrated third weak generator is

$$
2Q_3=\sum_f z_f+aP_b-bP_a .
$$

The fermion contribution follows from the left population. The neutral scalar has $T_3=-1/2$ and its angular momentum supplies the other term. Direct differentiation cancels the two torques. Hypercharge is opposite here. Choose $P_b=-\sum_f z_f$ at formation for this homogeneous compensated comparison, and vary it with the prepared legs. A different parent or support sector could supply part of that charge instead. This accounts for the homogeneous charge constraint only. A circulating spatial current still drives omitted gauge modes.

Define $K_s=(P_a^2+P_b^2)/(2W)$, $U_s=Wk(a^2+b^2-1)^2/4$ and

$$
E=2\sum_f\left[m_f^0(a x_f+b y_f)+p z_f\right]+K_s+U_s,\qquad
\Pi=2p\sum_f z_f+3(K_s-U_s).
$$

The exchange terms in $\dot E$ cancel before summing the geometry work. The identity $\dot E+(\dot R/R)\Pi=0$ follows since $\dot p=-p\dot R/R$ and $\dot W=3W\dot R/R$. The electric source in structural units is $j=-2\sum_f z_f$. The [tests](../tests/test_systems_shared_higgs.py) verify these identities symbolically, check phase and family conventions, perturb the scalar stiffness and remove one source to check its effect on another family.

## Finite response on the saved interior

Use the same 368 interior steps as the fixed-mass comparison. At a radius jump carry the spinors, the scalar and the canonical momenta continuously. Sum the exact energy differences across jumps at fixed canonical data, including the first and last jumps. No independent work adjustment is fitted.

The **dimensionless controls** use the saved family weights, $m_\tau^0/p_i=1$ at the reference, and a positive test quartic $\lambda_H=1/8$. These last two choices are illustrative, not supplied physical constants. The initial scale $v_0$ remains fixed under the radius variations. The reference radial frequency times the elapsed time is about $0.01558$.

| Final quantity | Reference | Hidden radius derivative | Visible radius derivative |
|---|---:|---:|---:|
| Common fractional mass shift | $-2.7001\times10^{-14}$ | $1.8283\times10^{-18}$ | $-9.7987\times10^{-15}$ |
| Integrated electric current | $-5.41061$ | $-8.7661\times10^{-6}$ | $-0.103807$ |
| Current difference from frozen scalar | $-1.4610\times10^{-13}$ | $2.4683\times10^{-18}$ | $-5.5826\times10^{-14}$ |
| Energy including scalar | $10.30031$ | $-0.00030117$ | $1.18529$ |

The feedback is small on this short dimensionless example. No size or sign of a measured effect follows. The independent [linear bounds](radial_bounds.md) concern the separate radial derivative. The three family current derivatives retain their frozen-comparison signs in this finite test.

The script uses fourth-order Runge–Kutta within each constant segment, 50 decimal digits and a complex step of $10^{-18}$ for the two analytic radius derivatives. The maximum absolute change between one and two time steps per segment was below $10^{-20}$ on the integrated outputs. Charge, purity and work residuals, including the differentiated residuals, were below $10^{-22}$. These checks measure numerical consistency. They do not bound physical model, interpolation or truncation errors. A finite-difference test independently checks the differentiations on a separate short profile.

The [enclosure calculation](enclosure_balance.md) includes all charge, momentum and energy inventories in a local transfer. Its illustrative field and flux numbers are separate from this homogeneous experiment. A physical localized calculation must supply the actual spatial source, returning fields and boundary motion on one solution.
