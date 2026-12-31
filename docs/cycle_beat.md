# Where the twice-per-flight oscillation comes from

[Study](BHSM_CYCLE_TEST.md) · [Energy constraint](cycle_drag.md) · [Calculation](../src/bhsm/systems/cycle_beat.py) · [History](../src/bhsm/systems/preparation_history.py) · [Tests](../tests/test_systems_cycle_test.py)

## A beat between charged levels

In the [radial equations](../src/bhsm/systems/circulation_moving.py) remove the small off-diagonal mass term from the free generator only for the purpose of decomposing the motion. Call the resulting matrix $H_f$. **All evolutions retain the mass term.** Write $c$ for the normalized charged column, $S$ for the first spin matrix in the [angular source](../src/bhsm/systems/opposing_pair.py) and $J_1=2c^\dagger S c+J_{\rm em}$. The latter term is the angular electromagnetic correction involving the transverse potential and Gauss density. It is distinct from the current driving Maxwell's equation.

The independent one-entry block has level $n+3/2$ at winding $n$. For radial index $k\ge1$ the two diagonal entries are $n+3/2,-n-1/2$ and the coupling is $2\sqrt{k(k+n+1)}$. Their eigenvalues are $1/2\pm(2k+n+1)$. The second mass block has the opposite spectrum. Every level is half-integral, so phase differences close over $T=2\pi$. With $\Pi_E$ the spectral projectors, set
$$
 M_2=\sum_{E-F=2}\Pi_E S\Pi_F,\qquad b(c)=2c^\dagger M_2 c .
$$
Under $H_f$ alone the positive second Fourier coefficient of the matter part of $J_1$ is exactly $b(c_{\rm start})$. The formula uses the initial state and the spectrum. It has no fitted frequency or final column. On the [saved family of neutral overlaps](BHSM_SELF_ORGANIZATION.md#what-was-supplied-and-what-was-checked) its prediction for this free comparison is

| Supplied winding | Free coefficient | First saved magnitude | Sixth saved magnitude |
|---:|---:|---:|---:|
| 1 | −1.76777 | 1.76606 | 1.76225 |
| 3 | −3.93382 | 3.92829 | 3.90243 |
| 5 | −6.07302 | 6.06006 | 5.97422 |
| 7 | −8.20185 | 8.17759 | 7.96424 |

The saved magnitudes are discrete coefficients from 64 unique samples per flight. In these histories the two-per-flight term carries at least 99.38% of the sampled variance of $J_1$ within each flight. The agreement suggests the main rhythm is already present in the initial mixture of levels. Natural excitation of that rhythm and indefinite support of it are different questions.

## How much can the response change in a flight?

Let $d_S=\lambda_{\max}(S)-\lambda_{\min}(S)$, and measure the full charged rate relative to free evolution modulo phase,
$$
 r(t)=\|(1-cc^\dagger)(\dot c+iH_f c)\|,\quad
 \bar r=\frac{2}{T}\int_0^T(1-t/T)r(t)\,dt,\quad
 e=\frac1T\int_0^T|J_{\rm em}(t)|dt .
$$
Use local time in each flight. In the interaction picture $e^{iH_ft}c(t)$, the distance between normalized rays $\sqrt{1-|\langle c_1,c_2\rangle|^2}$ is bounded by the accumulated phase-independent speed $\int_0^t r(s)ds$. This follows by integrating the derivative of the rank-one projector in half the trace norm. The change in the expectation of $S$ between two normalized columns is bounded by its spectral spread times this distance, by subtracting the midpoint eigenvalue. Unitary transport preserves both spread and distance. Integrating twice the expectation bound with the unit-modulus harmonic weight gives
$$
 \boxed{\left|\widehat J_{1,2}-b(c_{\rm start})\right|\le T d_S\bar r+e .}
$$
This bound is exact for the finite normalized equations. Numerical quadrature of its terms is a diagnostic. The calculation uses the actual angular, scalar, transverse and stress forces in $\dot c$.

For any unpowered recurrence the [contact equations](cycle_source.md) force $\widehat J_{1,2}=0$ on every sliding flight. Thus an orbit passing through a column $c$ must reach $T d_S\bar r+e\ge |b(c)|$ in the next flight. At winding five and the original neutral overlap this needs $\bar r\ge0.04161$ if $e=0$. The measured matched launch gives $\bar r=0.00691$ and $e=0.00203$ on its first flight. Over all 36 returns the smallest numerical estimate of $|b|-T d_S\bar r-e$ is 4.664. A future bounded finite-loss trajectory must eventually leave this regime by the [sliding estimate](cycle_drag.md#a-constraint-without-assuming-convergence).

There is also an explicit restriction near any reference column $c_0$. The same spread argument applied to two free evolutions bounds $|b(c)-b(c_0)|$ by $2d_S\sqrt{1-|\langle c,c_0\rangle|^2}$. At given bounds on $\bar r,e$, an exact recurring column must therefore be at least
$$
 \frac{(|b(c_0)|-T d_S\bar r-e)_+}{2d_S}
$$
away in ray distance. This permits reorganization of the matter state, a sufficiently large change in its rate, or electromagnetic compensation. It supplies no assumption that any alternative is reached.

## Remove the initial impact

The earlier rigid population starts with a stationary layer. In the new comparison let $L=-5/\sqrt Z$, $\nu=1/6$, $I=1/48$, $s=L/(I+\nu)$. Take
$$
 h_1=s u,\qquad v=s e_0,\qquad h_2=-L u/\nu
$$
in the respective mirrored coordinates. This is the unique common rigid rate at the first contact with that inventory. The incoming angular mismatch is exactly zero. All initial shear data vanish. The unchanged pair overlaps locally, with zero initial electric charge density, current and Maxwell fields. The field constraint can already be nonuniform because angular momentum density is nonzero. This control has a slightly lower initial energy, 13.033769 compared with 13.035443. It does not inject work to equalize the two starts.

Use the same raw tensor load, quarter reflection, degree seven and radial order ten. There are 192 steps of recorded history per flight, with adaptive integration in between. For the first four flights the combined change to degree nine, radial order twelve, 384 intervals and tenfold tighter integration changes the reported coefficient magnitude by at most 0.000099, net work by 0.0000073 and first-plane loss by 0.00000060. These comparisons cover four flights. The 36-flight history has maximum balance error below $5.2\times10^{-9}$ for norm, angular inventory, budget and exchange, peak strain 0.000436 and peak nonrigid coordinate speed 0.00381 in the scaled readout. This is a finite numerical experiment.

**Work convention.** The paired charge and Maxwell energy includes $d^TP(X)$ at the instantaneous strain. Its derivative is $-\sigma^T\dot J+\dot d^TP$, as in the [saved work calculation](preparation_dynamics.md#check-energy-and-memory-on-the-way-forward). Sum positive and negative increments of this integrated work at the output times to report received and given amounts. The two gross amounts are sampled lower estimates of the full variations. Their difference gives the net work. Reassigning the interaction energy would change that split. The total loss from organized motion is unchanged. The two cut losses are integrated directly, and the remaining net transfer changes stored environmental energy. The parent and local excitation are accounted for only once.

## Continue the history without replay

The [record](../artifacts/systems/cycle_test.json) includes the state and the previous flight's outgoing angular and tensor traces, shifts and displacements at return 36. Together they determine the next delayed integration. Use the same source files, optical parameters and contact grid. With `src` on the Python import path, in the repository root, this advances one additional flight.

```python
import json
from pathlib import Path
from bhsm.systems.cycle_beat import evolve
from bhsm.systems.organize_flow import environment

def record(key):
    return json.loads(Path("artifacts/systems", key + ".json").read_bytes())

saved = record("cycle_test")["results"]["beat"]["restart"]
layer = environment(record("electron"), 5, 7, 10)
next_state = {}
later = evolve(layer, 1, 192, 3.e-10, resume=saved, save=next_state)
```

The returned turn numbers and cumulative loss are absolute. The reported net work during the continuation starts from its own first sample. Pass `next_state` onward for another segment. The tests compare a split integration with the same two flights advanced together, including the memory arrays. This checkpoint applies only to the newly matched release.
