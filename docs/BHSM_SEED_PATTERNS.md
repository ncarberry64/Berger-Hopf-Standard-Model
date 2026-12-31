# Which seed patterns could give the Standard Model?

[Whole system](BHSM_SYSTEM.md) · [Particle and interaction calculations](seed_labels.md) · [Pressure and the pulse](seed_response.md) · [Collisions and horizons](seed_collision.md) · [Results](../artifacts/systems/seed_patterns.json)

**Forward comparison.** The [conditional charge derivation](sm_surface_labels.md) generates the relative charge assignments before checking the saved table. It lists which restrictions on physical responses remain open.

**Follow-up.** The [minimum response study](BHSM_SEED_MINIMUM.md) tests other orientations, a common time evolution and the number of independent components a local exchange requires.

## The physical question

Norman P. Carberry proposes that the same process underlies all Standard Model particles. A pure-energy arrangement on its own field presents features and gaps. The spacetime that happens to lie between the features travels with the geometry during a pulse. What returns, what stays with another excitation, and what is carried away depend on that geometry and the surrounding differential. The skin stays connected. An impact can add to an existing daughter, form a new one or interrupt the return of the old seed. Norman identifies a black hole event horizon as a large-scale de-encapsulation event. These are the hypotheses being tested here.

**The strongest clue is a repetition with a difference.** Four different electric charges share exactly the same lowest scalar pattern in the saved calculations. Within the charged leptons three quite different patterns have the same electric charge. A picture of that scalar pattern by itself cannot tell us the charge. A physical model has to include how the pattern couples to its surroundings. This is consistent with [opposite charges around the same underlying geometry](BHSM_HANDEDNESS.md). It leaves the physical location and origin of that distinction to be derived.

![Signed real field projections for the twelve saved slots and interaction roles for the bosons](../artifacts/systems/seed_patterns.png)

**How to read the disks.** They are computed sections of one choice of internal wave orientation. Each is drawn in the same coordinates and on the same scale. Neither the circular edge nor the lobes specify a material outline. Counts of colored lobes give no count of physical spikes, openings or particles. Reversing a complex phase by conjugation actually leaves this real view unchanged. [Reproduce the image](../scripts/plot_bhsm_seed_patterns.py).

## What survives the comparison?

| Looking backward from the target | What an incoming or returning BHSM excitation must explain |
|---|---|
| Electron, muon and tau | One electric relation survives three internal patterns. Their opposite charges can use the same unsigned densities. An intrinsic electric pattern can persist even if the surrounding flow reverses briefly. |
| Electron, muon and tau neutrinos | Three weak flavors require a rule relating production and detection to propagation. The two nonzero neutral modes have the same round eigenvalue and different responses to stretching. N₀, N₁, N₂ are internal slots only. |
| Up, charm, top and down, strange, bottom | A color triplet repeats in both rows. Exchanging weak partners changes charge by one unit at fixed color. The two rows respond differently to the same stretch. |
| Antiparticles | Conjugation reverses the charge and conjugates color. Matching intensities alone cannot distinguish which way the differential is organized. The fate of neutral conjugates depends on the neutrino model. |
| Eight gluons | Six exchanges of color and two independent diagonal directions. A viable response must close on this algebra and account for confinement separately. |
| W⁺ and W⁻ | Opposite exchanges of weak partners. In the chosen scalar comparison a common profile needs at least four harmonic components for full rank and twelve to populate every direct pair. |
| Photon and Z | Two neutral directions are distinguished by which leaves the Higgs background fixed. This is a sharper constraint than zero electric charge. |
| Higgs | One physical scalar amplitude after symmetry breaking. Its allowed fermion pairings trace three complete color squares and a lepton square missing one corner in the minimal model. |

The [CERN particle overview](https://home.cern/science/physics/standard-model) and the [saved chiral bundle](../artifacts/BHSM_aether_hybrid_standard_model_bundle_v15_53.json) supply the target. Spin, statistics and the three observed copies enter as constraints. Quarks have three colors. Composite hadrons, gravity, and a neutral singlet extension are separate questions. A third family, three colors and Norman's proposed three-way flavor handedness would each need its own physical justification.

### Three ways the proposal can fail

1. **Pressure alone.** For the orientation shown, a positive local weight shared even just by bottom, strange and down fails the saved hierarchy. The strange and down densities cannot both be made small enough. The same test fails for electron and strange. [Exact bounds and their assumptions](seed_response.md).
2. **Pulsing.** A response accumulated through a cycle can reproduce the saved exponential rule algebraically. If its two integrated strengths fluctuate between cycles, a strict inequality appears among the muon, strange and charm responses. The rate can vary within a pulse. The distinction between these two cases provides a test of a future dynamical calculation.
3. **Impact.** Two field histories with identical starting electric lines, energy density and stress can have different futures. One loses the two separate circulation regions even while energy flows in. The other feeds both. This establishes a way to change the available enclosure without tearing a surface. [What this proves about daughters and what it leaves open](seed_collision.md).

## Next discriminating calculation

Use the same action and parent initial data to obtain the missing magnetic indices, the left and right overlaps and the spacetime returning at each step. Predict the integrated responses of the strange and charm slots. Hold the muon out and test the [cycle inequality](seed_response.md#the-three-sector-pulse-test) before looking at the other slots. Then project the same state on the charged currents and follow the outgoing channels of a collision. Record failure if it needs an independent orientation, weight or support scale for each answer. A common profile and measured masses inserted by hand cannot decide this question.

The calculation leaves the spatial shapes, spin and charge generation, selection of exactly three families, numerical fine-structure ratio, absolute mass scale, mixing, collision probabilities and horizon conversion open. The [existing lepton discrepancy](knot_families.md) and [concavity test](family_concavity.md) still apply. No fitted masses, rates or mixing entries enter this search.

## Reproduce from checkpoint 9648c291

```sh
python scripts/bhsm_seed_patterns.py --check
python scripts/plot_bhsm_seed_patterns.py --check
python -m pytest -q tests/test_systems_seed_patterns.py
```

The [builder](../scripts/bhsm_seed_patterns.py) verifies five saved inputs. The [inverse calculation](../src/bhsm/systems/seed_patterns.py), [field comparison](../src/bhsm/systems/seed_collision.py) and [tests](../tests/test_systems_seed_patterns.py) leave their parent results intact. The checks use the same versions of the plotting libraries and fonts for image reproduction.
