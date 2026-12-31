# How circulation responds to directional pressure and angular motion

[Whole system](BHSM_SYSTEM.md) · [Starting checkpoint](BHSM_RADIAL_INDUCTION.md) · [Equations](directional_flow_equations.md) · [What leaves and returns](directional_flow_return.md) · [Reproduce](BHSM_CONTINUE.md#continue-with-directional-flow)

**A prepared circulation stays together after a small disturbance as the parent responds. The same dynamics leave a newly separating pair far from that circulation.** Differential rotation supplies the largest measured gain. Directional pressure excites changes of shape. Disturbances travel both ways through the region around the knot.

This is a finite calculation in the BHSM optical model. In Norman P. Carberry's picture the pure-energy geometry supplies the obstacle and its intrinsic electric twist. The surrounding spacetime supplies the direction of flow and angular momentum. Here we follow the response of that surrounding pattern through the existing model of a charged wave, its compensation, the electromagnetic field and passing neutral rays. The optical coordinates describe the differential. This calculation assumes the charged sector and its angular labels. It does not derive a microscopic shape for the seed or identify the rays experimentally as spacetime.

**Follow-up.** The [capture study](BHSM_CAPTURE.md) separates formation from retention and tests how a collision can open a later route out of the envelope. The charged columns in the present calculation were already supplied.

## Foresight from the circulation we want to keep

Start with the [saved stationary motion](circulation_moving.md). A specific angular momentum distribution, pressure in different directions and shear go with its current. Rigid rotation of the whole pattern only changes a common phase in these angular sectors. Motion at **different rates across the paths** can change the wave itself. Unequal pressures can change the shape of the surrounding differential, and the passing flow can carry that change elsewhere.

We used two initial conditions to distinguish the tasks.

* **Formation.** Release the same locally balanced pair used at `45c733c9`. The charge contributions initially coincide. No incoming disturbance is supplied. Follow how much of the wave enters the known circulation as the contributions separate.
* **Persistence.** Start in the known circulation and mix in the [previous radial disturbance](selection_radial.md) with amplitude 1/32. Leave the initial transverse field at its stationary value. Let the same parent respond with no prescribed pulse or damping.

The observable is the squared overlap of the normalized wave with the stationary circulating wave in the same gauge. A separate measurement counts the added charge minus its compensation in the child half of the parent. Exchanging the charge roles and conjugating as in the [orientation calculation](loop_charge_orientation.md) reverses the electric source while preserving the stresses, energies and squared overlaps. A temporary change of the charge inside the half can be caused by transport across its edge.

![The newly separating wave gains a small circulating share. The disturbed circulating wave stays close to its starting state.](../artifacts/systems/directional_flow.png)

## Hindsight from eight optical cycles

| Initial condition and response | Largest sampled circulating share | Share at cycle eight |
|---|---:|---:|
| Original release, saved radial response | 8.286% | 6.683% |
| Same release, rotation and directional pressure included | 9.411% | 8.121% |
| Adjusted phase to match total energy | 9.409% | 8.118% |
| Other phase at that energy | 9.405% | 8.121% |
| Original release, more rotation and pressure profiles | 9.983% | 9.893% |
| Prepared circulation after the disturbance | 99.9215% | 99.9120% |

The original release started at 6.552%. Of the net 1.568 percentage point gain with directional feedback, **1.339 points** came directly from differential rotation, 0.190 from the local clock and scale, 0.041 from changes of shape and −0.0025 from the remaining charged evolution. These are contributions to the rate along a single history. Each also affects the others. The half-volume charge reached 0.990 of one added unit and later took both signs. A strong instantaneous separation can coexist with very little persistent circulation.

The prepared wave started at 99.9023% after the push. Its share stayed between 99.9023% and 99.9215% at the reporting times. The net charge in the child half stayed between 0.9621 and 0.9747 units. Rotation contributed about two thirds of the small net gain. The wave repeatedly approached and moved away from the stationary pattern. It retained most of what was prepared. There is no evidence here of complete recovery or attraction from an arbitrary starting state.

The [earlier fixed-geometry check](selection_radial.md) already kept the same small push localized for one cycle. Its recorded phase-adjusted distance $D_c$ implies $W=(1-D_c^2/2)^2$, between 99.90234% and 99.90236% over that cycle. With directional feedback the first cycle ends at 99.90714%. The new effect is a greater movement toward the target, followed by partial reversal. We cannot attribute all the persistence to parent feedback. The old check used the original stationary scale and covered only the first cycle.

## What changed in the energy argument

The [radial energy result](radial_induction_energy.md) survives as a restricted calculation. At equal initial matter and field energy, the constraint on radial scale contributes **−0.01405** optical energy units. The new constraint on local angular momentum contributes **+0.03566** on that same release. Together they put it **0.02161 above** the stationary energy. The earlier shortage cannot be applied to this larger model. Adding more angular profiles gives a surplus of 0.02425 in the wider trial.

We then changed only the initial relative phase to match the total energy in the larger model. Both choices still produced small circulating shares. The [return calculation](directional_flow_return.md) explains why reaching the correct energy is insufficient. In this closed comparison the disturbances keep coupling back to the child. Outward passage across an inner boundary can happen many times.

## What remains open

The [record](../artifacts/systems/directional_flow.json) contains the new runs and resolution checks. Refining the charged wave calculation barely changed either trial. Adding more shapes and rotation profiles changed the formation result appreciably. The calculation has a fixed mean size and preserves the two angle symmetries. The earlier [growing fourfold disturbance](selection_joint.md) breaks that symmetry and remains unresolved.

The next question is whether the self-consistent angular dynamics can transfer the unwanted components to the wider parent without a coherent return. A negative response to one prescribed combination of finer profiles makes the direction of that transfer an open question. Solve for the permitted combinations before assigning them any energy or damping. No physical electron lifetime, charge quantum, spin or general stability result follows from these comparisons.
