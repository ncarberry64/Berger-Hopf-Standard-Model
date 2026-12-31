# Can a nonround parent sustain and restore the particle?

[Whole system](BHSM_SYSTEM.md) · [Continue](BHSM_CONTINUE.md#continue-with-the-nonround-parent) · [Earlier round calculation](BHSM_MOTION.md) · [Saved states and results](../artifacts/systems/nonround.json)

**In the radial spacetime model a small amount of signed charge returns to a depleted particle in the delayed preparations. None of the tested histories rebuilds the particle.** A particle that starts intact changes very little over the available interval. That observation alone cannot distinguish active stabilization from simply having too little time for a loss.

**Author clarification after `dc1a2260`** · [The underlying geometry is pure energy](BHSM_LOCAL_GEOMETRY.md). The rounded appearance belongs to the locally organized spacetime differential. “Nonround” here describes the varying scale factors in the spacetime calculation. The angular shells remain homogeneous and cannot resolve individual spikes and gaps.

This is a conditional calculation starting from `df8e102f`, using the muon and tau channels of the existing recovery test. The electron occurs as a lighter channel. These runs do not establish the long-term stability of an isolated electron, a physical lifetime or the completion of BHSM.

## What the earlier results let us do

Working backward from recovery, the original delayed comparisons returned the heavy sector to 0.94086248 for tau and 0.98361387 for muon after a prescribed hold. To ask whether the parent supplies its own time and response, we give the calculation the stored inward fields and phases. We remove any subsequent imposed hold, reverse motion or reset. A separate test starts with the heavy sector full and no free field excitation. These preparations test different questions.

Working forward, we read the [outgoing nonround geometry](nonround_history.md) and its saved short evolution, then correct the starting velocities and lapse and shift for the additional loads. The original local balance is real within the retained modes. In particular, the interior lapse variation that failed in the round model now cancels to better than $10^{-12}$ in the stored geometry. Changing the material profile alone spoils that balance. The added [charged field](nonround_field.md) and the geometric response therefore enter the [same evolution equations](nonround_dynamics.md).

The test assumes two reflected halves, a common electric contact, a conjugate source pair, one real scalar, and a longitudinal charged field with both frequency signs and one heavy spin projection. It reuses the three incoming field amplitudes in a round reference basis at the starting radius. Their formation, phase and scalar load have been granted. The event that would produce them in this geometry remains to be derived.

## What moves and where the response goes

For delayed tau with 12 shape modes in each spatial series, the two boundary directions change in opposite senses. The resulting boundary radius grows by only **0.00847%**. The contact stays at the same radial coordinate as the interior geometry changes around it.

| Quantity in model units | Launch | Last forward point |
|---|---:|---:|
| Angular radius $A$ | 1.420506 | 1.421217 |
| Angular radius $B$ | 1.414542 | 1.414079 |
| Boundary radius $AB/\sqrt{A^2+B^2}$ | 1.002334 | 1.002419 |
| Boundary lapse | 1.12777 | 1.22039 |
| Interior shift at $\pi/8$ | −0.84063 | −0.79403 |
| Bulk field energy from normal motion and gradients | 3.52592 | 3.77380 |
| Portion in $3\pi/16\le\chi\le\pi/4$ | 3.08231 | 3.30931 |
| Signed field charge | 0.5023793114 | 0.5023791175 |

At the last point about **87.7%** of this bulk energy lies in the quarter nearest the contact, measured in the chosen radial coordinate. The field has a separate wall energy. Its spatial derivatives load the radial and angular directions differently. The shift measures how coordinate lines move relative to normal observers. It cannot be read as a material speed. The two radial light directions at the midpoint have positive coordinate rates throughout the endpoint checks.

The interior gravity contribution to the earlier lapse test is $+0.001103$ at the last point and the added source supplies $-0.001103$. The 12 lapse, 12 shift and total energy conditions are satisfied together to within $4.7\times10^{-9}$ at the checked steps across the six main runs. Larger spatial tests still see a mismatch.

## How much comes back?

The entries below are **heavy-sector weights** $|a_h|^2$ in a signed charge calculation. The charge also includes lighter channels and the difference between the two reference field populations. These weights should not be interpreted as measured probabilities. The [independent return tests](nonround_return.md) distinguish this evolution from a positive-energy comparison including both spin signs.

| Preparation | Initial heavy weight | Final heavy weight | Change |
|---|---:|---:|---:|
| Tau, intact | 1 | 0.999999999999 | −1.25 × 10⁻¹² |
| Tau, immediate arrival | 0.48921146056 | 0.48921126690 | −1.94 × 10⁻⁷ |
| Tau, delayed arrival | 0.49759154813 | 0.49759174153 | +1.93 × 10⁻⁷ |
| Muon, intact | 1 | 1 to numerical precision | within 10⁻¹⁵ |
| Muon, immediate arrival | 0.49923099637 | 0.49923099305 | −3.32 × 10⁻⁹ |
| Muon, delayed arrival | 0.49980767953 | 0.49980768285 | +3.32 × 10⁻⁹ |

The sign changes between the two saved preparations. Their starting weights and field states also differ, so this does not isolate phase alone. In delayed tau, the field gives up about $1.94\times10^{-7}$ of signed charge. Most reaches the heavy sector and about $5.55\times10^{-10}$ goes to lighter channels. A separate exchange estimate using the largest **sampled** rates allows a final heavy weight at most 0.497598 under that rate assumption. It is a check on the scale of the transfer, without a continuous enclosure between samples.

The combined matter, scalar and field generator increases from 6.36795 to 6.84108 in coordinate time units. Integrated work of the shape, lapse and shift contributes −0.02261, +0.53265 and −0.03692 respectively. Dividing the generator by the changing boundary lapse gives 5.64649 to 5.60564. The increase in the coordinate value cannot be counted as energy restored to the particle. Across the six main runs the sampled charge errors stay below $3.3\times10^{-14}$ and the work discrepancy below $2.1\times10^{-9}$.

## Why the forward calculation stops

The equations for accelerations and changing lapse and shift become nearly singular. Following a velocity through that region shows a maximum of both coordinate and boundary proper time. Beyond it, that mathematical branch goes backward in time. The radius is still growing at the maximum and the lapse stays positive. The near-null direction has a nonzero force along it. See the [compatibility calculation](nonround_dynamics.md#launch-feedback-and-maximum-of-time). The calculation stops there without counting a backward segment, a hold or an unexplained jump as recovery. The maximum also appears with the added field force on gravity switched off.

Changing the numerical parameter and reducing the time steps changes the delayed tau proper duration by $1.44\times10^{-9}$. Raising the number of field modes from 24 to 32 and quadrature points from 96 to 128 changes it by $5.28\times10^{-7}$. Both checks retain the small return. **Increasing the shape resolution changes the duration much more.** Each larger experiment keeps the original spatial profile at launch and solves the enlarged constraints for its own velocities and multipliers.

| Shape order | Forward proper duration | Tau weight gained | Next lapse residual | Next shift residual |
|---|---:|---:|---:|---:|
| 12 | 0.00078391 | 1.93 × 10⁻⁷ | +0.772 | +0.783 |
| 13 | 0.00003279 | 8.09 × 10⁻⁹ | −0.033 | +0.661 |
| 14 | 0.00025693 | 6.34 × 10⁻⁸ | +0.949 | +0.457 |

The last columns evaluate the first omitted equations at the end of each run, with higher coefficients set to zero. These are raw projections. Their size and the factor of about 24 between the longest and shortest histories preclude a converged duration claim. The higher-order runs probe sensitivity to the initial projection as well as to the evolution. There is no established physical stopping time.

## What comes next

First [identify the paths around and through the energy geometry](BHSM_LOCAL_GEOMETRY.md#where-to-continue). Then construct the same charged formation event with those paths and the local differential resolved. Match both sides of the contact with the incoming charged data. Check the omitted local equations and compare the trajectories over a common forward interval before comparing end times. Track the nearly singular direction and its force as spatial resolution improves. If it survives, derive a compatible continuation or a physical junction with explicit energy, charge and phase transfer. A full recovery test also needs the missing spin and transverse channels.

The [driver](../scripts/bhsm_nonround.py) pins six earlier inputs and saves the corrected states, terminal vectors, clock traces, shell loads, controls and comparisons. The [integration tests](../tests/test_systems_nonround.py) read those records directly. No earlier trajectory needs to be regenerated. The 18 formal requirements and frozen predictions retain their previous status.
