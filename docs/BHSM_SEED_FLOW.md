# How seed contact can redirect the flow through both angles

[Whole system](BHSM_SYSTEM.md) · [Starting point](BHSM_FORMATION_FLOW.md) · [Results](../artifacts/systems/seed_flow.json) · [Continue](BHSM_CONTINUE.md#continue-with-seed-contact)

**The incoming flow has to be organized while the excitation forms.** In the reflecting-loop model a localized deformation sends disturbances around both angular directions. The returning paths reduce some ripples and slow the longest distortion. If the surrounding flow begins uniform and the surface starts at rest, even all its subsequent returns together cannot shrink that longest distortion below its initial size.

There is a precise alternative within the same equations. Some paths can already be on their way back when the shape reaches rest. We calculated their minimum required pattern, including where each ray is along its path. With that preparation the longest distortion remains bounded. A continuing pressure from the parent can also supply the required correction if its timing and strength satisfy a new condition.

![Three pressure comparisons. The middle setting gives growth from 1 to 2.36 for an unprepared first distortion and a decrease to 0.54 for the minimum prepared case. Shorter ripples shrink. The flow generated from uniform conditions reaches 22.2 percent of the required overlap at time four in the middle comparison.](../artifacts/systems/seed_flow.png)

## Work backward from a persistent particle

Norman P. Carberry's proposal combines the seed, the local spacetime differential and the continuously moving parent surface. We tested the timing implied by that proposal. Consider a small bulge on a loop. At the instant the bulge stops moving, it matters which paths are already returning toward it and which are still going away. A measurement of total pressure loses this information.

We used the [previous growth rates](forward_tube.md#an-immense-uniform-pressure-can-slow-growth) to work backward. Reversing the growth gives a decaying solution. Comparing the actual flow with the rays in that solution measures exactly how much of the growing disturbance remains. The [energy calculation](seed_balance.md#the-exact-condition-for-bounded-motion) proves a condition for bounded motion in the linear model. It applies separately around each of the two circles and to each possible orientation of the bulge.

At the middle of the three previously tested pressure settings, after four optical time units, the unprepared bulge has grown to **2.36 times** its initial size. With the least costly initial pattern that cancels growth, it is at **0.54 times** its initial size. The unprepared motion has generated **22.2% of the required overlap** at this time. That percentage compares the directions and arrival times with the instantaneous requirement. It says nothing about the fraction of a physical electron's energy.

This cancellation is sensitive to the initial data. Even a small mismatch eventually grows in the linear problem. A physical mechanism for reliable recovery would have to correct such errors or change the dynamics that amplify them.

## Follow the geometry forward

1. **A single spiral leaves a constraint.** In a [contact with finite slopes](seed_redirect.md), each deflected ray gives the surface the opposite angular impulses and work. One helical pattern can exchange both angular momenta while keeping one combination locked. A second independent ripple can release that constraint. A changing shape can supply energy with zero net torque by transferring opposite momenta in different places.
2. **Curvature selects the first motion.** We compared localized displacements with no imposed velocity. Shorter ripples accelerate more strongly. The [initial pulse](seed_launch.md#a-sign-criterion-for-the-initial-pulse) from a sufficiently narrow deformation gives a restoring pressure contribution in both angular directions in the separate cubic gravity calculation. The reflection produces momentum flow together with the third directional moment. Keeping only the latter would change the result.
3. **The timing changes with each encounter.** We followed each angular mode using the moving surface, its pressure and all returning paths. The [finite contact test](seed_launch.md#what-changes-during-a-finite-contact) shows that an initially favorable response can reverse. A single freely traveling cubic produces no new circulation preference. The [phase and angular momentum calculation](seed_phase.md) shows where momentum exchanged with the rays goes and why two free frequencies cannot maintain a permanent positive margin.
4. **The charged geometry offers a candidate source.** A single tilted occupied level has no threefold density variation. Interference between two levels can supply it. For two transitions adjoining the saved degree-five state, the [spatial calculation](seed_orientation.md) puts 8/9 and 56/81 of their respective squared overlap into degree three. A range of relative orientations would give both first pressure contributions the right sign if that spatial pattern were transferred to the directional release. The static field does not select that orientation, and the free beat frequencies differ from the free gravitational frequencies. The [threefold symmetry](formation_magnetic.md#three-spatial-patterns-at-equal-normalization) also rules out a direct push on the first distortions from this pattern alone.

**Follow-up on spacetime grounding.** The [magnetic connection test](field_reconnection.md) finds a changing field-line pattern at trip 1431. Whether that change supplies the required force and returns excess energy to the parent remains open.

## What still has to come from BHSM

The candidate surface here is a thin reflecting tube in the reference optical geometry. The localized deformation is a test of how an irregular seed could move its surroundings. No physical material wall, opening size or electron radius was inferred. The charge calculation, the gravity calculation and the full returning pressure test describe separate parts of the proposed interaction. They have yet to be solved as one system.

The next test is to calculate the incoming pattern and additional force **while the charged excitation and parent are forming together**. The [weighted force requirement](seed_balance.md#minimum-incoming-preparation-and-an-alternative-force-test) specifies how to evaluate a proposed source without fitting the resulting motion. The relevant force is a pressure difference on the moving layer. The smooth bulk stress in the saved charged state does not by itself give that difference. Test charge localization, energy and angular recoil, the size mode and sensitivity to small errors on the same solution.

This result is conditional. It supplies a test for formation and a bounded example within the linear comparison. It leaves the self-restoring electron, its physical scales and a common origin of current, magnetism and gravity open.

## Reproduce or extend

The [driver](../scripts/bhsm_seed_flow.py) checks the hashes of the electron, pressure and formation records at `284e993d`. The [plot](../scripts/plot_bhsm_seed_flow.py) reads the resulting numerical record. No stored electron trip was advanced or repeated. The [new instructions](BHSM_CONTINUE.md#continue-with-seed-contact) list the checks and the remaining work.
