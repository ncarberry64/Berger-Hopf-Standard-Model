# Can the parent keep a hidden circulation going?

[Whole system](BHSM_SYSTEM.md) · [Previous pressure test](BHSM_SEED_ROUTES.md) · [Dynamics](seed_renewal.md) · [Family and current tests](seed_beats.md) · [Numerical record](../artifacts/systems/seed_induction.json)

**Two waves can start a circulation that neither produces on its own.** The pressure survives averaging over the direction of the flow. In a second preparation the circulation stays steady as the fields rotate together. That state is sensitive to small disturbances. Neither preparation supplies the family corrections.

This continues `21ab912d`. The [saved opening](seed_pressure.md) fixes the split stiffness, the pressure demand and the meaning of hidden motion. The [family map](BHSM_SEED_PATTERNS.md) fixes the particle states. The [earlier field calculation](../artifacts/systems/mixed_flow.json) supplies a comparison energy. We reuse these results without refitting the opening, prescribing the old pulse or using measured masses or mixing angles.

![Circulation and pressure during the launch, with a comparison of supply and demand](../artifacts/systems/seed_induction.png)

**Follow-up.** The [pattern transfer study](BHSM_PATTERN_TRANSFER.md) allows a differential to persist between contacts and checks which conditions can be imposed over a whole cycle.

## Follow the pattern forward

In Norman P. Carberry's picture, the geometry belongs to the excitation and the angular momentum belongs to the spacetime organized around it. Here the geometry stays fixed. A round optical reference describes the surroundings. It implies no spherical shape for the seed.

Think of opposite changes in passage through the same opening. In one part of the cycle more passes through and less goes around. Elsewhere the diversion reverses. The particle states average over one angle, so those signed changes can cancel. Both directions store energy. Their square gives a pressure pattern that each family samples differently.

We tested one way to realize continuous induction using the [parent momentum equation](directional_flow_equations.md). Two field patterns rotate at different rates. Their relative phase creates a sideways momentum density, which changes the local motion of the parent. That motion acts back on both fields. The field supplies the work and can take it back. The initial patterns and their orientation are inputs. Only the transverse electromagnetic field and differential rotation respond here.

| Test at equal total energy | What happens | Mean split pressure at unit conversion |
|---|---|---:|
| Start with two aligned patterns and zero circulation | The main current reverses repeatedly. Other modes retain some energy after four nominal cycles. | Peak sampled $4.4453\times10^{-8}$ |
| Start on a jointly rotating solution | The hidden flow stays fixed. Perturbations grow in the enlarged calculation. | $6.5123\times10^{-9}$ |
| Give differential rotation the entire reference budget | An upper bound for any pattern under these assumptions | At most $0.001424$ |
| Demand the saved quark and lepton corrections together | A necessary lower bound at the round reference | More than $54.1010$ |

The gap exceeds a factor of 37,994 even at the generous ceiling. This compares dimensionless quantities using the old unit conversion. The actual coupling and the total energy the parent can supply are unknown. Increasing the conversion alone would still leave the wrong sign for the first lepton difference in both forward examples.

## Work backward from the particles

In a restricted wave calculation the first spatial degree that can meet the five aligned pressure tests is **seven**. Degree measures angular detail. It does not count seeds, colors or generations. Seven traveling components at that degree can give the desired pressure throughout a beat if we keep just their interference with the carrier. Their strengths come from solving for the desired answer. The total angular momentum cancels in all six rigid directions.

**The local current changes the conclusion.** Those components also carry momentum among themselves. The resulting shear affects the very particle motion that the hidden flow was supposed to leave unchanged. The [exact calculation](seed_beats.md) rules out simultaneous cancellation of the global rotation and the visible drift for all 5,040 choices in the distinct-order degree-seven class, including their subsets. Allowing the earlier paired response at any strength still leaves one imbalance between the neutral lepton states. The [extended check](seed_beats.md#can-the-earlier-paired-current-compensate-it) covers 322,560 signed choices for each target. Other current sources and more general spectra remain open.

Here the color comparison concerns the different requirements on the quark and lepton sectors. All three color copies see the same scalar response. Neither a color gauge field nor an origin of three families follows. Even a successful aligned pressure test would leave the moving exchange and leakage out of the family subspaces to check.

## What would resolve the next question?

Resolve the charged and passing components of the [parent source](directional_flow_equations.md) separately on the two angular planes. Compute their torque on the same angular modes from their evolution. Test whether they offset the specific [local drift](seed_beats.md#the-current-left-behind) without erasing the pressure, and account for the work at the boundary. The [unstable directions](seed_renewal.md#holding-the-circulation-steady) give a separate recovery test. The archived axisymmetric data alone preserve their symmetry. A physical source of the second angular pattern must also be identified.

## Reproduction

The [builder](../scripts/bhsm_seed_induction.py) verifies three input digests. The [tests](../tests/test_systems_seed_induction.py) check the energy gradient, orbital stability calculation, angular current and pressure moments independently.

```sh
python scripts/bhsm_seed_induction.py --check
python scripts/plot_bhsm_seed_induction.py --check
python -m pytest -q tests/test_systems_seed_induction.py
```
