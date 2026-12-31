# How can motion sustain the differential as mixing fades?

[System](BHSM_SYSTEM.md) · [Previous level study](BHSM_LEVEL_EXCHANGE.md) · [Measured motion](../artifacts/systems/motion_history.json) · [Analysis and moving candidates](../artifacts/systems/moving_levels.json) · [Continue](BHSM_CONTINUE.md#continue-with-moving-levels)

**Update.** The [equilibrium study](BHSM_EQUILIBRIUM.md) found that the ray energy saved at 864 is below the minimum for its recorded moments. It compares the unaltered restart with a [reconstruction](equilibrium_memory.md) and supplies a new working state at trip 1152.

**The returning flow concentrates the positive part of the excitation near its lowest level. Motion relative to the negative levels continues.** Over the new 432 trips the strongest costly oscillations weakened and charge stayed separated. The mean geometric differential persisted. This provides a conditional mechanism in Norman P. Carberry’s BHSM optical model. The original release has yet to reach a lossless cycle.

Two calculations answer different questions. The first follows the unaltered history at `c7843c4f` from trip 432 to 864. The second solves for possible repeating states and checks them with the forward equations. None of those solutions entered the continuing trajectory.

![The lowest positive population builds up while the mean loss per block falls. The mean differential stays nonzero and the last few trips lose more energy again.](../artifacts/systems/moving_levels.png)

## Follow the unforced release

The model keeps winding five, a normalized column and its reflected partner, two angular inventories, a moving layer with quarter reflection, radial order ten, seven angular components and four strain modes. Each trip spans $2\pi$ in optical time. Energy signs label the free basis. They are distinct from the two regions of excess and compensating electric charge. The pair is neutral overall.

| Trips | Final weight at +6.5 | Mean charge contrast | Mean loss per trip | Magnitude of mean differential |
|---|---:|---:|---:|---:|
| 433–576 | 78.30% | 0.8391 | 0.003346 | 0.00012263 |
| 577–720 | 81.55% | 0.8506 | 0.001517 | 0.00012563 |
| 721–864 | 82.12% | 0.8525 | 0.000872 | 0.00012901 |

**What moved?** Positive weight across both blocks changed from 84.9104% to 84.9072%. Inside that group, +8.5 and +10.5 fed +6.5. Its share rose from 72.46% to 82.12%. Negative weight shifted toward deeper levels. The [interaction calculation](motion_path.md) shows that the positive levels drove much less costly interference in the last block. Their contribution by themselves fell by 78%. The negative levels still beat against one another. Every trip lost some energy, and the mean over the last 36 rose to 0.001051.

**What persisted?** The mean field is the sum of the two angular fields after subtracting the uniform-inventory contribution. It is measured from the moving state. Its [reconstruction](motion_mean.md) from source and endpoint terms agreed over these 432 trips to $5.62\times10^{-10}$ in norm. Mean charge contrast was 0.8474, with a sampled minimum of 0.5560 and an estimate above 0.5005 allowing for motion between samples. The two angular inventories held within $9.3\times10^{-14}$.

**Where did the energy go?** The charged and electromagnetic sector supplied a net 1.013370 optical units to the parent, with the strain interaction counted in that sector. The parent returned net energy on 176 trips. Angular mixing took 0.816660 and shear mixing 0.009153. The remaining 0.187556 increased stored environmental energy. Live energy fell from 9.316532 to 8.490719. The net mismatch in the four mean pressure and stiffness terms was 0.00276% of the mean load norm. The two shear conditions and diagonal return still failed on individual trips. Average balance in four modes does not settle local material support.

## Work backward from vanishing losses

The [finite-budget argument](exchange_limit.md) already forces the angular and shear costs to vanish on sliding windows of a global closed solution under its stated bounds. The new result separates this loss of costly motion from the persistence of other motion.

1. **Keep weight on +6.5.** At least 62.5% there at each sufficiently late time would protect charge separation. The energy budget also forces some negative weight. The [rotation estimate](motion_speed.md) shows that their relative motion must continue even after removing the common phase. The speed in the space of distinct charged states would remain above 1.21 in these units. It exceeded 6.07 on the new sampled grid.
2. **Keep a mean differential.** Even a long-run mean +6.5 weight of 62.5% suffices for positive mean charge contrast and a nonzero mean differential. The [field calculation](motion_mean.md) supplies another sufficient condition using only a mean charge contrast above 0.714. The moving response includes the electromagnetic field, pressure and the transparent flow.
3. **Identify what could end that protection.** In the [energy inequality](motion_path.md#what-falling-energy-can-protect), further losses favor concentration at +6.5, while moving farther down the negative spectrum or changing the sign split can spend that margin. At trip 864 the energy bound alone with the measured negative distribution gives 63.97% at +6.5. The direct between-sample estimate stayed above 71.62% throughout this continuation. No bound yet keeps the distribution in that range forever.

## Can the motion repeat?

The product of +6.5 and −9.5 holds its timing most closely across the 432 trips. The angular forces, pressure and electromagnetic terms nearly compensate in its [phase evolution](motion_path.md#relative-phase-without-choosing-a-clock). Its residual phase drift was −0.77 radians versus −16.43 and +8.84 for the neighboring pairs.

A separate [nonlinear calculation](motion_resonance.md) found a candidate with 16 oscillations per flight, 79.56% total positive weight and charge contrast above 0.802. Reconstructing the skies and evolving one trip [independently](motion_return.md) returned the column within $2.1\times10^{-13}$ after its common phase at the finest tested grid. But the candidate fails the extra angular equations at degrees eight and nine. At degree nine we found different candidates at 20 and 22 oscillations with only 12.51% and 7.92% positive weight. Their main mean field component has the opposite sign. None has been shown to attract the observed release.

**Recovery has an energy restriction.** A small disturbance can leave the starting energy, charge separation and angular inventories intact while producing new mixing. With no fresh power the remaining live energy then falls below that of the original periodic orbit. The [equal-energy test](motion_return.md#a-restriction-on-recovery-even-at-fixed-initial-energy) rules out attraction of a full neighborhood to a single moving orbit in the stated energy topology. Restoring charge and a differential at a different energy remains possible.

## Numerical limits and restart

Two independent continuations from 432 produced identical archives. Over trips 862–864, bisecting the incoming spline intervals and tightening integration tenfold changed charge statistics by less than 0.000765, the angular contact loss by less than $1.1\times10^{-9}$ and the three complex products by at most $1.1\times10^{-9}$. This checks local resolution only.

A separate [history consistency test](motion_memory.md) detected a small growing discrepancy between the angular moments and the outgoing spline. We derived its propagation and tested it at three resolutions. Changing to the reconstructed first-sky data in a one-trip control changed mixing by about **1.7%**. This is a sensitivity measurement. The accumulated integration error and the spatial cutoff remain open. The results concern a finite optical representation of BHSM, without physical identification of the electron or a proof of long-term stability.

The [archive](../artifacts/systems/motion_history.json) preserves the unmodified trip 864 state with its preceding trace. With `src` on the Python path, the reference continuation for one trip is

```python
import json
from pathlib import Path
from bhsm.systems import motion_live as motion

folder = Path("artifacts/systems")
electron = json.loads((folder / "electron.json").read_bytes())
state = json.loads((folder / "motion_history.json").read_bytes())["restart"]
levels = motion.Levels(electron)
rows, next_state, transfers = motion.block(motion.el.Reader(levels.layer), levels, state, 1)
```

Run `python scripts/bhsm_moving_levels.py --check` to verify the archived continuation and reproduce the mathematical analysis, periodic returns and short controls. Use `python scripts/plot_bhsm_moving_levels.py --check` for the figure. The separate `python scripts/bhsm_motion_history.py --check` regenerates trips 433–864 from the previous restart. The saved numerical environment uses a single OpenBLAS thread.
