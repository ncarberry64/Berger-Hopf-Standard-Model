# Which observations could distinguish BHSM?

**The most useful next test is transfer to another lens.** Can the same rule for how matter affects light predict a new system when its strength cannot be adjusted to that system’s image? The existing images show that a calibrated BHSM response can reproduce structure. The best conventional comparison changes with the target.

This is a reading of results recorded through 15 December 2026. Dates and italic titles identify internal research records where no public report is linked. The original observations were not rescored for this review.

## Can one optical law predict both position and brightness?

**Scored.** Two image regions in the Jackpot lens were tested in the F438W band. Lower \(Q\) means a smaller residual with the shared detector covariance, a fitted nonnegative brightness scale and a background plane. Compare models within a row.

| Target and primary mask | BHSM | Single NFW | NFW mixture | Plummer |
|---|---:|---:|---:|---:|
| Image 8, 79 pixels | 84.2063 | **83.6120** | 85.3287 | 87.9070 |
| Image 11, 30 pixels | 26.5448 | 29.6109 | 29.4982 | **26.1672** |

The same respective winners held on the wider masks. Holding brightness fixed favored BHSM on image 8 in a secondary test. Image 11’s position had already informed calibration. Its new information was brightness and morphology. These are two tests in **one** lens. Both images are now development data, including all mask and brightness variants. See *F438W Forecast Scored* and *Jackpot Second-Source F438W Prediction*, 2 December 2026.

**Retrospective.** In WGD2038, a position calibration reached 0.59 milliarcsecond error, but brightness remained discrepant. Adding gas improved positions and worsened brightness. In a separate resolved-host comparison, the mean squared residual divided by the declared variance was 1.65688 for BHSM and 1.64084 for an elliptical power law. Neither model established stability across source grids. See *BHSM Brightness Closure*, *Gas, Ice and Midpoint Brightness*, *Resolved-Image Prediction Test* and *Source Smoothness and Grid Stability*, 3 December 2026.

**Decision.** Specify the foreground tracer independently. A tracer reconstructed from the fitted optical response can absorb a change in the proposed screening length. Count ordinary matter once. Freeze a shared length or a scaling rule on development lenses. Predict positions and resolved brightness jointly against flexible comparators with matched source and detector freedoms. The [two-band exterior test](systems_gravity.md) additionally needs independently constrained optical-density moments. Image brightness alone does not supply them.

## Does the proposed radio counterpart exist?

For MG0414 the calibrated BHSM position error on withheld features fell from 3.180 to 2.220 milliarcseconds. The elliptical power law reached 1.659 and a multipole comparison 0.445. See *MG0414 Optical Response and Conventional Comparison*, 4 December 2026.

**Inconclusive.** The [corrected GW019A analysis](https://github.com/ncarberry64/Berger-Hopf-Standard-Model/blob/ce2eacca3cb47577789b1ad4e53cd0f2926f78c2/artifacts/lensing/gw019a_20261204/snapshot/gw019a_finechannel_20261204/RESULT.txt) uses positive sky phase for the [AIPS visibility data](https://doi.org/10.48717/f7vn-s471). It supersedes the negative-sign interpretations. Adding counterparts changed loss on held baselines by **+0.04695%** for 300,000 training samples and **−0.02755%** for a nested 600,000. Both resampling ranges include zero. Injection recovery shows sensitivity to the injected model. The sky data establish neither a detection nor a calibrated upper limit. Next, establish feature identity and inject realistic extended sources through both gain and source refits, including rotated control positions.

## Can compact objects be counted or weighed?

**Calibration failed.** In the [100-event photometric pilot](https://github.com/ncarberry64/Berger-Hopf-Standard-Model/blob/40e1d2d7aa3a193c4ba361eec7ed74616ec6a0f8/papers/bhsm_blackhole_tracker_20261021/joint_known_system_20261022/PLAIN_LANGUAGE_RESULT.txt), 89 events failed the simple model screen. Eleven survived it. The two long-duration follow-ups have no mass measurement from this test. The later *Tracker RC7 Result Statement*, reviewed 28 November 2026, records three failed nominal 95% coverage checks on one cadence. Local timescale, impact parameter and profile timescale sets covered 510, 461 and 504 of 512 simulated truths respectively. Diagnose both excessive and insufficient coverage before reporting mass intervals. Preserve failures and unbounded intervals.

**Forecast only.** The [extended-population preprint](../papers/bhsm_extended_population_lensing_20261210/README.md) holds the mean gravitational field fixed in standard general relativity. For a 3.05 pc Gaussian half-light radius, the predicted single-image ensemble scatter is 0.13–1.22%, while internal motion gives only 0.000409% RMS change over ten observer years. Scatter across systems and change within one system are different measurements. The proposed population test needs independent source-size and mass-spectrum constraints.

## Can one source predict both rotation and bending?

**Reserved.** The *Prepared-State Benchmark* of 29 November 2026 records 57 development and 26 reserved galaxies among 83 eligible [SPARC](https://astroweb.case.edu/SPARC/) spirals. Development speed errors, with equal weight per galaxy, were 61.06 km/s for baryons alone, 22.71 for the refitted acceleration relation, 22.10 for population NFW and 22.39 for Burkert. These are comparator scores. Public availability of the catalog does not make the reserve an independent discovery sample.

In seven development galaxies the largest sampled spherical R1 speed correction was 0.01153 km/s. At one stellar scale length, ordinary face-on disk bending was 23.2–40.7% below the spherical calculation. The two quantities have different units. The geometry check explains why a spherical approximation needs validation before assigning an optical residual to a new interaction. See *First Real-Source Check of the Retained R1 Response* and *Disk Geometry versus Spherical Averaging on the Seven Spiral Controls*, 29 November 2026.

Verify the original split and subsequent access history before any reserve use. Freeze the disk model, shared velocity law, nuisance bounds, admission criteria and competing fits first. Retain every failed prediction. Test bending independently with the same metric and a separate imaging sample.

## Does the large-scale geometry agree across sightlines?

**Unresolved.** The 28 November 2026 *Radius Estimates Against Independent Lensing Distances* did not distinguish radii of approximately 24, 25 and 33.15 Gpc or exclude flat or open geometry. In the six-lens *Full Hindsight Recall* comparison the R1-to-flat density-score ratio changed from 2.579 to 0.761 after allowing equal scale freedom. These ratios are sensitive to calibration. The [cosmology record](https://github.com/ncarberry64/Manuscript-Generation/blob/3427c5297fac71faa501685bd38e5d420619c761/docs/CLAIM_STATUS.md) reports opposite changes in the supernova statistic on Pantheon and DES. One fitted amplitude leaves a temporal degree of freedom. Constrain it independently before testing a common sky pattern. A curvature measurement alone cannot date or establish a global release.

## Before opening another target

Record the model revision, physical quantity, independent system, training exclusions, permitted calibration, primary score, uncertainty model, minimum effect and failure rule. Save the forecast and its input hashes first. Report the original result alongside every sensitivity test. If the target informed a later revision, use another system to evaluate that revision.
