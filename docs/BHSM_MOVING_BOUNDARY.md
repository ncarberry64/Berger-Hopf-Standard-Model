# How a moving boundary redirects flow and restores a local difference

[Whole system](BHSM_SYSTEM.md) · [Previous transfer](BHSM_PATTERN_TRANSFER.md) · [Resume](BHSM_CONTINUE.md#continue-with-the-moving-boundary) · [Calculation record](../artifacts/systems/moving_boundary.json)

**The flow can rebuild the same pattern with different paths.** In this BHSM comparison the incoming flow is uneven. Where it meets a moving face, part of it turns and the rest passes through. One region pushes the face forward while another pushes it back. The face settles to a speed where those pushes balance overall. Locally they still differ. As disturbed paths leave, newly arriving paths encounter the same geometry and rebuild the difference. No one has to time a reinforcing push to each oscillation.

This is a conditional mechanism for the **surroundings** of a seed. Norman P. Carberry places the electron's handed charge relation and angular momentum in the spacetime differential around the same underlying geometry. Here the angular motion belongs to the passing population and the support that receives its reaction. The calculation tracks one signed measure of the surrounding current. It leaves the seed, its electric contact and the particle state fixed. A reversal of this measure has no established interpretation as a change of charge.

![The current difference rebuilds from zero and recovers after reversal. The lower panels show the opposite local torques and energy leaving the disturbance.](../artifacts/systems/moving_boundary.png)

**Follow-up.** The [returning flow study](BHSM_RETURNING_FLOW.md) follows the same paths through repeated visits and tests how much of the local difference requires a maintained source.

## Work backward from recovery

At `8ecbcaae` a [prepared change in direction](transfer_band.md) could survive after the last encounter. That leaves two questions. Can actual incidence on a moving boundary produce a sustained difference? Can the flow repair damage that would overwhelm the old preservation bound?

The earlier calculation selected paths by angular momentum and reversed both angular components while keeping energy fixed. A moving angular face changes one component and exchanges work with the path. Even [two fixed faces with the same opening](boundary_faces.md) admit many paths that turn only once. Their combined recoil cannot vanish for the saved illumination. We therefore keep the old observable and response equations, and calculate the new incident distribution of turns directly. There is no fitted acceptance interval or schedule.

## Follow the motion forward

1. **Select a speed.** In the [reaction calculation](boundary_drag.md) a face starting at rest feels a net torque. Moving with the flow reduces the push on one side and increases it on the other. For positive inertia the torque restores the speed after a disturbance. The selected angular rate is $-0.00534499$ in the reference optical units. The angular position remains free.
2. **Retain a difference.** At that rate the local torque changes sign near $y=0.71137$ along the face. The two regions must exchange angular momentum through the support. [Following both the turned and the unturned paths](boundary_stream.md) gives the current and stress left in the surrounding region. Total torque vanishes while the local difference survives. The pressure associated with its square has a positive lower bound in this projection.
3. **Replace the disturbed flow.** Assume the environment maintains the incident population and carries departures away. The [recovery calculation](boundary_recovery.md) gives a steady difference of the same sign for every independent finite, positive mean remaining lifetime tested by the bound. For a constant chance of departure per unit time, the coupled current and shape return to equilibrium for any positive replacement rate in the computed finite models.

The diagnostic $D$ is the difference in how two reference states sample the flow. Its sign depends on which angular plane is selected. All values below divide out the small fraction reflected **at each encounter**. The earlier transfer divided by the total fraction redirected during a finite preparation. The magnitudes have different normalizations.

| Test | Result | What it isolates |
|---|---|---|
| Hold the face still in the saved flow | $D_*=-0.000562753$ | An external torque is needed to keep it still. |
| Let the same face move freely | $D_*=-0.000571849$ | Motion raises the magnitude by 1.62% and cancels the net steady torque. |
| Illuminate a stationary face equally in all directions | Zero torque and zero source | The incoming asymmetry is essential in this example. |
| Clear the local response, then admit the same stream | 99.964% of the steady value after eight radial returns | The differential can build again. |
| Reverse the measured difference at fixed supply | Its original sign is protected by 0.703125 radial returns. It reaches 100.005% at eight. | Disturbance energy falls below the cost of reaching zero again. |
| Remove the loss term while keeping the same stiffness | Energy stays constant and the signal crosses zero again. | The motion alone leaves a reversible oscillation in this control. |

The first two rows compare degree three with mean remaining time $\pi$. The recovery rows use 105 coordinates through degree nine at the same mean. A radial return takes $\pi$ in these units. This example supplies no particle time scale. The sign protection time is a sufficient sampled bound for one specified reversal. It is neither the first crossing time nor a bound for every disturbance.

## What the parent still has to do

The [closed return comparison](boundary_echo.md) shows why a supply of fresh paths matters. At a perfectly reflecting stationary face, the same paths return after two radial periods. Successive angular impulses cancel in pairs. For the symmetric part of the flow, repeating a small speed pulse one return later can take back the work that appeared to have left. Reversing the second pulse can instead quadruple the single-pulse work. This calculation uses perfect reflection and keeps the path histories. It is distinct from the dashed oscillator comparison in the figure.

The [BHSM material surface](BHSM_AETHER_MATERIAL_SKIN_VARIATION_V15_15.md) is a moving level of the fields. The [interface balances](BHSM_AETHER_MOVING_INTERFACE_TRANSFER_V15_12.md) constrain the flux through it. They do not yet select the trial reflection, replacement or support laws. The reference optical geometry supplies propagation coordinates. It imposes no round shape on the pure-energy seed. Neither the actual seed profile nor the identification of this passing population with spacetime has been derived.

**The next test is to follow what leaves the local region through the rest of the parent.** Determine how much comes back in the same direction and phase, what carries the opposite angular momentum, and whether the pressure and work remain affordable when the moving surface and charged state respond. The calculation here resolves local recovery under renewal. Global balance, persistence of the electron itself, the origin of its charge and spin, and the family corrections remain open.

[Reproduction commands and continuation](BHSM_CONTINUE.md#continue-with-the-moving-boundary) · [Source data](../artifacts/systems/moving_boundary.json) · [Implementation](../scripts/bhsm_moving_boundary.py)
