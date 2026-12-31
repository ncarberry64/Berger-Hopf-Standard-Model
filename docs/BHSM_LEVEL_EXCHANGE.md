# How can the charged levels stop driving losses?

[System](BHSM_SYSTEM.md) · [Previous recurrence study](BHSM_RECURRENCE.md) · [Analysis](../artifacts/systems/level_exchange.json) · [Trip 432 restart](../artifacts/systems/level_exchange_history.json) · [Continue](BHSM_CONTINUE.md#continue-with-level-exchange)

**Follow-up.** The [moving-level study](BHSM_MOVING_LEVELS.md) continues to trip 864, derives a condition for the mean differential to persist and tests the recovery of periodic states.

**Changing the timing alone cannot remove the remaining losses at the measured interaction strengths.** The parent is moving weight toward the lowest positive level. The same interactions that feed it keep producing pressure and angular oscillations. The charge remains separated throughout the continuation. A lasting lossless return has yet to appear.

The calculation resumes Norman P. Carberry’s BHSM optical model at `2f6c975d`, using the stored trip 288 state and its full incoming history. It adds trips 289–432 without a new launch, chosen final state or external power. One trip is a flight of length $2\pi$ in optical time. The model uses winding five, radial order ten, seven angular components, four strain modes, a material layer of inertia $1/48$ and quarter reflection. A charged column and its reflected partner have zero total charge. Separation measures an excess in one half and its compensation in the other. No conversion to a physical electron or material has been established.

![The lowest positive level gains population while charge stays separated. The actual loss rises and falls. A positive lower bound remains for periodic replay after changing the phases.](../artifacts/systems/level_exchange.png)

## Follow the energy forward

The two largest transfers to +6.5 came from +8.5 and +10.5. The +10.5 level was itself replenished, largely from +12.5. The [population currents](exchange_price.md) show that the angular field of the reflecting flow accounted for 0.07341 of the net 0.07503 increase in +6.5 weight. The total weight at positive free energies stayed near 84.91%. Most of the change was a rearrangement **within** the positive levels.

| Trip | Weight at +6.5 | Lowest sampled charge contrast | Angular amplitude at twice the flight frequency | Shear mismatch there | Actual loss |
|---:|---:|---:|---:|---:|---:|
| 288, previous endpoint | 64.96% | 0.6200 | 2.760 | 0.912 | 0.00299 |
| 324 | 67.13% | 0.6293 | 2.816 | 0.847 | 0.00302 |
| 360 | 68.36% | 0.6151 | 3.104 | 0.641 | 0.00451 |
| 396 | 70.64% | 0.6346 | 2.860 | 0.626 | 0.00428 |
| 432 | 72.46% | 0.6763 | 2.321 | 0.821 | 0.00251 |

There is no monotone decay in these readings. For example, near the middle of the window the shear mismatch fell while the angular oscillation grew.

## Check all three balances

**Charge separation.** Every new endpoint cleared the [62.402% sufficient overlap threshold](recurrence_levels.md#a-sign-test-valid-in-the-full-retained-space). The lowest sampled contrast was 0.6090. The estimate allowing motion between samples stayed above 0.5535 using the previous interpolation test. It relies on numerical quadrature. Future sign protection requires a continuing bound on the actual state.

**Angular momentum.** The maximum error in the two conserved inventories was below $5.4\times10^{-14}$. The leading component of the mean spatial source was 8.1554, and its leading geometric contribution from the mean response law was $-1.1381\times10^{-4}$ before endpoint terms. Conservation alone leaves the spatial currents free to oscillate.

**Pressure.** The residual of the four mean pressure and stiffness terms was **0.0115%** of the mean load norm over all 144 trips and **0.112%** over the final 36. Endpoint motion and the rays enter the [exact balance](recurrence_pressure.md). Neither shear relation reached zero, and the diagonal return distance remained above 0.00664. The small mean residual gives no pointwise pressure balance or derivation of the parent’s material rest stress.

**Energy ledger.** The charged and electromagnetic sector gave the parent a net 0.567742 optical units including the strain interaction in that sector. Energy flowed back on 54 trips. Angular mixing took 0.527860, shear mixing took 0.006601 and stored environmental energy rose by 0.033282. Live energy fell from 9.850992 to 9.316532. The recorded loss was positive on every trip.

## Work backward from a lossless solution

1. **Which interactions must change?** Repeating each measured waveform separately gives a combined periodic cost of 0.534932, close to the actual 0.534460 across this window. The two- and four-per-trip components account for 88.2% of that periodic sum. At their respective frequencies (+8.5,+6.5) and (+10.5,+6.5) were the largest individual terms on all 144 trips. The [phase bound](exchange_price.md#can-the-phases-cancel-everything) leaves at least 26% of each periodic cost even with independent phases at fixed coherent magnitudes and bounded corrections. More substantial changes in the levels or feedback are necessary.
2. **Must the losses vanish?** For a global closed continuation under the stated finite-model hypotheses, the [energy barrier](exchange_budget.md) bounds cumulative mixing. The [sliding-window proof](exchange_limit.md) then forces the costs of all seven angular resonances and both [shear mismatches](exchange_shear.md) to tend to zero. This permits a slowly drifting state. It supplies neither a rate nor a guarantee that charge stays separated as the losses disappear.
3. **Could a moving state pass the tests?** In the [free comparison](exchange_support.md) no support of five through eleven levels works in the first 21-level block. Of larger supports, 85,303 still pass necessary counts only. Among the original seven levels, holding the trip 288 sign split for comparison, only three opposite-sign pairs fit the energy test. The closest pair (+6.5,−7.5) fails the frequency-14 angular test. This leaves **(+6.5,−9.5)** and **(+6.5,−11.5)** as two-level comparisons with separated charge and a mean angular source. Their free beats at 16 and 18 lie above the last retained angular resonance. **Both lose exact compatibility at finer angular resolution**, as checked below. Interactions can create additional frequencies and populate other levels.
4. **Could it simply become steady?** The [stationary calculation](exchange_steady.md) finds one solution per free index in the specified stationary class. All have nonzero mean angular source, positive contrast and balanced retained pressure modes. Only the 21 negative branches are below the remaining energy. Any accessible steady column of this type would need **less than 0.0442%** weight at positive free energies. If the present sign split persists, continued motion is essential. The calculation does not show attraction to any branch.

## Check whether the two apparent exits survive finer resolution

Keep the same radial column and the trip 288 sign weights. Increase only the angular degree in the periodic response calculation. For a pair $(i,j)$ at its gap $n$, project $2\sqrt{p_+(1-p_+)}(S_{ij})$ onto the [permitted angular source space](cycle_source.md). The residual norm gives the smallest change of the raw angular coefficient needed to pass that test. A separate contact calculation measures the energy cost. The phase of a single product changes neither norm.

| Pair with +6.5 | Frequency | First angular degree detecting loss | Distance at degree 9 | Work per trip at degree 9 |
|---|---:|---:|---:|---:|
| −7.5 | 14 | 7 | 0.00000766 | $1.81\times10^{-15}$ |
| −9.5 | 16 | 8 | 0.00037138 | $3.01\times10^{-12}$ |
| −11.5 | 18 | 9 | 0.00060833 | $5.45\times10^{-12}$ |

These small nonzero costs come from the linear response to the **bare** pair. Above the cutoff the full angular source space is allowed and the associated cost is exactly zero. At degree nine all three sources miss the permitted space. Electromagnetic corrections or other products could change the result. This comparison neither replays the nonlinear release at a higher degree nor establishes a continuum limit.

## Continue from trip 432

Use the saved `restart` including its preceding trace. No older trajectory or stationary branch is needed. With `src` on the Python path and the repository as the working directory, the next trip with the same measurements is

```python
import json
from pathlib import Path
from bhsm.systems import exchange_levels as ex

folder = Path("artifacts/systems")
electron = json.loads((folder / "electron.json").read_bytes())
state = json.loads((folder / "level_exchange_history.json").read_bytes())["restart"]
layer = ex.environment(electron, 5, 7, 10)
rows, next_state, transfers = ex.block(ex.Reader(layer), ex.Levels(layer), state, 1)
```

Two independent continuations produced identical archives. On trips 430–432, bisecting the 192 time intervals of the incoming spline and integrating with tenfold tighter tolerance changed the recorded contrast statistics by at most 0.00126, coherent products by less than $2\times10^{-9}$ and contact loss by less than $1.2\times10^{-9}$. The maximum accumulated population discrepancy was below $3.1\times10^{-8}$. These local checks do not bound long-time error or spatial truncation. The angular cutoff is especially relevant to the two proposed comparisons.

Run `python scripts/bhsm_level_exchange.py --check` for the history digest and analysis, and `python scripts/plot_bhsm_level_exchange.py --check` for the figure. The separate `python scripts/bhsm_level_exchange_history.py --check` reproduces just the 144 new trips and refinement window from the previous restart. The stored results use a single OpenBLAS thread.
