# Continuing BHSM after the systems milestone

**Milestone identifier** · `bhsm-systems-2026-12-15`

This is a research baseline for a person or an AI resuming without the original conversation, computer or notebooks. Start with [BHSM from the common core to the cosmos](BHSM_SYSTEM.md). The [30 research questions](BHSM_RESEARCH.md) cover the theory, including alternatives that cannot all be true together.

## Reproduce the starting point

To replay exactly what was known at this milestone, start in a fresh directory. The tag fixes the revision even after the main branch moves on.

```sh
git clone --depth 1 --branch bhsm-systems-2026-12-15 https://github.com/ncarberry64/Berger-Hopf-Standard-Model.git bhsm-replay
cd bhsm-replay
git rev-parse HEAD
```

Record the printed commit with the research question. Use Python 3.12 and the dependencies in [pyproject.toml](../pyproject.toml). The first command below installs the project. All subsequent checks use local files only.

```sh
python -m pip install -e .
python scripts/bhsm_system.py --check
python -m pytest -q tests/test_systems_integration.py tests/test_systems_charged.py tests/test_systems_matter.py tests/test_systems_gravity.py
python -m pytest -q tests/test_ae4_mixed_event_response.py tests/test_ae4_mixed_terminal_hs.py tests/test_charged_lepton_pole_observable.py
```

`--check` creates both products twice in memory. It compares the results with each other and with the tracked [research guide](BHSM_RESEARCH.md) and [calculation baseline](../artifacts/systems/baseline.json). It reads the existing reference coefficients and the physical completeness matrix. It does not run a continuation campaign, reprocess any observations, change the frozen predictions or choose a physical state.

A clean run verifies algebra, selected numerical interfaces, domain guards and the consistency of the record. A discrepancy is a research lead. Save the old values and compare action, order, precision, domain, clock and state before considering a baseline change.

## Continue with the shared-response study

From a revision containing the [follow-up study](BHSM_SHARED_RESPONSE.md), use the commands below. The original milestone tag predates these commands. The calculation reads the saved results and checks both directions of the transfer without rerunning the long propagation or opening an observation.

```sh
python scripts/bhsm_response.py --check
python scripts/bhsm_response.py --section boundary
python scripts/bhsm_response.py --section mass_magnetic
python scripts/bhsm_response.py --json
```

The [response record](../artifacts/systems/shared_response.json) includes input hashes, exact rational certificates and the scope of each numerical control. Run `python scripts/bhsm_response.py` to list sections. Use `--write` only after reviewing a change. It replaces only this follow-up record. To run all five response test files from the repository root, use

```sh
python -m pytest -q tests/test_systems_response.py tests/test_systems_boundary_response.py tests/test_systems_lepton_response.py tests/test_systems_neutral_response.py tests/test_systems_metric_response.py
```

## Continue from the environmental response

The [four physical questions](BHSM_ENVIRONMENT.md) build on checkpoint `32c760d1`. Use a revision containing `scripts/bhsm_environment.py`. The [new record](../artifacts/systems/environment.json) pins exactly three inputs, the earlier response record and two saved 72-direction calculations. The script checks their hashes after normalizing line endings. It leaves the source records intact.

```sh
python scripts/bhsm_environment.py --check
python scripts/bhsm_environment.py --section carrier
python scripts/bhsm_environment.py --section joint
python -m pytest -q tests/test_systems_environment.py tests/test_systems_carrier_response.py tests/test_systems_stress_gravity.py tests/test_systems_magnetic_binding.py tests/test_systems_pole_inertia.py tests/test_systems_signed_modes.py
```

Use `--section signed_modes`, `--section pole_inertia`, `--section magnetic_binding` or `--section stress_gravity` for the separate checks. The option `--json` returns the full comparison and `--write` replaces only the new record. Preserve the distinction between the affine history comparison, the local coefficient calculation and the controls. The next test requires the normalized particle and current response to the same physical perturbation.

## Reproduce the particle, current and stress study

The [state study](BHSM_STATE.md) continues from `09d10312`. Read the [new record](../artifacts/systems/state_response.json) with the [projected path](../artifacts/systems/slice_path.json). The first command needs only the compact records and calculation modules. The second checks provenance against the original arrays in a full checkout. It extracts radius derivatives from the archive without continuing the trajectory.

```sh
python scripts/bhsm_state.py --check
python scripts/bhsm_slice_path.py --check
python scripts/bhsm_state.py --section shared_background
python scripts/bhsm_state.py --section enclosure
python -m pytest -q tests/test_systems_paired_source.py tests/test_systems_slice_bounds.py tests/test_systems_slice_current.py tests/test_systems_slice_stress.py tests/test_systems_spin_transport.py tests/test_systems_enclosure_balance.py tests/test_systems_radial_bounds.py tests/test_systems_shared_higgs.py
```

Use `python scripts/bhsm_state.py` for a list of sections. In particular, `bounds` and `linear_background` contain the two sign estimates. The sections `transport` and `shared_background` separate the prescribed mass and the responding scalar tests. The state script's `--write` updates only its result record. The path script's `--write` changes a pinned input, so review the projection and provenance before replacing it.

The preferred research branch starts with local formation and continues evolving the same state. Include the shared background and all contributing regions when testing a localized realization. Use the other preparations as controls and preserve the limits on absolute units, interacting states, photon normalization and metric response.

## Continue with the coupled spatial fields

The [coupled study](BHSM_COUPLED.md) starts from `aad0a86e`. It reuses four [pinned inputs](../scripts/bhsm_coupled.py) and writes a [separate result](../artifacts/systems/coupled.json). Its main calculation evolves the parent field from the current, the shared mass background and the two lengths that respond to their total stress. The local Maxwell and spatial radiation comparisons have distinct preparations.

```sh
python scripts/bhsm_coupled.py --check
python scripts/bhsm_coupled.py --section comparison
python scripts/bhsm_coupled.py --section parent
python -m pytest -q tests/test_systems_axis_gravity.py tests/test_systems_round_stress.py tests/test_systems_parent_enclosure.py tests/test_systems_hopf_radiation.py tests/test_systems_parent_launch.py tests/test_systems_coupled.py tests/test_systems_cone_series.py tests/test_systems_retarded_caps.py tests/test_systems_coupled_variation.py tests/test_systems_cap_dynamics.py
```

Use `--section local` for the aligned Maxwell mode and `--section radiation` for the spatial flux test. The sections `enclosures`, `junction`, `gravity` and `stress` give the associated checks. Run `--write` only when replacing the coupled record after reviewing the assumptions. The calculation reads the saved path and state and never restarts the archived trajectory.

Continue by deriving the joint gauge and metric source law across the parent. Check the [two normal forces](retarded_caps.md#working-backward), pressure and energy against the same preparation. Keep track of whether the particle is distributed in the parent or concentrated on a shared trace. The current test uses the second case. The intrinsic tube is a diagnostic surface. A material envelope still needs its own spatial state and motion law.

## Continue with the distributed particle source

The [distribution study](BHSM_DISTRIBUTION.md) starts at `ade9db5b` and checks the normal distribution of current, stress and material reaction. It uses the saved coupled calculation, family inputs and interior interval. The [new record](../artifacts/systems/distribution.json) distinguishes the bare wall, the transported wall and the oriented material comparison.

```sh
python scripts/bhsm_distribution.py --check
python scripts/bhsm_distribution.py --section material
python scripts/bhsm_distribution.py --section reciprocal
python -m pytest -q tests/test_systems_carried_wall.py tests/test_systems_distributed_variation.py tests/test_systems_material_reaction.py tests/test_systems_normal_balance.py tests/test_systems_normal_domain.py tests/test_systems_source_inverse.py tests/test_systems_volume_variation.py tests/test_systems_wall_measure.py tests/test_systems_distribution.py
```

The sections `domain`, `carrier`, `historical_wall`, `inverse`, `normal_balance` and `static_support` give independent controls. Use `bare` and `transported` for the two historical-mode comparisons. The option `--write` only replaces the distribution record after two identical builds. No old trajectory is recomputed.

Continue with the [normal material condition](material_reaction.md#necessary-pole-condition). Evaluate the missing normal spinor, background, fiber and metric contributions in the same preparation. Test both bounded pressure at the pole and absence of a concentrated source at the median. The numerical moment is a check on that derivation. It is not a new fitted constant.

## Continue with the electron

Start with the [author clarification on the electric surface and gravitational displacement](BHSM_SURFACE_AND_BUBBLE.md). Compare a local bubble with a smaller candidate in the same environment, allowing the surface to respond. Use the fixed-geometry calculation below as a control. It does not vary the bubble itself.

The [electron study](BHSM_ELECTRON.md) starts at `10e30231`. It reads four pinned records and tests what the minimum three-dimensional electromagnetic field can support, which current it needs, and what that implies for the family count and pressure. The [record](../artifacts/systems/electron.json) keeps the two spatial comparisons and the parent calculation separate.

```sh
python scripts/bhsm_electron.py --check
python scripts/bhsm_electron.py --section hopf
python scripts/bhsm_electron.py --section electron
python scripts/bhsm_electron.py --section pressure
python -m pytest -q tests/test_systems_surface_minimum.py tests/test_systems_hopf_zero.py tests/test_systems_electron_families.py tests/test_systems_electron_equilibrium.py tests/test_systems_electromagnetic_pressure.py tests/test_systems_electron.py
```

Use `surface` and `families` for the wave and internal mode counts. The option `--write` replaces only the electron record after two identical builds. The [next calculation](BHSM_ELECTRON.md#next-decisive-calculation) is the joint variation of the normal particle state, material and geometry. Preserve the distinction between a charged spinor supplied to an operator and one derived from electromagnetism.

## Continue with the flow around and through a bubble

The [surface-flow study](BHSM_SURFACE_FLOW.md) starts at `579747cb`. The [record](../artifacts/systems/surface_flow.json) reuses five pinned results. Check the spatially varying packet against the coincident profile before attributing a magnetic response to the metric.

```sh
python scripts/bhsm_surface_flow.py --check
python scripts/bhsm_surface_flow.py --section saved_and_localized
python scripts/bhsm_surface_flow.py --section twist
python scripts/bhsm_surface_flow.py --section cassimere
python -m pytest -q tests/test_systems_cassimere_flow.py tests/test_systems_compact_twist.py tests/test_systems_geometry_sources.py tests/test_systems_hopf_bending.py tests/test_systems_obstacle_flow.py tests/test_systems_spin_magnetism.py tests/test_systems_surface_casimir.py tests/test_systems_axial_metric.py tests/test_systems_surface_flow.py
```

Other sections are `obstacle`, `spin`, `local` and `casimir`. The option `--write` replaces only the flow record after two identical builds. The next question is whether the charged state, material profile and metric select a persistent oriented flow together. Require the same orientation and charge in the direct and metric terms. Verify the full stress, including parent pressure, before assigning a physical moment.

## Continue with the responding bubble

Start at [the bubble study](BHSM_BUBBLE.md) after `4f774d3b`. The [record](../artifacts/systems/bubble.json) reads six pinned inputs, including the previous flow record and the archived cap calculations. The field and metric tests have different assumptions. Keep the intrinsic electron length separate from the parent cap radius.

```sh
python scripts/bhsm_bubble.py --check
python scripts/bhsm_bubble.py --section joint
python scripts/bhsm_bubble.py --section correction
python -m pytest -q tests/test_systems_bubble_transport.py tests/test_systems_bubble_geometry.py tests/test_systems_bubble_joint.py tests/test_systems_rotor_selection.py tests/test_systems_skin_stability.py tests/test_systems_electron_stability.py tests/test_systems_bubble.py tests/test_systems_bubble_correction.py
```

Other sections are `geometry`, `transport`, `rotation`, `internal` and `cap`. Use `--write` only to replace this study's record after two identical builds. Continue with the two displaced spinor profiles in [the first stationary correction](bubble_correction.md). Carry their revised charge, current and stress into the same metric and boundary equations. Test equality of the current crossing each cut with the change in enclosed charge. Require the physical rotation law and the stress on the boundary before interpreting a steady circulation as a stable electron.

## Continue with the knot and spacing test

[The knotted excitation study](BHSM_KNOT_SPACING.md) starts at `0dcb7060`. It uses four pinned records. The [calculation](knot_spacing.md) gives the cross energy of two held fields and the local spin weight at their midpoint. No exchange data were fitted.

```sh
python scripts/bhsm_knot_spacing.py --check
python scripts/bhsm_knot_spacing.py --json
python -m pytest -q tests/test_systems_knot_overlap.py tests/test_systems_knot_spacing.py
```

The option `--write` replaces only the [spacing record](../artifacts/systems/knot_spacing.json) after two identical builds. For a material test, compare two equal-length bonds in different directions. Use one prescription for the host and the constrained electronic state in both orientations. Derive magnetic response and strain from the same energy and evaluate its stability after allowing the state to relax. Keep the profile width independent of the measured bond length.

## Continue with the magnetic materials and stacked sheets

Use the [materials study](BHSM_MATERIALS.md) after `f29a0352`. The [measurement notes](graphene_registry.md) identify the original workbooks for an optional replay from atom coordinates. By default the replay checks the stored aggregates, the prior study and the numeric comparisons offline.

```sh
python -B scripts/bhsm_materials.py --check
python -B -m pytest -q tests/test_systems_graphene_registry.py tests/test_systems_site_exchange.py tests/test_systems_material_strain.py tests/test_systems_dtn_response.py tests/test_systems_titanium_spectrum.py tests/test_systems_spin_spacing.py tests/test_systems_materials.py
```

Start from the measured map of **both** interfaces. Keep carrier filling and magnetic history fixed across offsets. Reserve one displacement for testing the result. No formal claim changes on the strength of a fitted material coefficient.

## Continue with gap flow, current and pressure

Start from [the gap study](BHSM_GAP_FLOW.md) after `e65d04a1`. The [record](../artifacts/systems/gap_flow.json) reads the saved materials and surface-flow results. It does not repeat the atom reconstruction or fit the action.

```sh
python -B scripts/bhsm_gap_flow.py --check
python -B -m pytest -q tests/test_systems_gap_metric.py tests/test_systems_gap_stack.py tests/test_systems_gap_orbit.py tests/test_systems_gap_counterflow.py tests/test_systems_gap_reciprocity.py tests/test_systems_gap_observations.py tests/test_systems_gap_flow.py
```

Treat the fixed charge waves, the voltage-driven stack and the guided charge as separate controls. To replace them with one carbon calculation, determine which charge and momentum can move, include the material supports and direct electronic current, and test both interface forces on a reversible branch. The ordinary metric contribution has a stringent [scale bound](gap_metric.md#ordinary-gravity-gives-a-stringent-scale-test).

## Continue with the detached electron and its environment

Read [the coupling study](BHSM_KNOT_COUPLING.md) after `ecc4b27f`. It reuses the electron, materials and gap-flow records and keeps the [external comparison](novickis_comparison.md) separate. All checks below run offline.

```sh
python -B scripts/bhsm_knot_coupling.py --check
python -B -m pytest -q tests/test_systems_knot_lift.py tests/test_systems_knot_inverse.py tests/test_systems_knot_current.py tests/test_systems_detached_surface.py tests/test_systems_novickis_comparison.py tests/test_systems_knot_coupling.py tests/test_systems_knot_environment.py tests/test_systems_knot_families.py
```

Work backward from a common intrinsic state to the [required environmental response](knot_environment.md). Preserve the distinction between the origin of charge, the measured electromagnetic field and the host. The [exterior and support tests](detached_surface.md) delimit which shape and branch can be used. Use [the saved family and Operation Muon comparison](knot_families.md) to distinguish common scaling, internal changes and transverse magnetic response. Retain the [current calculation](knot_current.md) as a conditional solution of part of the equations. Do not impose the illustrative compact cutoff on a new physical state.

## Continue with parent flow and electric contact

Read [the shared response law](BHSM_KNOT_RESPONSE.md) after `1bc00188`. Keep the knot in electrical contact. The [parent geometry](parent_support.md) carries differential flow before the knot forms. The [formation event](knot_formation.md) gives a local crossing condition. Distinguish bounded [internal motion](joint_caps.md) from free variation of the contact and pressure. The [replay](../scripts/bhsm_knot_response.py) uses the earlier electron, family, field and Operation Muon calculations in place.

```sh
python -B scripts/bhsm_knot_response.py --check
python -B -m pytest -q tests/test_systems_knot_binding.py tests/test_systems_knot_stability.py tests/test_systems_family_concavity.py tests/test_systems_family_caps.py tests/test_systems_family_magnetic.py tests/test_systems_knot_response.py tests/test_systems_joint_caps.py tests/test_systems_electric_contact.py tests/test_systems_parent_support.py tests/test_systems_knot_formation.py
```

Next use the normal state and parent response to determine the relation between lateral contact width and normal spread. Compare the work along that variation, retaining angular current, normal stress and both moving faces. No external spring, background rotation rate or mass adjustment is selected.

## Continue with the moving parent

Start with [what holds the knot together](BHSM_FLOW_SUPPORT.md) following `77bd7987`. The [saved study](../artifacts/systems/flow_support.json) retains separate tests for local size, torque, normal spread, pressure and the evolving link. The new record checks both corrected cap charges against the earlier digest. Reuse the archived fields and family results.

```sh
python -B scripts/bhsm_flow_support.py --check
python -B -m pytest -q tests/test_systems_flow_scale.py tests/test_systems_flow_pressure.py tests/test_systems_flow_torque.py tests/test_systems_flow_winding.py tests/test_systems_flow_normal.py tests/test_systems_flow_support.py
```

Next retain the normal state and local current on a finite moving surface. Derive the parent reaction to a change of shape and include angular recoil. Track the charge and the winding separately. An arbitrary signed return is insufficient without a current source and its work.

## Finite moving surface checkpoint

[Resume the finite surface work](BHSM_FINITE_SURFACE.md) after `bcdd8296`. The notes record which results need independent review and how to replay the calculations.

## Pick up any question

```sh
python scripts/bhsm_system.py
python scripts/bhsm_system.py --topic charged
python scripts/bhsm_system.py --route fields molecules
python scripts/bhsm_system.py --route atoms cosmos
python scripts/bhsm_system.py --json
```

The first command lists keys. A topic gives its assumptions, scoped result, next calculation, rejection test, incoming quantities, affected outputs and related formal requirements. A route finds a shortest path in a directed graph that includes feedback. It is a reading order. It does not show that a physical conversion has been established. The JSON command emits all topic records with incoming links. The repository [JSON](../data/bhsm_system.json) stores the forward links once. Keys in `baseline_fields` point into `results` in the baseline. An empty list means there is no corresponding calculation in this replay. A null physical field is unknown, never a measured or proved zero.

| Starting question | Topic keys | What to carry forward |
|---|---|---|
| Can a common origin constrain regular geometry? | `core`, `surface`, `geometry`, `cycle` | Preserve the absence of a core clock. State the matching variable and conservation test. |
| Does an event change the state that supports it? | `envelope`, `event`, `state` | Keep six sector blocks, source, constraint and both derivatives. Separate software examples from physical blocks. |
| Can the same operator account for mass and a magnetic measurement? | `families`, `scale`, `charged`, `magnetic` | Keep the three-family order, full covariance and kinetic response. The [mass tests](systems_mass.md) and [separated kernel](systems_charged.md) have different domains. |
| How do particles become matter with inertia? | `fields`, `strong`, `capture`, `neutral`, `atoms`, `molecules`, `thermal`, `inertia` | Use one current, conserve charge through capture, include recoil, and close [the stress balance](systems_matter.md). |
| Is a collective gravity mechanism distinct from ordinary structure? | `stress`, `stars`, `optics`, `holes`, `cosmos` | Compare two potentials on one source. Inspect the [exterior incompatibility](systems_gravity.md) and [NightCrawler alternatives](BHSM_NIGHTCRAWLER.md) before transferring parameters. |
| Which observation can still settle a question? | `measurement`, `research` | Check [scored, reserved and ambiguous cases](BHSM_EXPERIMENTS.md). A revised interpretation of a scored target is a development result. |

## Reading the claims

- **Definition** records the author’s meaning, a declared convention or the required construction.
- **Proposal** identifies a mechanism that needs a physical map or a discriminating test.
- **Conditional** identifies a result under specified assumptions. The assumptions and any exclusions travel with it.
- **Comparison** identifies a confrontation between alternatives, an empirical check or a historical screen. A match alone cannot select an upstream coefficient.

These four descriptions help navigation. The authoritative release categories and required physical evidence remain in the [definition of done](BHSM_1_0_DEFINITION_OF_DONE.md) and [physical completeness matrix](../artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json). The latter has 18 rows at this milestone. All are recorded as open physical requirements, including rows with implemented conditional machinery. The number of topics, links or passing tests is not a fraction of physical completion.

### Avoid these collisions of meaning

| Symbol or phrase | Keep distinct |
|---|---|
| Core, parent and child | The abstract common core has no ordinary spacetime variables. Parent and child in the retarded solve are regular states. |
| S8, S5\|4 and S4 | Provisional geometry, relative cap description and intrinsic localized theory. Each restriction needs its own domain and normalization. |
| $z$, $E$ and a measured frequency | A resolvent parameter, the energy of a justified readout and a frequency in a named clock require an explicit conversion. |
| $Y$, $m$, $M$ and $Z$ | Family coupling, local tree mass, normalized physical pole and kinetic residue. Preserve heavy, middle, light order for the charged inputs. |
| $D$ | The pole consumer uses the exponential of a logarithmic residual. The independent spacing test uses $(M_\mu-M_e)/(M_\tau-M_\mu)$. Spell out which one is intended. |
| $\ell$, $\ell_K$ and a spectral length | A projected screening range, a curvature-to-mass conversion and an action scale cannot be exchanged by dimensional resemblance. |
| $\sigma=0$, loss of support and global renewal | A local material interface, a change of the permitted state class and a whole-surface hypothesis need separate conditions. |

## A useful first continuation

Pick a quantity that already has two independent ways to check it. For a charged state, compute the three signed, normalized two-point responses to one admissible state change. Test both independent log ratios before adding the transverse vertex. For gravity, fix a source and ask whether the same metric predicts a motion and a lensing observation. For the cycle, close the cell and store budgets before inferring any change of the cosmic mean. In each case the first unresolved conversion is the research question. Do not reconstruct already accepted input algebra to fill it.

## Recording a revision

1. Identify the question by its stable key. Record the baseline revision, intended observable, action, domain, state, units, error model and which evidence could reverse the conclusion. Specify independently fixed inputs and calibration.
2. Add a test that fails under the incorrect transfer. Include a control, a bound or an explicit counterexample. Recheck downstream consumers using `--topic`. A changed basis or orientation requires its own conversion test.
3. Revise the calculation and the relevant topic in `data/bhsm_system.json`. Run `python scripts/bhsm_system.py --write` to regenerate **only** the two products above, inspect the diff and rerun the checks. Preserve the tagged baseline and all earlier adverse outcomes.
4. For a physical promotion, provide the evidence required by the corresponding matrix rows and run the repository’s scientific and public-claim audits. Keep a new prediction separate from inputs and previous scores.

A concise handoff should include the topic key and revision, what changed, how to reproduce it, which result would have contradicted it, remaining uncertainty and the first unresolved dependency. This keeps the next researcher independent of chat history.
