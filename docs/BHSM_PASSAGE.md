# What the charged field takes, keeps and gives back

[Whole system](BHSM_SYSTEM.md) · [Previous result](BHSM_TRANSITIONS.md) · [Run or extend the study](BHSM_CONTINUE.md#continue-with-the-moving-charged-field) · [Calculation](../scripts/bhsm_passage.py) · [Saved states and work](../artifacts/systems/passage.json)

**The field can carry energy past the second resonance and give it back during contraction. It can also take more energy on the way back.** What happens depends on how long the parent spends near each match and on the phase that the field carries into the return.

Checkpoint `8df011bc` identified two opportunities for exchange. First the heavy particle matches a charged field excitation plus a neutral spectator. Later its energy matches a lighter charged particle and two neutral particles. For the tau there are two nearby versions of the later match. The calculation keeps both in the same state, with the same field throughout.

**The saved short motion reaches neither match.** We therefore prescribe a longer expansion and contraction to test what can happen. The parent supplies or absorbs exactly the work required by that motion in the energy accounting. Its own equation of motion has yet to be solved. These are conditional calculations for one spin channel.

## Follow one tau through the cycle

Use a launch energy of 100 and the initial radius control $R_i/\ell_\kappa=1$. The field starts empty. Let the parent linger at the first field match and at the two later free equalities.

| Stage | Energy in the charged field alone | What changed |
|---|---:|---|
| Just before the first hold | 0.001 | Little energy entered during the initial sweep. |
| Just after the first hold | 22.315 | Matter supplied 22.314 at fixed radius. The associated neutral spectator has a separate 17.231. |
| Arrival at the electron equality | 15.204 | The field did 7.262 of expansion work and gained 0.151 from internal exchange. |
| Just after the electron hold | 15.207 | Very little entered the electron products at this scale. |
| Just after the muon hold | 15.094 | The same field passed both later equalities. |
| Maximum radius before any extra wait | 15.003 | The full system has delivered 35.489 to the expansion. |

The field retained about **68.1% of its energy** between the first hold and the next equality. Its occupation rose slightly from 50.34% to 50.70%. Expansion reduced the energy carried per quantum. This resolves why a loss of field energy need not appear as outgoing particles.

Could the field have emptied and refilled between measurements? A [bound throughout the trip](passage_cycle.md#can-the-field-secretly-empty-and-refill) rules this out in this model. Starting with at least 49% occupation after the first hold, the field keeps more than **12 of the original 100 energy units** until it reaches the inward field match. This holds for any duration at the two later stops and the turn, with the same travel speeds.

Now change only the pause at maximum radius. An extra half cycle refers to the free relative phase between the heavy state and the first field channel at that radius.

| Return measurement | Immediate contraction | Extra half cycle |
|---|---:|---:|
| Field energy at the inward encounter | 22.643 | 22.271 |
| Field energy after that hold | 41.630 | 2.696 |
| Energy given up by the field during that hold | −18.988 | +19.574 |
| Energy gained by the heavy state during that hold | −33.649 | +34.690 |
| Field energy back at the starting radius | 121.121 | 7.610 |
| Work supplied by contraction to all sectors | 129.051 | 41.385 |
| Net work supplied by the full motion | 93.562 | 5.896 |
| Final probability of the original heavy state | 5.93% | 94.09% |

During each hold the geometry does no work. The neutral spectator, other products and interaction account for the difference between the field and heavy-state changes. Over the full first column, the final 121.121 in the field comes from 41.708 of net internal exchange and 79.413 of work on that field. Returning to the starting radius does not require the parent to recover its starting energy.

## Where the later products get their energy

With initial radius control 0.1, the tau gives a different outcome. During the two later holds the product channels gain 18.365 and 9.370 units. The heavy state loses 18.368 and 9.364. The field changes by only +0.0023 and −0.0037. Its earlier excitation largely survives while the remaining heavy component supplies the products. At the turn the populations are about 13.0% tau, 24.5% electron products, 12.5% muon products and 50.0% field with spectator.

The [corrected matching calculation](passage_cycle.md#which-resonance-was-crossed) explains the difference. Small frequency shifts can exceed the width of efficient exchange. The motion crosses the shifted centers, but a pause at an old equality can miss the effective center by many coupling widths. The two controls use the same coefficient law at every radius.

## Check the timing against continuous motion

All entries below are percentages for finding the starting particle at the end. The first column after the scale removes every hold. The last column averages over an increasingly long uniform turn wait with the other holds kept.

| Launch | Initial scale | No holds anywhere | Holds, immediate turn | Holds, extra half cycle | Long wait average |
|---|---:|---:|---:|---:|---:|
| Tau | 1 | 99.985 | 5.93 | 94.09 | 50.01 |
| Tau | 0.1 | >99.999 | 36.04 | 26.98 | 31.51 |
| Muon | 1 | >99.999 | 1.64 | 98.36 | 50.00 |
| Muon | 0.1 | >99.999 | 44.04 | 55.91 | 49.97 |

At the chosen speed, passage alone transfers very little. The deliberate long holds expose the possibility of larger transfer. The parent must supply a reason for any such residence time before the numbers could describe a physical particle. There is no irreversible loss law in this finite coherent calculation.

## Evidence and limits

- [Geometry and reach](passage_geometry.md) bounds the work and expansion needed. A single isolated quantum carried adiabatically retains between 66.8% and 99.2% of its proper energy between matches across the allowed first-mode range.
- [Energy identity](passage_energy.md) derives the bulk, boundary and current work for a moving round parent. A rational time-step check verifies the accounting independently.
- [Modes and current](passage_modes.md) derives the couplings and transport from the charged response. The explicitly propagated poles are removed from the remaining interaction.
- [Cycle and timing](passage_cycle.md) describes the preparation, controls, conservation tests, phase law and numerical resolution.
- [Classical wave check](passage_wave.md) carries an already excited field out and back without matter current, retaining both frequency signs. Its independent work balance tests the moving geometry. Its energy is never added to the coupled cycle.

The [parent motion study](BHSM_MOTION.md) now tests the timing against the parent energy constraint, carries these incoming states into free contraction and checks the local force balance. It finds a spatial obstruction to keeping the geometry round.

The next physical test is to determine whether a parent and its contents can actually follow a history that reaches the first match, pays the work and spends enough time there to load the field. Use the same scalar, stress, junction and incoming state throughout. Carry both frequency signs with a continuing current and check the other spin channel before inferring a physical survival or decay rate. The 18 release requirements and frozen predictions remain unchanged.
