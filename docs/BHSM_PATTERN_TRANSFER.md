# How a differential can persist between transfers

[Whole system](BHSM_SYSTEM.md) · [Previous induction test](BHSM_SEED_INDUCTION.md) · [Resume](BHSM_CONTINUE.md#continue-with-pattern-transfer) · [Numerical record](../artifacts/systems/pattern_transfer.json)

**A continuous flow can carry a local difference long after the interaction that created it has ended.** In the parent model, changing the directions of selected passing paths leaves an imbalance without rotating the parent as a whole. The way the change is made matters. One abrupt transfer excites enough motion to reverse the difference. Spreading the same total change over several passages can keep its sign afterward.

This study continues `541cbe20`. It follows Norman P. Carberry’s distinction between the pure-energy seed and the spacetime differential around it. The seed constrains where passing spacetime can turn or pass through. A pattern in the surroundings can outlast the particular contact that set it. The proposed identification of the passing population with BHSM spacetime remains conditional.

![Comparison of abrupt and gradual pattern transfer and their work](../artifacts/systems/pattern_transfer.png)

**Follow-up.** The [moving boundary study](BHSM_MOVING_BOUNDARY.md) checks which earlier turns can come from actual incidence. It follows the local difference through a reversal and tests how the parent receives the recoil.

## Work backward from what must last

The earlier [seven-wave test](seed_beats.md) ruled out one way of making the additional current invisible. It also gave a useful diagnostic. Compare how the first two excited neutral lepton states respond to motion in the two angular planes. The difference $D=d_{N,2}-d_{N,1}/3$ detects an imbalance that the earlier paired response cannot change.

Three requirements are physically different.

- **Positive pressure.** Either direction of flow can supply it. A [shape displacement](transfer_rays.md) starts motion from zero in the asymmetric passing population. In this projection the mean square stays positive over every interval as long as one undisturbed return, without a continuing drive. The direction reverses.
- **A persistent direction.** The differential also needs a retained imbalance that outweighs the reversing motion. The [redirection calculation](transfer_band.md) shows how to do this in a limited parent model.
- **Recovery after damage.** A preserved pattern can survive an ordinary wave. If the interaction changes the retained imbalance itself, recovery needs another transfer. The [opening calculation](transfer_gap.md) gives separate conditions for both cases.

## Follow the same flow forward

Use the earlier continuous population of neutral paths. Assume a small fraction turns back in both angular directions when it meets a specified part of the geometry. Preserve its radial progress. Choose the accepted range by requiring zero total change in both angular momenta. This leaves a calculated local difference. Exchanging the two angular planes reverses its sign. The completed redirection alone preserves the energy density and pressure of the passing population. The resulting shift and deformation cost energy.

The path distribution retains the change because each unperturbed path carries its angular labels forward. The surrounding shape and current then exchange energy. Large oscillations can overwhelm the retained part. The calculation follows both during the transfer and after it stops.

| Preparation at the same small total redirection | Result in the degree-nine comparison | Work coefficient |
|---|---|---:|
| One passage | $D$ crosses zero after contact ends | $31.72\times10^{-6}$ |
| Seven equal passages | $D$ stays positive, with a computed lower bound of $2.02\times10^{-6}$ per unit redirection | $21.72\times10^{-6}$ |
| Unequal passages with sufficiently gradual changes | A weaker positive bound holds for every later time | Depends on the sequence |

Work scales as the square of the small redirected fraction. The seven-pass example costs about 32% less in this sector. Seven is a sufficient example. The [general bound](transfer_band.md#a-criterion-independent-of-exact-reinforcement-timing) uses the variation of successive transfer strengths, allowing uneven encounters. The model still uses the unperturbed return period and a trial angular acceptance rule. It neither predicts a seven-step particle cycle nor identifies $D$ with charge or spin.

## Hindsight on the opening and the family corrections

**The same opening can remember its last connection.** In the separate [two-obstacle comparison](transfer_gap.md), a regular split of previously joined boundaries leaves a calculable circulation. The isolated circulation stays fixed while fresh flow passes. At the saved opening the two contact histories give identical field energy and opposite force directions. Repeated partial contact can reduce a circulation error. The source must do work and another part of the system must absorb the exported energy.

**Matching at the end of a cycle changes the family test.** A [standing field with five components](transfer_standing.md) allows a protected symmetry that the earlier traveling pattern lacked. The unwanted projected drift vanishes. In the free comparison the partner phases agree at the end of each pressure cycle even though they differ between returns. The amplitudes are inferred from the desired answer and their required energy exceeds the reference by millions of times. The symmetry result does not settle the pressure supply or derive color.

The slit, optical ray and family calculations test distinct mechanisms. Their energies cannot be added. No conversion between their clocks or geometries is assumed.

## The next physical test

Derive the angular redirection from a moving accessible boundary. Calculate its distribution over incidence, its recoil and its work, including the response of charged matter. The decisive checks are whether it produces the needed imbalance with negligible total torque, whether it spreads transfer gently enough to preserve the sign, and whether it replaces a lost imbalance after a disturbance. A conservative oscillation within a protected range differs from attraction back into it. Stable charged particle recovery remains open.

## Reproduction

The [builder](../scripts/bhsm_pattern_transfer.py) checks five saved inputs. It reconstructs the unsaved angular coefficients once per build. It reuses the stored split, matter modes, targets, energy reference and unit conversion. The [time integration](../tests/test_systems_pattern_transfer.py) checks the work and motion independently of the spectral formula.

```sh
python scripts/bhsm_pattern_transfer.py --check
python scripts/plot_bhsm_pattern_transfer.py --check
python -m pytest -q tests/test_systems_pattern_transfer.py tests/test_systems_transfer_rays.py tests/test_systems_transfer_standing.py
```
