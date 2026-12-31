# Induction as the continuing transfer of a pattern

[Systems map](BHSM_SYSTEM.md) · [Launch state](parent_antipode.md) · [Calculation](../scripts/bhsm_induction.py) · [Tests](../tests/test_systems_induction.py) · [Results](../artifacts/systems/induction.json)

Norman P. Carberry uses **induction** broadly for the transfer of a pattern. In his account, the parent geometry keeps shaping the excitation through the ongoing flow of spacetime. The excitation in turn diverts the flow. Inertia, spin and charge are places to look for that relationship. This use extends beyond electromagnetic induction. It leaves the detailed coupling in each case to be found.

In the [author’s clarification about electric twist](BHSM_MIXED_FLOW.md), the excitation carries its own electric orientation. A test of induction after formation should hold that initial orientation fixed and vary how the parent responds.

The [earlier account of persistence](BHSM_KNOT_RESPONSE.md#what-bhsm-means-by-persistence) allows a pattern to survive while its carrier changes. Induction adds a question about what happens **after formation**. If the parent changes now, which features of the excitation follow it? If the excitation is disturbed, what does the parent do that helps restore it? Keeping a winding number, exchanging energy and recovering a pattern are three different tests.

**Later optical comparison.** The [radial induction calculation](BHSM_RADIAL_INDUCTION.md) tests transfer into the circulating wave and the flow of energy back out of the parent. It uses the optical parent and its own coefficients.

## How to recognize the transfer

Follow one preparation. Change the parent history while retaining the initial excitation, the reference population and the electric contact. Compare at the same clock reading. Track both the pattern and whatever carries the reaction.

| Channel | What to compare | What must balance |
|---|---|---|
| Charge | The moving charge distribution and the current across a surface that follows the knot | The charge of the local region changes by the current relative to its boundary. Total signed charge stays fixed on the closed surface. |
| Spin and orientation | The response to a change of the parent's differential rotation at fixed overall rotation | Account for angular momentum of the excitation, field and parent. An orientation response alone cannot establish electron spin. |
| Inertia | The change of the [energy versus momentum relation](BHSM_ENVIRONMENT.md) when the same parent and excitation move together | Include the momentum and stress of the surrounding disturbance and subtract the matched parent. A change in stored energy alone does not determine inertia. |

A stationary pattern can exchange equal amounts in opposite directions. The geometry can also constrain a pattern without net power transfer. Test the spatial distribution, relative phase or response to a disturbance even when a total is constant.

## A first test with the saved charged state

Use the [opposite-side launch](parent_antipode.md) at `49230972`. It has two occupied modes and two missing states. It is neutral overall. Let $t=-w_3$ label a comoving position on the unit sphere. Write $\rho$ for signed number density multiplied by volume and $d=\langle t\rho\rangle$ for its first spatial moment with normalized spherical measure. This measures the separation of the two signs. The energy dipole that vanished at launch is a different moment.

Compare a static round parent with a prescribed $R/R_0=1+\epsilon\sin^2(\pi\tau)$, $0<\epsilon\le1/128$, at fixed physical mass $m$. The comparison uses the same initial Gauss field, zero free transverse data and smooth local solutions on both spheres. Use the conformal clock $d\tau=dt_{\rm proper}/R$. The two initial spinors have positive rest energies $E_j=\sqrt{k_j^2+\mu_0^2}$ with $k_1=3/2$, $k_2=5/2$ and $\mu_0=mR_0$. Write $b=\alpha_1^\dagger\alpha_2$ at launch and $\omega=E_2-E_1=4/(E_1+E_2)$.

**The pattern begins to change even if the parent is held still.** At launch $d=b$, $d'=0$ and $d''=-\omega^2 b$ for both preparations. The difference between them first appears at fourth order.

### Find the effect of the changing radius

In the volume-rescaled [round Dirac system](finite_state.md), let $H=XD+\mu Z+\Phi-X\boldsymbol\sigma\cdot A$ with $\mu=mR$, spatial Dirac operator $D$ on the unit sphere and scalar and vector potentials in the common conformal units. The current observable $W=i[H,t]=X\boldsymbol\sigma\cdot\nabla t$ is independent of the radius. By continuity $d'$ is the signed expectation of $W$ across all four legs, and $d''$ is that of $i[H,W]$. The scalar potential commutes with the local current. At launch $A=0$, so the free equation gives these two derivatives exactly.

For the free launch, $d=\Re(\alpha_1^\dagger\alpha_2)$ and $H_j=-k_jX+\mu Z$. Twice differentiating the overlap gives $d''=-d-2\mu\Re(\alpha_1^\dagger iY\alpha_2)$. The constant-radius free overlap gives $b\cos(\omega\tau)$. Comparing them fixes the signed expectation of $i[Z,W]$ at launch to $(1-\omega^2)b/\mu_0$.

Let $\Delta$ mean moving minus static. The first change in the Hamiltonian is $\Delta\mu\,Z=\mu_0\epsilon\pi^2\tau^2 Z+O(\tau^4)$. With identical initial data the rescaled states and their first spatial derivatives agree through order two. This follows by differentiating the evolution at zero, since $\mu'(0)=0$ in both histories. The conformal transverse Maxwell equation has identical data and initial source, so its potential also agrees through order two. Thus the only second-order difference in $d''$ is the explicit mass term. Integrating twice gives
$$
 \Delta d\big|_\tau=\frac{\epsilon\pi^2 b}{12}(1-\omega^2)\tau^4+O(\tau^5).
$$
The coefficient is positive at nonzero mass since $\omega<1$. It vanishes in the zero-mass limit of this formula. That limit also loses the saved margin protecting the winding.

### Match the observer clocks

A comoving observer measures $s=t_{\rm proper}/R_0=\tau+\epsilon\pi^2\tau^3/3+O(\tau^5)$ for the moving case. The static case has $s=\tau$. Substitution in the common initial curvature adds $\epsilon\pi^2 b\omega^2s^4/3$. Therefore
$$
 \Delta d\big|_s=\frac{\epsilon\pi^2 b}{12}(1+3\omega^2)s^4+O(s^5).
$$

At the saved scale, per unit $\epsilon$, the equal-conformal-time coefficient is about $4.36\times10^{-8}$. Converting clocks adds about $3.29$. These are coefficients of a local expansion, not measured charge changes. The slightly greater separation for an expanding surface does not establish that a displaced knot returns to its original pattern.

### Account for the work in the same state

The [pressure identity](finite_balance.md) gives $dE=-\Pi\,d\log R$ for total physical energy of the signed state and its field. At launch $R_0\Pi_0=2\sum_j k_j^2/E_j+R_0U_E$, including the Gauss energy once. Hence $R_0\Delta E=-\epsilon\pi^2 R_0\Pi_0\,s^2+O(s^3)$. The intrinsic state loses energy as the prescribed radius grows. In a closed model the returning work needs an explicit recipient. A uniform change of radius respects all six spatial rotations and gives no net angular impulse. The [differential torque calculation](flow_torque.md) provides a separate orientation test on different data.

## What would show that induction sustains the knot?

The [restoration study](BHSM_RESTORATION.md) now tests this proposal. The response of the parent shape reduces one measure of the disturbance while the condition for keeping the winding becomes more restrictive in the same comparison.

Allow a small change of relative phase or orientation after formation. Compare the same disturbance with the parent allowed to respond and with its response held fixed. Measure whether the coupled response confines the winding near the charge and keeps local pressure bounded. Track the opposite work and angular momentum in the parent. A reversible restoring oscillation can demonstrate confinement even without damping. The [launch metric correction](parent_antipode.md#solve-both-metric-constraints-on-the-launch-slice) supplies initial constraints. Its subsequent motion remains to be derived.

The tests use a Fourier example with enough neighboring modes to check the current commutator and the clock conversion independently. The example checks the expansion coefficients only. The analytic argument uses the local equations on the sphere. No claim about the physical electron, a new induction constant or a promoted completion requirement follows.
