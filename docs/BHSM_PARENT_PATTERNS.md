# How the moving parent generates a joint response

[System](BHSM_SYSTEM.md) · [Earlier magnetic test](BHSM_MOVING_RESPONSE.md) · [Results](../artifacts/systems/parent_patterns.json) · [Restart at 1174](BHSM_CONTINUE.md#continue-with-the-parent-patterns) · [Longer recovery test](BHSM_SUSTAINED_MOTION.md)

**The same surface motion changes the excitation, the magnetic field and the pressure. Whether all three move closer to the undisturbed pattern depends on how the surface was disturbed.** In the electron formation trial we found a direction of motion, calculated from the forces on the parent, along which eight different measures of disturbance shrank over sixteen trips. A second direction initially looked better and then gave back its pressure improvement.

We started at **b73031a4**, using the [six histories at 1158](../artifacts/systems/moving_response_history.json). The prior magnetic pulses supplied observations about what a late correction missed. We carried forward the independent unforced histories. Only the electron trial continues the original release. The muon and tau are comparison preparations, each with its own matched empty parent.

## What generates the patterns

In the BHSM picture the seed, the spacetime organized around it and the moving hypersphere surface together make the particle. The calculation tests how that interaction could restore an evolving pattern during the approach to encapsulation.

1. **Pressure turns the surface.** The charged distribution and its fields exert four directional loads. The surface accelerates under those loads, its elastic response and the disturbances arriving from previous trips. Its shape changes continuously.
2. **The changed shape acts back.** Each pressure term in the energy also generates a change in the charged wave and the transverse field. At the saved state **every nonzero change of the four surface rates affects all three patterns** at second order in elapsed time. The initial pressure response turns across directions. Its sign alone cannot tell us whether the disturbance will shrink. See the [acceleration calculation](pattern_closure.md).
3. **The field spreads the response.** A varying field along the circulating paths generates a perpendicular component through the spatial Maxwell operator. That component acts back on the first one. At degree two it supplies about 80% of the net momentum rate along the paths at the electron cut, after large opposing contributions cancel. See the [two field components](pattern_action.md).
4. **Earlier motion returns.** The passing flow records shear at every phase. Each new contribution combines with half the previous difference. The [return condition](pattern_memory.md) explains why one late pulse could restore a few readings while leaving the surrounding pattern disturbed.

## Foresight and hindsight

We first asked what would have to recover together. Matching the charge, current, pressure and internal exchange at one instant leaves 19 independent local variations of the charged wave unresolved in the retained calculation. Current rates can distinguish them. We therefore compared complete trajectories against the moving unperturbed state, removing the arbitrary overall phase of the charged wave.

We then changed **only the direction of surface motion** by 0.01 radians, holding its initial speed and energy fixed. We used both signs for each of two directions. One follows the part of the returning flow's force that turns the velocity. The other follows the turn given by the **full acceleration**, including elasticity and the instantaneous pressure. Both evolve under the same equations with all forces present. Neither receives a subsequent correction.

![Relative RMS differences on sixteen trips for the two directions of the surface disturbance](../artifacts/systems/parent_patterns.png)

The table gives percentage changes in root mean square difference, comparing the last four trips with the first four. Negative means closer to the undisturbed motion. Each column compares its own disturbance against its own initial response. Plus and minus indicate opposite initial turns.

| Spatial reading | Returning flow + | Returning flow − | Full acceleration + | Full acceleration − |
|---|---:|---:|---:|---:|
| Excitation, ignoring overall phase | −1.92% | −1.91% | −4.37% | −4.52% |
| Thirteen internal exchange readings | −12.05% | −12.19% | −3.10% | −3.15% |
| Circulating current | −2.01% | −2.00% | −3.83% | −3.95% |
| Magnetic field | −6.82% | −6.68% | −3.49% | −3.58% |
| Transverse canonical momentum | −5.85% | −5.71% | −2.97% | −3.05% |
| Directional pressure | **+0.89%** | **+0.87%** | **−6.28%** | **−6.43%** |
| Surface deformation | −2.47% | −2.48% | −1.37% | −1.34% |
| Charge distribution | −3.52% | −3.55% | −3.95% | −4.04% |

After four trips the returning-flow direction improved every reading. Its pressure difference passed the first-trip level on trip 11. The two shear differences fell overall while both diagonal pressure differences grew. The full acceleration direction initially allowed the excitation difference to grow, then brought all four pressure differences down along with the other readings. The [directional analysis](pattern_motion.md) covers the whole three-dimensional space of infinitesimal turns at fixed speed.

The [rate and inverse calculations](pattern_inverse.md) check this from two sides. Forward, the deformation accounts for nearly all the net reduction in squared excitation difference for the full acceleration direction. The magnetic and pressure changes involve substantial cancellation. Backward, the transverse potential and its momentum reveal all four surface deformations. Including the returning flow recovers the original pressure to about two parts per million in relative root mean square. The smaller difference between two motions is harder to recover, particularly at high frequencies.

## What remains open

The result establishes **finite partial recovery in a conditional optical model**. The initial turns are tests. The parent supplies their directions through its actual forces. We have yet to show that the dynamics select and maintain a restoring direction through successive stages of formation. Some directions amplify individual disturbances. The returning shear still differs, and the original electron trial transfers another 0.0131734 optical energy units to mixing while retaining sampled torus charge contrast above 0.684. This is a moving, still changing state.

The thirteen exchange readings measure the charged wave's response to spatial vertices. Neither the intrinsic nor the auxiliary charged field has acquired an independently derived time-dependent amplitude here. A common mechanism that selects those amplitudes, stabilizes a particle and fixes its physical mass and magnetic moment remains open. No physical requirement changes status.

The [next test](BHSM_CONTINUE.md#continue-with-the-parent-patterns) starts with the four disturbances already in flight, alongside the six unforced histories. It can distinguish lasting relaxation from a temporary change of phase without disturbing the surface again.
