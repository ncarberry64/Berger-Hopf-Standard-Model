# When does the buildup become a particle?

[Whole system](BHSM_SYSTEM.md) · [Continue](BHSM_CONTINUE.md#continue-with-dynamic-equilibrium) · [Previous study](BHSM_MOVING_LEVELS.md) · [Numerical results](../artifacts/systems/equilibrium.json) · [Working states](../artifacts/systems/equilibrium_history.json)

**Interpretation update.** The charge contrast below measures a [solid torus](sm_surface_flux.md). It does not establish charge inside a spherical envelope. The [next study](BHSM_SM_SURFACE.md) reuses trip 1152 and tests angular localization, the pressure response and emergence of charge ratios.

**Seed + local spacetime + hypersphere surface dynamics = particle.** In Norman P. Carberry's BHSM formulation, encapsulation occurs when these contributions reach a self-maintaining dynamic equilibrium. The earlier engagement, separation and redistribution are stages of buildup. At equilibrium the spacetime passing around and through the seed can keep changing, as water continually moves through the skin of a stable surface.

**The model develops a persistent charge pattern and a much steadier differential when viewed over many trips. We cannot yet assign a formation time to a stable electron.** The missing measurement is whether the combined system holds and restores the size and shape of the local envelope as the flow renews it. The four recorded pressure components measure directional deformation. They would miss a uniform pressure acting directly on the surface.

## Work backward from equilibrium

| Contribution | Role in the proposed particle | What this calculation can test |
|---|---|---|
| Seed | Pure-energy electromagnetic geometry redirects flow around its features and through its gaps. Its intrinsic twist can persist. | The excitation and winding are supplied at launch. Their emergence is outside this calculation. |
| Local spacetime | A localized differential carries angular momentum. The direction of the relation manifests as charge. The rounded envelope can outlast the spacetime passing through it. | Separation within a neutral pair, angular inventory, movement and changes of the differential. A separate moving boundary around the child is missing. |
| Hypersphere surface dynamics | Forward motion of time maintains environmental pressure in the proposal. The surface accepts, redirects and returns energy. | Transport, storage, directional pressure and delayed feedback in a finite closed parent. The pressure associated with forward time and its response to a change of radius remain to be derived. |

One mathematical test is first entry into a **persistent, restoring range** for the combined observables. At a specified observation scale, remove changes of position and common phase. Let $A$ contain the allowed sizes, shapes, charge contrast, angular patterns and support states. Write $O$ for these observations and $\Phi_t$ for evolution of the full state including its history. Then define

$$
 \mathcal K=\{Y:\ O(\Phi_sY)\in A\text{ for every }s\ge0\},\qquad
 t_*=\inf\{t\ge0:\ \Phi_tY_0\in\mathcal K_{\rm stable}\}.
$$

Membership in $\mathcal K_{\rm stable}$ also requires that sufficiently small admissible disturbances preserve or restore the allowed organization. The measurement should include any [support carried between contacts](BHSM_CARRIED_SUPPORT.md). A finite attainment requires that the infimum be reached. The local energy, momentum and pressure accounts must close with the incoming and outgoing fluxes. This criterion permits ongoing motion. The allowed range must follow from physical responses. No observation window or tolerance here sets a physical event date.

The [hypersphere calculation](equilibrium_surface.md) gives a concrete test of the radial part. In a regular constant-tension comparison, the outward pressure difference must equal the curvature load. When the radius increases slightly, that difference must fall faster than the load does. Higher angular ripples are suppressed by the surface resistance. The actual radial feedback and complete moving response have yet to be obtained.

## Look back at the buildup

A trip is one optical return of length $2\pi$. The analysis reuses all saved trips through 864 from checkpoint `aed88391` and advances only the new interval. The [onset tests](equilibrium_origin.md) distinguish observed sign changes from sufficient bounds.

| Trip | What the saved motion supports |
|---|---|
| Launch | The incident flow matches initially. Its derivative immediately breaks the match. |
| 4 | First net return of energy from the parent. Returns recur throughout buildup. |
| 60–75 | The first whole trip in the run of positive charge contrast lies in this range, conditional on the stored samples. The last observed reversal is on 59. The allowance between samples supports the sign from 75. |
| 291 | A population estimate starts holding continuously through 864. It explains simultaneous separation and relative motion. Earlier isolated passes failed later. |
| 864 | The stored flow energy is too small for its own moments. Preserve the original and compare three reconstructed continuations. |
| 865–1152 | In all four continuations charge stays separated and the mean differential persists. In the finer reconstruction the last two 144-trip means of the differential differ by 0.41% of its overall mean magnitude. |

![Charge, mixing and signed energy exchange before and after reconstruction.](../artifacts/systems/equilibrium.png)

The [scale comparison](equilibrium_surface.md) includes every starting trip for nine window lengths. The largest consecutive change in the mean differential falls from nearly 100% at one trip to 1.26% at 36 trips. The largest mean directional pressure imbalance at 36 trips is 0.157%. There is still slow drift. Time averaging and spatial roundness are separate tests.

## What needs to settle?

* **Charge and motion.** Keeping the +6.5 share at or above 62.5% suffices in this optical energy range. The [new rate bound](equilibrium_balance.md) puts the finer continuation above 81.8% between measured samples under the stated assumptions, with 83.77% at the end. Protection must continue for over 0.10 additional trip under those bounds. This threshold does not define encapsulation.
* **Exchange.** The parent returns energy on 135 of the 288 new trips. Angular inventories close to within $10^{-12}$. The last 144 trips mix more energy than the previous 144. No time of vanishing net work at the local skin can be inferred from this parent balance.
* **Exact global balance.** In the [closed, partially transmitting equations](equilibrium_limit.md) the ideal matched release approaches the set of lossless motions. It cannot enter exact zero mixing at any finite time. This leaves room for a locally stable particle during continuing redistribution.
* **Restoration.** [Four finite disturbances](equilibrium_balance.md#disturb-the-release-keeping-total-energy-fixed) preserve the sign of charge. Some differences shrink and others persist. A separate [linear stability calculation](equilibrium_stability.md) finds a growing perturbation for each of three prepared repeating motions. Stability of a range of moving patterns on the actual release remains open.

The immediate research question is whether a slightly expanded or compressed **local** surface produces the restoring normal force while preserving electric contact, charge and the surrounding differential. Derive that force from seed constraints and the incoming and outgoing parent flow. Then test the same law on both signs of displacement. A fit of pressure at one radius cannot answer it.

## Resume from the tested history

The [history comparison](equilibrium_memory.md) explains the 0.000678 optical energy shortfall, the use of the recorded trace and the choice to preserve energy and angular inventories. Use `fine` for the working continuation. It is a numerical reconstruction. Keep `reference` for the original behavior, `matched` for the coarser comparison and `trace` for the effect of allowing the reconstructed energy to change. The four disturbances end at trip 1008 and are comparison records only.

From the repository root with `src` on the Python path, the following advances the next trip when needed.

```python
import json
from pathlib import Path
from bhsm.systems.equilibrium_live import History, Levels, Reader, advance, environment

folder = Path("artifacts/systems")
e = json.loads((folder / "electron.json").read_bytes())
record = json.loads((folder / "equilibrium_history.json").read_bytes())
state = record["cases"]["fine"]["restart"]
layer = environment(e, 5, 7, 10)
memory = History(layer, state["model"]["cells"])
row, new = advance(Reader(layer), Levels(layer), memory, state)
assert new["turns"] == 1153
```

Carry the representation correction separately in every energy account. Do not rescale the transparent field again. The optical model uses winding five, degree seven, radial order ten, four directional strains, a reflected pair and a single responding layer with quarter reflection. The comparisons refine time only. They do not vary the assumed particle content, the angular truncation or the independent charge distributions.

To verify the analysis without replaying trajectories, run `python scripts/bhsm_equilibrium.py --check` and `python scripts/plot_bhsm_equilibrium.py --check`. The [history generator](../scripts/bhsm_equilibrium_history.py) is for optional independent reproduction from 864. The [analysis](../scripts/bhsm_equilibrium.py) verifies input hashes and separates the numerical findings from physical identification. No physical lifetime, electron charge or mass is predicted.
