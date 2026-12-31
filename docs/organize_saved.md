# What the archived flow already shows

For the [self-organization test](BHSM_SELF_ORGANIZATION.md), we can ask whether the flow repeats even if its shape differs from the earlier circulating solution. The [trace reader](../src/bhsm/systems/organize_saved.py) uses the saved samples only. It ignores both overlap with that solution and the budget needed to reach it.

The leading angular source moment $J_1$ measures one component of the pair and field momentum. The signed differential $D$ measures how differently two fixed probes sample the surrounding flow. Both depend on the model's angular sector. Neither identifies a particle, its spin or its electric charge.

## Last complete return in each record

| Saved launch | Returns | Mean $J_1$ | $J_1$ reversals | Mean $D$ | RMS about mean $D$ | RMS change in $D$ | $D$ reversals |
|---|---:|---:|---:|---:|---:|---:|---:|
| Fixed shape, neutral | 4 | 2.531 | 4 | 0.0000419 | 0.0007711 | 0.0005662 | 4 |
| Fixed shape, bare mode | 8 | 11.067 | 0 | 0.0000502 | 0.0000878 | 0.0001003 | 4 |
| Deforming, neutral | 2 | 2.434 | 4 | 0.0000064 | 0.0003756 | 0.0003824 | 4 |
| Deforming, joint preparation | 2 | 2.417 | 4 | −0.0000183 | 0.0003078 | 0.0003015 | 4 |
| Deforming, perturbed circulation | 8 | 11.063 | 0 | 0.0000669 | 0.0000169 | 0.0000201 | 0 |

The bare mode keeps a nearly constant angular source, yet the surrounding reading still reverses four times in the last return. After fixed-shape neutral release, the charge contrast averages 0.524 in the final return and reverses eight times. A positive average can conceal large exchanges.

Each return covers 64 saved intervals. Means and root mean squares use trapezoidal weights. Change compares successive returns at equal phase, so even a reversing waveform could repeat exactly. Reversals count adjacent samples with strictly opposite signs. The grid can miss crossings. These short histories leave longer periods, phase drift and other flow components unresolved.

## Which assumptions survive the comparison?

In the [fixed-shape calculation](BHSM_OPPOSING_CURRENT.md), neutral release starts with local overlap in the chosen $n=5$ sector and mirrored incident populations. The reference level supplies only a common phase rotation in the evolution, which cancels from these quadratic observables. The bare mode already starts concentrated.

The [deforming calculation](BHSM_FLOW_PREPARATION.md) subtracts the stress of the chosen circulating state even for neutral release. The joint launch also optimizes initial overlap curvature and the perturbed launch starts near that state. Removing the overlap score from the analysis leaves these choices in the equations and initial data. The final control tests persistence under one disturbance. Formation from an unprepared launch remains a separate question.
