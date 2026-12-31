# When can a disturbed knot recover without losing its winding?

[Systems map](BHSM_SYSTEM.md) · [Previous restoration result](BHSM_RESTORATION.md) · [Calculated results](../artifacts/systems/recovery.json) · [Continue](BHSM_CONTINUE.md#continue-with-winding-during-recovery)

**For a range of parent responses, the disturbed pattern begins moving back toward the undisturbed one while its winding stays intact.** The result covers every direction on the sphere and every linked initial mixture of the two selected modes. It applies for a common short time under the conditions below. How long the response lasts and whether the knot completes a return remain open.

This extends `7fc5330e` using the original preparations. In Norman P. Carberry's account of [induction](BHSM_INDUCTION.md), the parent continually transfers organization to the excitation and receives a response. To test that idea we ask two questions about the same launch. Does the disturbance decrease? Does the local pattern remain defined while it decreases? The first is a comparison with a moving reference. The second must hold even where the amplitude is smallest.

## How the three responses work together

1. **The charge distribution fixes the field.** The two occupied states and the two missing states in the [opposite-side example](parent_antipode.md) have zero total electric charge. Locally they separate charge and excite an electric field. Enforcing both neutral charge constraints adds a second longitudinal component. The total field energy is $16/15$ of the earlier electric energy.
2. **The shared scalar carries the remaining neutral momentum.** In the [chosen preparation](recovery_scalar.md), the material scalar rotates as the charges separate. Its rotation affects the rest components of the knot before the change in the size of the mass term takes effect. If the sphere is held round, some initially linked states very near the upper edge still reach a zero.
3. **The parent geometry responds to that same energy.** The [nonlinear constraint](recovery_joint.md) includes the charged matter, the two field components and the rotating scalar. It changes the mean radius and the shape. With the original spinors kept through that change, the two places where the winding could fail initially move apart for sufficiently strong response in the tested range. The [mode balance](recovery_weights.md) begins to improve relative to an undisturbed preparation evolving under the same laws.

The calculation uses a four-dimensional Einstein comparison, a nonzero scalar defining the rest frame and the local gauge kinetic weights already used in BHSM. The antipodal preparation is a neutral collective change in occupation. Deriving a localized physical electron and its enclosing material is still necessary.

## What is protected, and for how long?

Write $s=2p-1$ where $p$ is the fraction of the lower spatial mode. The saved linked interval is approximately $-0.00005944407<s<0.00005947235$. The strength $\gamma=\kappa R_0/V_0$ is dimensionless in the comparison. No measurement was used to choose it. The intervals below are sufficient tests, with a gap between them.

| Test | Result | Scope |
|---|---|---|
| [Responding geometry](recovery_joint.md) with $2\times10^{-10}\le\gamma\le5\times10^{-6}$ | Both possible local zeros move outside the original linked interval. The relative degree remains $-1$ while the disturbance begins to decrease. | All linked initial weights, some common positive time assuming a smooth family of solutions. No numerical duration follows from this local argument. |
| [Weak response](recovery_joint.md#why-the-result-covers-the-entire-sphere) with $0\le\gamma\le5\times10^{-11}$ | The upper zero moves into the linked interval. Some preparations near that edge reach a zero at arbitrarily short times. | Different times correspond to different initial weights. The result gives no lifetime for the central state. |
| [Explicit time bound](recovery_margin.md) for $|s|\le\mu_0/30$ | Both rest blocks remain invertible across the sphere for at least $1/40$ of a prescribed cycle, 50 times the earlier interval. | The electromagnetic field evolves. The metric, scalar and additional neutral potentials must stay within the stated bounds for the whole interval. The joint launch meets the initial bounds. Their later values remain to be established. |

### Why the two local tests hold at the same time

Use the scalar-aligned frame and the fixed charge convention of the [projected weights](recovery_weights.md). Write $S(\tau,s)$ for the measured imbalance and $D(\tau,s)=S(\tau,s)-S(\tau,0)$ for the disturbance with the common drift removed. The calculation gives $S(0,s)=s$, $\partial_\tau S(0,s)=0$ and
$$
 \partial_s\partial_\tau^2 S(0,s)<-4\times10^{-6}.
$$
The initial acceleration of the reference itself is negative. Resetting it to equal weights at each time would give the wrong comparison. For a common smooth evolution, compactness of the closed weight interval preserves the strict derivative sign for sufficiently small time. Thus $\partial_s S$ starts at one, stays positive and decreases. Integrating that derivative from zero to $s$ gives $0<|D(\tau,s)|<|s|$ and decreasing $|D|$ for every nonzero disturbed weight in that time interval. Intersect it with the common positive interval from the all-direction zero test. This proves initial recovery with preserved winding on the stated branch. It supplies no exponential decay rate.

## What the surrounding material must still do

The [full-cycle study](BHSM_CYCLE.md) now tests finite changes of width, pressure transfer and the time at which the winding can fail. It distinguishes an initially restoring force from protection over a whole cycle.

The scalar that carries neutral charge and the material that sets the depth of the enclosure have distinct equations. We tested whether the saved material profile can regularize the pressure and hold a stationary width through the same normal energy. [The two requirements disagree](recovery_pressure.md). In units of the angular pressure trace, the required energy derivative is about **0.02704** for finite pole stress and **0.02922** for stationary width. Meeting the first leaves a width force of magnitude about 0.795% of that trace. The result rules out that particular static balance. A changing width or additional material stresses require their own equations.

The next calculation must evolve the normal width and the geometry with the same field energy and work on both sides. The [metric comparison](recovery_metric.md) shows why fixing the mean radius or changing the state at formation would change the answer. Determine the coupling from the parent action, enforce both pole conditions and track the two smallest rest-block singular values until the first return. The reference action and all [18 open requirements](../artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json) are unchanged.
