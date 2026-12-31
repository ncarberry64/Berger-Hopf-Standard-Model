# Can the parent carry the knot through a full recovery?

[Whole system](BHSM_SYSTEM.md) · [Previous result](BHSM_RECOVERY.md) · [Replay](BHSM_CONTINUE.md#continue-with-the-full-cycle) · [Saved results](../artifacts/systems/cycle.json)

**The contact has a direction of recovery, but the tested mechanisms cannot carry it through the complete cycle.** Squeezing the contact makes it push back. A layer can also take up momentum while the contact narrows and pass it back as it widens. Two problems remain. The tested stresses leave a net pressure deficit, and the electromagnetic response can make the present winding measure undefined before the prescribed radius returns. These conclusions are conditional on the models below.

The starting point is `664eeb27`. The [five saved inputs](../scripts/bhsm_cycle.py) retain the formation state, opposite-side compensation, common electromagnetic field, reference energy and earlier local recovery calculation. No formation reset, extra copy of the field energy, new fit, or change to the [18 open requirements](../artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json) enters this study.

## Follow the disturbance forward

The [earlier result](BHSM_RECOVERY.md) compares a disturbed knot with an undisturbed knot that is itself moving. Their weight difference initially shrinks on the indicated branch. The short protection interval and initial force are compatible with later loss of the winding measure.

There are **two distinct ways to narrow the same contact distribution**. They agree on what the contact looks like at an instant. They give different answers when the material is varied.

| What changes | What the calculation gives | What stops a full solution |
|---|---|---|
| [The contact profile on fixed material](cycle_width.md) | A restoring point at about **92.34%** of the initial tangent-of-depth scale. Release from rest could carry it inward to about **83.4%** before it widens again. | This requires a specific state-dependent derivative of the normal energy. The parent has yet to supply that law and its inertia. |
| [The material carrying a fixed profile per label](cycle_material.md) | The existing join gives finite positive inertia. The isolated extra load initially drives narrowing, with $V_0D\,\delta\ddot a/\Pi\simeq-0.19114$ in the width projection. | Even after granting both earlier cancellations, a smooth material acceleration cannot absorb the sixth-order force at either pole. At identity the missing energy gradient is about $+1.29664\,\Pi\rho^6$ in pole distance $\rho$. |

The width percentages refer to the dilation in $\tan y=e^a\tan x$. Neither is a measured electron size. The second calculation's inertia cannot be inserted into the first calculation's turning integral. There is no derived physical period.

## Work backward from a successful return

1. **Pressure must reach every layer.** At a fixed depth the pressure equals the angular thrust above it plus the rate of change of the radial momentum above it. That rate can reverse on the return stroke. It contributes zero to the cycle integral if the momentum returns. The [transfer calculation](cycle_transfer.md) reconstructs both strokes and accounts for a moving contact boundary. On the first width path, even granting inverse-square radial scaling of the whole squared normal cost, the two tested stresses leave more than **0.27% of the integrated angular pressure trace** to be supplied elsewhere. This is a lower bound over the full range, including the turns. The same action must provide any additional angular work.
2. **Winding must stay defined throughout.** With the saved central preparations, the [field and rank test](cycle_rank.md) forces a zero of the upper occupied rest block somewhere in $0.06<\tau<0.80$ if the specified small-response bounds persist. This includes equal initial weights. The two columns lose independence at one or more points, so their relative winding cannot be followed continuously by the existing definition. The proof permits disturbances that break axial symmetry. It gives no subsequent integer and no physical electron lifetime.
3. **A returning radius does not establish a returning field.** In the separate [charge and current test](cycle_return.md) the charge dipole at $\tau=1$ lies between 0.52 and 0.56 after starting near one, and the current moment is below −0.83 after starting at zero. Exact recurrence of both patterns in the fixed chart is excluded through 6.18 under that test's bounds. Return to a moving reference is a different criterion. A zero of one current moment between 6.18 and 6.4 does not prove recovery.

Time one is one period only in the prescribed breathing comparison. A material cycle could be faster or slower. The pressure test covers any duration in its stated domain. The rank result obstructs any proposed protection extending through time 0.80 under its hypotheses. The separate current test uses Coulomb gauge, larger bounds and a different analytic weight. The two calculations cannot be joined by simply equating their bounds.

## Can changing width alone move the field far enough?

Test the homogeneous projection $R_{\rm angular}=R_p/\zeta(a)$, starting at $a=0$. Keep the local mass fixed for this contribution. A responding local mass, scalar alignment, shear and other terms must be counted in the remaining operator. This separates a geometrical effect from the rest of the feedback.

For $b=\sin^2 y$ and expectation with the angular weight, $B=\partial_a\log\zeta=\langle b\rangle$. Thus
$$
 B'=2B-\langle b^2\rangle-B^2\ge B(1-B)\ge0.
$$
The validated $B(0)<0.107$ gives $1\le\zeta(0)/\zeta(a)\le e^{0.2(0.107)}<1.022$ throughout $-0.2\le a\le0$. The inner turn already exceeds the earlier radius excursion for fixed $R_p$, so we bound the **mass term** directly. Allow an additional relative parent-radius excursion of at most $1/128$. Then
$$
 \mu_0\left|\frac{R_p}{R_{p0}}\frac{\zeta(0)}{\zeta(a)}-1\right|
 <0.000014.
$$
This holds for either stroke at any speed in the conformal description. If the remaining Dirac terms cost at most $0.000036$ and the Maxwell metric disturbance at most $0.0001$ in the [specified temporal gauge norms](cycle_rank.md#exact-conditions), even this combined motion stays inside the rank obstruction. The earlier launch bounds fit initially. They give no such guarantee for the actual parent evolution. Width dependence of other operators or changes in intrinsic mass are additional physical responses.

## Which calculation would change the answer?

The [redistribution study](BHSM_REDISTRIBUTION.md) now follows the pressure deformation into a moving round charged system with the scalar and neutral fields responding. It also tests an independently adjusting normal state and a returning field with extra current.

Derive the depth-dependent normal state together with the material and radial metric variation from the same parent action. First test its gradient at both poles and its pressure integral, including any change in angular loading. Carry that same response into the scalar-aligned charged evolution. The [late-face sign test](cycle_rank.md#a-target-for-a-stronger-parent-response) gives a necessary positive amplitude correction greater than $0.000161$ if the other faces and pivot retain their signs and invertibility. A different route has to track where those hypotheses fail.

Compare the disturbed and reference histories at a common clock without resetting their phases. Check the two minimum singular values over space and time along with the two pressure balances. Until one trajectory passes these tests together, the proposed parent support remains an open physical mechanism.
