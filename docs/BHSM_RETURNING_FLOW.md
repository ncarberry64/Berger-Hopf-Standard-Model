# What the returning flow can sustain

[System](BHSM_SYSTEM.md) · [Previous moving boundary](BHSM_MOVING_BOUNDARY.md) · [Resume](BHSM_CONTINUE.md#continue-with-the-returning-flow) · [Calculation record](../artifacts/systems/returning_flow.json)

**A circulating disturbance can help repair a difference in the surrounding current. What fixes that difference is the spatial pattern that the other sources keep in place.** If that pattern is removed in the closed angular model, the motion survives as shared rotation and the local difference tends to zero.

This addresses Norman P. Carberry’s proposal that angular momentum belongs to the spacetime differential surrounding the seed. A disturbed part of the flow can leave the local region, carry angular momentum across the parent and meet the source again. At the next meeting it can push in the opposite direction. The whole parent need never discard that momentum. The calculation tests this mechanism on a finite optical geometry. It does not identify the optical population with physical spacetime or the measured difference with electron charge or spin.

![Current difference grows from zero and recovers after reversal. Work on the support changes sign while the disturbance cost falls below the threshold for a new reversal.](../artifacts/systems/returning_flow.png)

**Follow-up.** The [opposing current study](BHSM_OPPOSING_CURRENT.md) identifies the earlier spatial source and lets the charged pair, electromagnetic field and both angular directions evolve together.

## Start with what must survive

At `313a4c25` an open comparison used fresh incident paths. A separate perfectly reflecting control could return all the work of a pulse. To close the path through the parent we need three things.

1. Account for every path at return, including the transmitted part.
2. Allow the support to give momentum and energy back. Test the current after the same disturbance has come around many times.
3. Distinguish a repaired local pattern from a uniform rotation of everything together. Remove the spatial source as a control.

The [saved sky, drag root and pressure input](../artifacts/systems/moving_boundary.json) are reused. No new particle fit, replacement time or scheduled restoring pulse enters the computation. The old signed reading $D$ measures how two reference states sample the angular current. Each full return to the stationary meridian takes $2\pi$ in optical time, twice the radial period.

## Where the outgoing disturbance goes

**First trip at the saved speed.** The [moving intersection calculation](recirc_flight.md) follows the deflected paths and the paths that continued through the same location. The reflected energy returns after an average of 6.28354 optical units. Its root mean square change in latitude coordinate is 0.0295. The spatial moment of the torque at the next encounter is about $+0.55724$ for the reflected population and $-0.55724$ for transmission. The total reflected return torque is only about $+4.8\times10^{-7}$. These are branch totals per unit launch time assuming reflection on arrival. Actual contributions carry the corresponding branch fractions. A near cancellation in the total can hide a large reversal of load along the face.

**Repeated encounters at prescribed rotation.** The [closed time average](recirc_mean.md) keeps the conserved rotating energy $K=E-\Omega p_\phi$ and $p_\psi$ of every ray. For regular flight, partial splitting and constant irrational rotation, the average redistributes the population within those conserved labels. At the old rate for zero fresh torque, the rays gain a mean $0.000143590$ of energy and change their angular momentum by $-0.0268644$ relative to launch. The support or its driver receives the opposite amounts. These are mean accumulated changes, with no continuing source of power. The zero of mean accumulated impulse occurs at $-0.00531642$, slightly different from the old $-0.00534499$. The formulas are extended continuously in speed to evaluate the numbers. Neither rate selects the motion of a free support.

**How much work can come back?** In the [small pulse test](recirc_static.md), the first-order return about a stationary face remembers the previous angular imbalance with multiplier $1-2\epsilon$. At a quarter reflected on each encounter, an optimally chosen second pulse can recover up to 6.25% of the initial pulse work. As the number of later pulses grows the upper limit reaches 25%. The remaining energy stays in the optical population. Perfect reflection allows complete recovery in the old two-pulse control. This tests the work accessible to the same face under a specified drive.

## Let the support move freely

The [closed feedback calculation and convergence proof](recirc_loop.md) let the same flow change the angular field and the support speed. Both act on the returning paths. To isolate that feedback, scale the saved departure from an isotropic sky by a small parameter and retain the linear angular sector. The finite-speed comparison above keeps the original sky on a prescribed geometry. The two limits answer different questions.

For the illustration choose equal angular inertias of the support and rays, with one quarter of each incident intensity turned on every encounter. The initial angular coefficient $-5$ is ultimately shared equally. At the selected common speed coefficient $-0.00263857$ the support has received a net work coefficient $0.00329822$ from launch. After a reversal about the settled state, it gives work back and receives work again. The net work of that recovery tends to zero. The mixing of incoming intensities reduces the cost of the disturbance even as the optical system retains the energy exchanged at impacts.

| Test in the closed angular model | What survives |
|---|---|
| Start at rest with the saved opposing current | $D$ builds from zero to 99.81% of its steady value in eight full return periods. |
| Reverse $D$ at fixed total angular momentum | The cost falls below the threshold for another sign change by one full period in this numerical trial. After eight periods $D/D_*=1.000715$. |
| Retain a fraction $\xi$ of the original opposing nonrigid current | $D_*=-0.0004981465\,\xi$ per unit initial asymmetry. The common angular speed is independent of $\xi$. |
| Remove that opposing current | Both the rays and the support keep rotating. The final $D$ vanishes. |
| Remove splitting by transmitting or reflecting everything | The strict reduction of the disturbance cost disappears. |

The convergence proof applies to the linear return equations with finitely many angular harmonics and continuous flight age. The recovery times are numerical. Each calculation uses the initial angular mixture of the saved preparation. The speed and signal are first-order coefficients, work and pressure second-order coefficients. The old open result was normalized per reflected fraction. The closed coefficient includes all later visits and has a different normalization.

## Implication for BHSM

The calculation separates **the return of momentum** from **the persistence of a shape in the current**. The first follows from the closed transport and recoil. The second requires a continuing spatial distinction. In this calculation the other sources keep their original opposing profile. That assumption explains why the returning population approaches a specific differential. Setting that profile to zero is a direct check on the explanation.

The [balance for a source that can move](recirc_loop.md#if-the-opposing-current-is-allowed-to-move) shows that unrestricted relaxation to a common zero minimum erases the difference. A repeating pattern that still loses contrast on each trip must receive a matching contribution over the cycle.

The next step is to evolve that opposing source with the charged state and supporting material. Its response to a change in the surrounding flow must leave a nonzero angular projection and supply its own stress and energy balance. The saved pressure lower bound applies to one contribution only. The material law for partial reflection, inertia and deformation, the local electric contact and the physical identity of an electron remain open. No frozen prediction or completion status changes.
