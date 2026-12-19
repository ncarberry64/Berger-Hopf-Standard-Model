# Berger–Hopf Standard Model (BHSM)

[![Scientific CI](https://github.com/ncarberry64/Berger-Hopf-Standard-Model/actions/workflows/ci.yml/badge.svg)](https://github.com/ncarberry64/Berger-Hopf-Standard-Model/actions/workflows/ci.yml)
[![Institutional checks](https://github.com/ncarberry64/Berger-Hopf-Standard-Model/actions/workflows/institutional.yml/badge.svg)](https://github.com/ncarberry64/Berger-Hopf-Standard-Model/actions/workflows/institutional.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20663419.svg)](https://doi.org/10.5281/zenodo.20663419)

BHSM investigates whether Berger–Hopf internal geometry and a shared action
can organize particle families, mass hierarchies and interactions. Its
scientific ambition is to explain patterns that are otherwise entered as
separate quantities. Establishing that connection would be significant;
the complete physical derivation and experimental validation remain open.

## Citation & Publications

**Norman Carberry** publishes as [Norman P. Carberry](https://orcid.org/0009-0000-6650-3485).

| Work | Version DOI | All versions or repository copy |
| --- | --- | --- |
| Berger-Hopf Standard Model (BHSM) · Zenodo software v1.2.0 | [10.5281/zenodo.20663419](https://doi.org/10.5281/zenodo.20663419) | [10.5281/zenodo.20663418](https://doi.org/10.5281/zenodo.20663418) |
| [A Hyperspherical Scalar–Topographic Framework for Late-Time Cosmological Anomalies](https://www.preprints.org/manuscript/202601.1427/v1) · Preprints.org v1 | [10.20944/preprints202601.1427.v1](https://doi.org/10.20944/preprints202601.1427.v1) | [Same version on Zenodo](https://zenodo.org/records/25109275) |
| Lensing Signatures of Spatially Extended Black-Hole Populations in Galaxies · [Zenodo preprint v1.0 (PDF)](https://zenodo.org/records/25103068/files/BHSM_Lensing_Manuscript_MDPI_Final_2026-12-10.pdf) | [10.5281/zenodo.25103068](https://doi.org/10.5281/zenodo.25103068) | [10.5281/zenodo.25103067](https://doi.org/10.5281/zenodo.25103067) |

Cite the paper or software you used. For code, include the relevant artifact
and exact revision. See the [citation guide](docs/how_to_cite.md) and
[CITATION.cff](CITATION.cff).

The lensing supplement also cites the *Charting the Galactic Underworld I*
dataset by Wagg et al. [10.5281/zenodo.23399541](https://doi.org/10.5281/zenodo.23399541).

## Research guides

**[BHSM systems milestone · 15 December 2026](docs/BHSM_SYSTEM.md)**

Follow the physical picture from the common core to particles, matter and cosmic
renewal. The [research guide](docs/BHSM_RESEARCH.md) gives each question, assumption,
result and next test. [Resume here](docs/BHSM_CONTINUE.md) for the verification
command and a machine-readable record for human and AI collaborators.
The [shared-response study](docs/BHSM_SHARED_RESPONSE.md) tests what particle
measurements, energy exchange and gravity can reveal about their surroundings.
[One change in the environment](docs/BHSM_ENVIRONMENT.md) follows the same
change through mass, magnetism, inertia and gravity.
[What a particle carries](docs/BHSM_STATE.md) follows a prepared state into
the shared background, electromagnetic current and gravitational source.

This repository is the **academic record and reproducible research surface**.
Researchers reviewing the new Blackhole Tracker manuscript should start with
the [Blackhole Tracker research guide](docs/BLACKHOLE_TRACKER_RESEARCH_START.md):
paper, reviewed PDF, installable app, replay and supporting BHSM sources in one
route. The formal research record is here; `Manuscript-Generation` is the
development workspace.

The [BHSM Museum](https://ncarberry64.github.io/Berger-Hopf-Standard-Model/)
is the public-facing collection, with plain-language exhibits and visible
measurement, calculation, comparison and simulation labels. Its permanent
science exhibits cover decays/collisions, magnetic moments, SM predictions,
SM equivalence, force unification, spectral structure and the Blackhole
Tracker's compact-lens mass/motion workflow. Sandbox comparisons
are supplementary. The [Museum update contract](docs/MUSEUM_SCIENCE_UPDATE.md)
connects reviewed derived results to these same public exhibits.

## Start with your research question

For a map of the whole record, use the [repository guide](docs/REPOSITORY_GUIDE.md).
The [dated open research register](docs/OPEN_RESEARCH.md) distinguishes merged
main from active PRs and later public branch work. The
[organization plan](docs/REPOSITORY_CLEANUP_PLAN.md) records the preservation and
integration order for this cleanup.

| Audience or task | Entry point |
| --- | --- |
| Review the new Blackhole Tracker manuscript or try its app | [Research start](docs/BLACKHOLE_TRACKER_RESEARCH_START.md), [reviewed PDF](papers/bhsm_blackhole_tracker_20261021/manuscript/main.pdf) and [Museum exhibit](https://ncarberry64.github.io/Berger-Hopf-Standard-Model/#blackhole-tracker) |
| University, laboratory, reviewer or teaching group | [Institutional start](docs/INSTITUTIONAL_START.md) — portable setup, offline checks and reporting |
| Evaluate the scientific proposal | [Claim boundaries](CLAIMS.md), [current status](docs/current_bhsm_status.md), [theory ledger](theory/gate_ledger.md) |
| Core, surface and terminal-transition hypothesis | [Norman's dated amendment](docs/BHSM_NORMAN_CORE_SURFACE_AMENDMENT_20261022.md) — recovered matching, computed regular response and precise terminal requirement |
| Inspect particle-family and mass structure | [Charged-lepton action](theory/ae31_c2_intrinsic_m4_lepton_action.md), [quark normalization gap](theory/ae31_c2_quark_yukawa_normalization_no_go.md) |
| Inspect enclosure and interacting-state construction | [Existing-state integration](theory/ae4_current_c2_physical_enclosure_state_integration.md), [response integration](theory/ae4_event_response_jet_integration.md) |
| Examine the sandbox comparisons | [Complete source snapshot](docs/museum/sandbox_comparison_source_2026-09-02.md), [machine-readable values](data/museum/bhsm_sandbox_comparison_20260902.json) |
| Reuse an external-runtime adapter | [Integration guide](integrations/README.md), [CERN ROOT](integrations/cern-root/README.md) |

The [documentation index](docs/README.md) separates current entry points from
the retained versioned research catalog. Start with the current status and the
sources for the particular claim being reviewed; a historical campaign's
conclusion applies to its stated action and domain.

## Scientific structure and present limits

The retained historical mode screen uses the Berger scalar-spectrum proxy

```text
lambda(k,j;a) = a²(k−2j)² + 2((2j+1)k−2j²)
m_i/m_3 = exp(−lambda_i/(4π)).
```

This is a conditional geometric hierarchy screen. Mode selection, action
ownership, normalization and the physical observable map must each be
established; a numerical match alone is not a prediction. Later action and
domain constructions retain their own explicit authority and scope.

| Question | Current authority |
| --- | --- |
| Families and local enclosure | Existing family/mode fibers and the action-owned local carrier are reused; they are not rebuilt for each downstream calculation |
| Charged leptons | A family-noncentral Yukawa operator and conditional local mass shells exist; global dressed poles and the matched-parent energy readout remain open |
| Neutral and quark sectors | Existing response and ratio structures are retained; the physical neutral propagator/intertwiner and quark normalization maps remain open |
| Common interacting solution | Six-sector assembly and response handoffs exist; compatible physical block values and full event/Noether balance remain open |
| Gate 7 | `ACTIVE_NOT_CLOSED`: the frozen-center causal certification and two-radius proof remain on the established computation track |
| Full physical completion | `FULL_BHSM_COMPLETE = FALSE` |

The [canonical system map](artifacts/current_semantics/BHSM_CURRENT_SYSTEM_INTEGRATION_MAP.json)
links the current dependencies. The merged full-field boundary research is
scoped to its retained action/domain; local assembly is not a substitute for
its missing physical reset and interface data.

## Portable first run

Use Python 3.12 for the institutional baseline; the core declares Python 3.10+.
No GPU, ROOT, commercial algebra system, cloud account or detector download is
required for this path.

```bash
git clone https://github.com/ncarberry64/Berger-Hopf-Standard-Model.git
cd Berger-Hopf-Standard-Model
python -m venv .venv
# POSIX: source .venv/bin/activate
# PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install -e .
python tools/institutional_check.py --smoke --json tmp/institutional-check.json
python -m bhsm.interface physics-status --format markdown
```

The check is offline after installation and bounded to a small test set. It
reports dependency versions, revision, frozen-file integrity and scientific
status; it starts no proof campaign. See [QUICKSTART.md](QUICKSTART.md) for
activation-free commands and [institutional setup](docs/INSTITUTIONAL_START.md)
for Conda, containers, Jupyter, clusters and offline environments.

## Reproducibility and comparison policy

Every scientific output must identify its action, domain, inputs, source
revision and claim class. Measured masses and mixing values must not select
an upstream branch, mode, coefficient, normalization or correction. Frozen
predictions remain unchanged. The sandbox snapshot is comparison-only and
its supplied reference markers are not independently verified measurements.

### Engine Validation Versus Physics Validation

Engine tests do not validate BHSM as particle physics. CERN Open Data tests verify coordinate transformations on real collision
four-vectors. They do not establish BHSM physics, detector reconstruction,
collider-production readiness or institutional endorsement. Computational
and research achievements are collected in one separate Museum exhibit.

## Repository map

| Path | Contents |
| --- | --- |
| `src/bhsm/interface/` | Scientific operators, conditional models and reporting interfaces |
| `theory/`, `docs/` | Derivations, authority boundaries, reviews and source provenance |
| `papers/bhsm_blackhole_tracker_20261021/` | New tracker manuscript, reviewed PDF, calculations, internal reviews and provenance |
| `papers/bhsm_angular_lensing_20261021/`, `papers/bhsm_state_rotation_20261021/` | Preserved supporting lensing and Hopf research, with their own source and domain records |
| `artifacts/` | Machine-readable evidence, certificates and open-gate records |
| `tests/`, `tools/` | Focused reproduction, integrity audits and institutional checks |
| `integrations/` | Optional ROOT, container and external-runtime adapters |
| `products/blackhole_tracker/` | Formal compact-lens tracker source snapshot, examples, executed notebooks and independent product checks |
| `museum/` | Public exhibits; comparison data never feed the scientific solvers |

## Citation and permission

The archival DOI [10.5281/zenodo.20663419](https://doi.org/10.5281/zenodo.20663419)
identifies the recorded archive; it is not a claim that the current research
is complete.

[LICENSE.md](LICENSE.md) reserves commercial rights. The separate
[academic evaluation permission](ACADEMIC_USE.md) permits noncommercial
research, verification, review and teaching without an individual request.
Third-party assets retain their own licenses. This is not an open-source
license. Contributions and critiques follow [CONTRIBUTING.md](CONTRIBUTING.md).

<details>
<summary>Historical checkpoint compatibility</summary>

The v18.73 rolling checkpoint recorded corrected-Rayleigh descent of the
376-variable system, complete-child reconstruction, eta admissibility and
persistence at residual `0.777030406838571`. It is a historical result, not the
current frontier. The former README and its detailed chronology remain in Git
history. Frozen predictions and their hashes are preserved.

</details>
