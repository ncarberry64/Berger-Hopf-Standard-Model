# Does the excitation settle into a self-sustaining cycle?

[System](BHSM_SYSTEM.md) · [Previous cycle test](BHSM_CYCLE_TEST.md) · [Joint results](../artifacts/systems/recurrence.json) · [History and restarts](../artifacts/systems/recurrence_history.json) · [Continue](BHSM_CONTINUE.md#continue-with-recurrence)

**Follow-up.** The [charged level study](BHSM_LEVEL_EXCHANGE.md) resumes the trip 288 state, follows the level currents through trip 432 and tests the remaining losses against steady and moving alternatives.

**Charge separation emerged and persisted through the end of the calculation. The motion still spent energy on every trip.** The model conserves total angular momentum and comes close to pressure balance on average. Its returning flow and pressure remain out of step with the excitation.

The study resumes the matched release at `ebdfa5af`. Trips 37–288 continue the same state, with no added power or assigned final rhythm. The model represents Norman P. Carberry’s proposed spacetime flow by returning optical paths. It assumes one flexible layer, quarter reflection, a winding-five charged column and its reflected partner, radial order ten, angular degree seven and four tensor modes. The net charge of the pair is always zero. Separation here means that one region retains a positive excess and the other its compensation. Identifying this with an individual electron requires a further physical derivation.

![In the resumed calculation the lower edge of the charge band crosses zero. The momentum and pressure tests stay away from zero, and mixing continues through trip 288.](../artifacts/systems/recurrence.png)

## What changed during the continuation?

| Trip | Lowest sampled charge contrast | Weight of lowest positive level in the starting block | Twice-per-trip momentum amplitude | Shear mismatch at that frequency | Energy transferred to mixing |
|---:|---:|---:|---:|---:|---:|
| 37 | −0.1566 | 17.73% | 7.519 | 0.605 | 0.02670 |
| 60 | 0.0008 | 28.82% | 6.953 | 0.955 | 0.02269 |
| 144 | 0.4875 | 53.85% | 4.106 | 1.533 | 0.00485 |
| 192 | 0.6370 | 59.74% | 3.612 | 1.230 | 0.00277 |
| 288 | 0.6200 | 64.96% | 2.760 | 0.912 | 0.00299 |

All values use the optical model’s units. Each trip covers a full flight of length $2\pi$. The angular amplitude uses all seven spatial components of momentum density. The pressure column measures failure of the required relation between two shear loads.

**Charge.** The last sampled reversal of half-region charge was in trip 59. Its centroid stayed on one side at every sampled time from trip 45 onward. The margin on trip 60 was small. For the later 144 trips an [estimate between samples](recurrence_levels.md#check-between-samples-without-assuming-a-smooth-looking-curve) puts the contrast above 0.434. The estimate uses numerical quadrature. It does not certify the exact onset or infinite persistence.

**Angular momentum.** The largest discrepancy in the two total angular inventories is $2.31\times10^{-14}$ or less. Those inventories are imposed at formation and conserved by the equations. How angular momentum is distributed is a separate result. A nonzero mean spatial source remains. The [mean response formula](organize_flow.md#a-mean-response-with-no-assumption-of-capture) assigns it a leading geometric contribution of $-1.0826\times10^{-4}$ over the last 36 trips, before finite-window corrections. The measured probe or a single momentum component can miss other moving components.

**Pressure.** The mean of the four pressure and stiffness terms over the last 36 trips leaves a residual of **0.0566%** of the norm of the mean applied load. Finite-window endpoint motion and the returning rays account for residual terms in the [pressure balance law](recurrence_pressure.md). A small average can coexist with a push at the wrong phase. The degree-two shear load fails the [required relation](cycle_shear.md) at both frequencies two and four on every measured trip. The two diagonal strains and their contributing ray moments also fail to return to the state needed for a one-trip repeat of that pressure. Static balance of the entire parent and pointwise pressure balance outside the four modes remain open.

**Energy.** Across 252 new trips the charge and electromagnetic sector gave the parent a net 2.16836 units, counting strain interaction energy with that sector. Ordered angular motion transferred 2.12520 to mixing and shear transferred 0.01839. The remaining 0.02477 increased stored environmental energy. The parent returned net energy on 97 trips. Over just the final 36, mixing took 0.10893 while the excitation supplied a net 0.05528. Previously stored environmental energy supplied the other 0.05365. The full motion cannot have closed during that interval. This comparison follows the [earlier work convention](cycle_beat.md#remove-the-initial-impact). It gives no mechanism by which the mixed energy returns.

## Work backward from what could persist

A closed unpowered return must satisfy all the following conditions together.

1. **Keep the charge separated.** The [charge calculation](recurrence_charge.md) shows why the angular measurements alone cannot establish this. Two columns with the same seven momentum readings can have opposite half-region charges. A separate [overlap bound](recurrence_levels.md#a-sign-test-valid-in-the-full-retained-space) shows that more than 62.402% in the unpaired upper level guarantees positive contrast at that instant. The trajectory exceeded that threshold at all 55 endpoints from 234 through 288. No such weight was prescribed.
2. **Remove the costly momentum oscillation.** The [finite-loss theorem](cycle_drag.md) forces the bounded twice-per-trip source to fade if total mixing is finite. Its leading component fell from 5.434 at trip 37 to 0.703 at trip 288. The norm of the whole component at this frequency was still 2.760. A very small leading reading alone would not settle this question.
3. **Check the shape of any replacement rhythm.** The earlier angular study permits a four-per-trip component with a fixed ratio of its first two spatial coefficients. The reverse triangle inequality bounds the discrepancy below by $\big||J_{4,2}|-(17\sqrt6/534)|J_{4,1}|\big|$. It remained above 0.132 on every one of the last 144 trips. The [Maxwell calculation](recurrence_maxwell.md) explains why the free matter term cannot supply that pattern by itself. Its bare current also has zero direct projection at the matching free transverse resonances. Motion of the charged state, the angular fields and strain contribute to the observed Maxwell changes.
4. **Find an accessible charged state.** In the [seven initially occupied levels](recurrence_levels.md), exact algebra excludes simultaneous occupation of two levels of the same energy sign in a lossless free angular comparison. The remaining pairs can have separated charge and nonzero mean angular source. The interacting motion continues to occupy multiple levels of each sign. Up to 2.80% of the norm moved into other levels of the starting block, and the other block has small but nonzero weight. The free comparison alone cannot classify the full motion.

These tests leave room for a different asymptotic state, including a steady differential. They show no self-sustaining cycle in the measured history. Neither a waveform nor a lifetime is extrapolated from the last few trips.

## How robust is the result?

At return 144 two separate comparisons changed the relative phase of the unpaired column by $+0.05$ and $-0.05$ radians while keeping the rest of the parent history. The impulses changed the energy by −0.000255 and +0.000272 respectively. Both retained charge contrast and continued losing ordered energy over the next eight trips. Their estimated between-sample contrast floors were 0.427 and 0.441. These are local sensitivity checks. They do not establish return to an attractor.

The [continued integration](../src/bhsm/systems/recurrence_live.py) restored the complete saved state and the previous outgoing trace. The work check now subtracts the restored starting values of both work integrals. No force law changed. The existing grid has 192 intervals per trip. Reintegrating trips 142–144 and 286–288 with the incoming spline sampled at 384 intervals and tenfold tighter integration changed recorded extrema or means of charge contrast by less than 0.00176. Angular source coefficient changes were below $8.1\times10^{-8}$. These comparisons cover local time resolution only. They do not bound accumulated or spatial truncation errors. The maximum measured norm error was below $1.1\times10^{-9}$. Individual flight work and energy errors were below $3.1\times10^{-10}$.

## Continue from trip 288

The [history](../artifacts/systems/recurrence_history.json) includes restarts at trips 144 and 288. With `src` on the Python path and the repository as the working directory, the following advances the next trip.

```python
import json
from pathlib import Path
from bhsm.systems.organize_flow import environment
from bhsm.systems.recurrence_live import advance

root = Path("artifacts/systems")
electron = json.loads((root / "electron.json").read_bytes())
state = json.loads((root / "recurrence_history.json").read_bytes())["late"]["restart"]
rows, next_state = advance(environment(electron, 5, 7, 10), state, 1, detail=True)
```

Use `python scripts/bhsm_recurrence.py --check` for the joint analysis and history digest, and `python scripts/plot_bhsm_recurrence.py --check` for the figure. The slower `python scripts/bhsm_recurrence_history.py --check` reproduces the continuation, refinement windows and phase comparisons directly from trip 36. It is unnecessary for advancing the saved state.
