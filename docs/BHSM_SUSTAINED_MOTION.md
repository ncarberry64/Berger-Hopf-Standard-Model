# Does the parent sustain recovery during encapsulation?

[System](BHSM_SYSTEM.md) · [Earlier 16 trips](BHSM_PARENT_PATTERNS.md) · [Measurements](../artifacts/systems/sustained_motion.json) · [Restart at 1430](BHSM_CONTINUE.md#continue-with-sustained-motion)

**The parent continues to correct parts of the disturbance on its own. It does not consistently restore all parts together in these trials.** The excitation, magnetic field and pressure end closer to their reference motion in all four cases. At the same time, some of the energy associated with the disturbance can move into the surrounding flow and return later.

Think of a changing surface that looks steady from a distance. The question for BHSM is whether its motion keeps rebuilding the same organization around the seed. We compared the disturbed patterns with the original pattern **as it kept moving**. We tested how much of a difference is a change of timing, which parts of the surrounding motion lose energy, and which can carry a difference through many returns.

## What the longer test changed

At checkpoint **2f28603e** a turn along the parent's full acceleration looked particularly favorable. All eight readings had improved together. A turn along the force of the returning flow showed a pressure rebound. These names describe the directions of the initial disturbances at trip 1158. Every subsequent solution includes the full set of forces.

We resumed the original electron formation trial and the four comparisons at [1174](../artifacts/systems/parent_patterns_history.json). Each kept its own outgoing history. We added no new turn, reset or corrective signal. After 128 further trips we saw growing diagonal motion despite decreasing pressure differences. We followed a second 128 trips because the slowest of the four diagonal oscillations to slip one cycle against the trip clock takes about 190 trips. The interval now includes more than one such slip. This is a finite test of the previous interpretation.

![Four-trip differences and energy in the surface disturbance for two directions of the initial turn](../artifacts/systems/sustained_motion.png)

The first table compares root mean square differences in trips **1427–1430** with the original **1159–1162**. Negative means closer to the reference. Plus and minus are opposite turns of the same size and initial energy. The eight simultaneous readings include the four shown, the circulating current, field momentum, deformation and charge distribution.

| Initial turn | Excitation | Magnetic field | Pressure | Internal exchange | Four-trip windows with all eight smaller |
|---|---:|---:|---:|---:|---:|
| Full acceleration + | −7.27% | −6.20% | −10.44% | +7.08% | 41 of 64 |
| Full acceleration − | −7.57% | −6.37% | −10.65% | +6.73% | 41 of 64 |
| Returning force + | −13.60% | −10.75% | −34.29% | −22.39% | 42 of 64 |
| Returning force − | −13.50% | −10.58% | −34.50% | −22.64% | 42 of 64 |

In the first half the full acceleration trials improved all eight readings in 29 of 32 windows. In the second half that fell to 12 of 32. The returning force trials went from 20 to 22 of 32. A late snapshot would also miss the intervals when their magnetic difference exceeded the original level.

## Where the disturbance went

The second table compares **1174 with 1430**. These are changes in quadratic measures of the difference between motions. The energy of the parent itself is accounted for separately. Shear measures sliding deformation. The diagonal terms measure stretching and compression in different directions. Both include the corresponding moving surface and surrounding rays.

| Initial turn | Diagonal energy | Shear energy | Combined deformation energy | Transmitted angular amplitude |
|---|---:|---:|---:|---:|
| Full acceleration + | +53.42% | −9.00% | −1.35% | ×2.079 |
| Full acceleration − | +50.40% | −8.84% | −1.29% | ×2.073 |
| Returning force + | −35.52% | −46.46% | −41.15% | ×2.350 |
| Returning force − | −36.37% | −46.48% | −41.63% | ×2.360 |

**Timing controls whether pressure adds to a disturbance or removes it.** In the retained equations the diagonal motion has no direct mixing loss. Its change in energy equals pressure work on the difference in motion. Shear also loses energy when flow mixes at the surface. The [work calculation](sustain_balance.md) includes the rays returning from before 1174.

* For the full acceleration turns the diagonal difference energy increased in **every one of the sixteen blocks**. Shear initially fell faster. The combined difference reached its lowest sampled block endpoint at 1270 and subsequently rose overall. The pressure difference itself remained below its original four-trip level in every window.
* For the returning force turns the diagonal difference energy decreased in **every block**. Pressure added to the shear difference, but mixing removed more. The combined difference fell throughout the sampled block endpoints.
* A much smaller angular difference more than doubled in amplitude in all four trials. This measures the stored second angular flow in its own energy metric. The total angular inventories of each trajectory remained conserved to numerical accuracy.

The [motion and timing analysis](sustain_motion.md) locates most of the directional split in two oscillations, near 2.96648 and 6.99475 cycles per trip. The observed differences also survive a test allowing much more freedom in timing than a common shift of the clock.

## What would establish recovery?

The [transmission calculation](sustain_limit.md) gives an exact cancellation condition on four diagonal and 28 angular oscillations, conditional on convergence of the charged and Maxwell states and the existing assumptions about bounded limiting motions. The appropriate components of pressure and angular current must arrive at the right phases to cancel what the surrounding flow is carrying.

The [reverse calculation](sustain_feedback.md) explains why these differences matter for the excitation. If the electromagnetic coupling retains sufficient rank on the limiting motions, persistent differences cannot remain hidden from the field. The rank tests passed at all 98,305 reference samples. Whether they persist indefinitely and whether the excitation and field actually converge remain open.

The original electron trial retained a sampled torus charge contrast above 0.6894 while losing another 0.12903 optical energy units to mixing. The four disturbed trials also retained the contrast. The ongoing motion has yet to reach the exact [zero-loss condition](equilibrium_limit.md). Retaining charge contrast, returning to the same trajectory and remaining a stable particle are distinct questions. No physical mass, magnetic anomaly or proof of stable encapsulation follows from these finite observations.

The [next step](BHSM_CONTINUE.md#continue-with-sustained-motion) starts from the five states already in motion. It asks how the charged excitation sets the phase of the pressure work and whether the surrounding flow can keep the pattern stable even when its timing changes.
