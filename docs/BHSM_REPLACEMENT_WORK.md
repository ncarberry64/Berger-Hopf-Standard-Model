# Does replacement restore a displaced geometry?

[Carberry's physical picture](BHSM_WORKING_CONTEXT.md) · [Earlier path test](BHSM_MOVING_ASSOCIATION.md) · [Equations and checks](replacement_balance.md) · [Passing stress](replacement_optical.md) · [Moving region](replacement_cut.md) · [Work data](../artifacts/systems/replacement_work.json) · [Reproduce](BHSM_CONTINUE.md#continue-with-replacement-work)

**The paths that originally crossed the charge zero take energy out of the spatial bend in each of three growing disturbances. The rest of the response more than replaces that energy.** The present reciprocal equations admit a prepared steady pattern with turnover. They do not make that pattern recover from these small disturbances. A different bounded nonlinear motion remains possible.

## Which part of the surface responds?

Norman P. Carberry proposes stretched and condensed Aether as the two aspects of one interaction. The seed has no independent clock. The calculation follows the signed charged profiles, electromagnetic excitation, optical population and the responsive geometry of the same hypersphere. The continuous surface can change shape and the charged distribution can change with it. There is no external drive, imposed return phase or separate wall at the charge zero.

Use the existing closed smooth winding-five solution, with its mass parameter, signed pair and optical history left unchanged. The original crossing group consists of paths whose background orbits cross the zero of signed density in the stationary past. The rest stay on one side or the other in that limit. Both groups respond to the full field. The optical tags are a proxy for replacement. The geometrical gaps of the pure-energy seed have yet to be identified in these variables.

The [earlier stationary calculation](association_rest.md) established that the crossing group supplies all optical pressure normal to the charge zero there. Pressure at a location does not determine the work integrated over a deformation. A path can exert pressure elsewhere on the surface even if it never crossed that particular location in the background.

## Work on the first spatial bend

The following entries give work on the transverse trace-free shear $Q$ over one reference circuit $T=2\pi$. Positive supplies the bend. Negative takes energy out of it. The entries multiply the square of the initial dominant charged coefficient in that mode. All are dimensionless, in the existing optical convention. The near $+1,-3,-1$ labels distinguish temporal frequencies of the same first spatial harmonic. Each row uses a separate excitation of just that mode. The first two columns together are the passing contribution.

| Frequency | Originally crossing | Originally on one side | Charged pair | Maxwell field | Net on shear |
|---|---:|---:|---:|---:|---:|
| $+1$ | −1.111775e−4 | +7.360123e−5 | +3.765523e−5 | −5.348825e−10 | **+7.847264e−8** |
| $-3$ | −2.919220e−1 | +2.937639e−1 | −1.706360e−3 | +6.718077e−7 | **+1.362871e−4** |
| $-1$ | −3.120030e−4 | +3.626499e−3 | −3.257922e−3 | +7.707013e−7 | **+5.734465e−5** |

The totals use unrounded values at order 28. Near $+1$ all passing paths combined take energy out of the bend. The charged pair supplies slightly more than they take. Near $-1$ and $-3$ the direction of the main exchange reverses. The paths originally on one side of the zero supply enough to exceed the withdrawal by the crossing and charged groups. The small direct Maxwell contribution is included throughout. Changing or removing electromagnetism would also change the coupled solution.

The [tagged shear integration](../scripts/bhsm_replacement_shear.py) varies $Q$ alone in the work pairing, keeping all fields in the driven brightness. At fixed covector the shear derivative pairs the brightness response with $-Q(v,v)^*/2$. Its direct quadratic term uses the full fixed-covector mean minus the part assigned to the lapse derivative, $\bar h[-Q(v,v)/2]$. The instantaneous reference disk must also include its [transported label correction](association_exchange.md). The edge term cancels when recombining groups. Across orders 16, 20, 24 and 28 the independent shear calculation reproduces the full passing shear projection to within $1.1\times10^{-12}$. The individual divisions depend on this tagging convention.

## Where the work goes

Apply the same test to all metric coordinates, including spatial scale, relative lapse and shift. This is the canonical work balance for the oscillating first harmonic. It is a second view of the preceding calculation. **Do not add the two tables.**

| Frequency | All passing | Charged pair | Maxwell field | Net on full metric | Single-mode amplitude change per circuit |
|---|---:|---:|---:|---:|---:|
| $+1$ | −1.088826907e−4 | +1.089159233e−4 | +3.226106e−9 | +3.645876e−8 | +0.13555% |
| $-3$ | +6.132766122e−3 | −6.129979599e−3 | +1.298711e−6 | +4.085234e−6 | +0.10202% |
| $-1$ | +1.428190433e−2 | −1.428071895e−2 | +2.017460e−6 | +3.202847e−6 | +0.71101% |

Each single-mode net agrees with the independently computed change of gravitational kinetic plus potential energy. The charged and Maxwell equations contain an additional mutual transfer that cancels in their sum. The sum of all signed canonical perturbation energies, including passing energy and interaction terms, vanishes to numerical accuracy. The energy feeding the deformation is already in the modeled system. The work signs belong to the specified fields and optical slicing. They are neither local energy densities nor absolute energy measurements of a seed.

The [driven mean](../artifacts/systems/replacement_mean.json) supplies a further check. Stationary stresses act on the second-order mean change of geometry. At order 20 near $+1$, adding that contribution changes the optical, charged and Maxwell work per circuit to $-1.08210786\times10^{-4}$, $+1.08244138\times10^{-4}$ and $+3.10597\times10^{-9}$. Near $-1$ they become $+0.01343913$, $-0.01343802$ and $+2.09586\times10^{-6}$. The changes cancel in the net to within $4\times10^{-15}$ per circuit. The earlier nonlinear equations near $-3$ fail independent tests, so only first-harmonic work is reported for that mode.

## Why a falling energy reading can mislead

For a mixture the signed geometric energy is indefinite. Over one circuit some phases give negative work even with no imposed phase relation. Consequently a decrease of this quantity alone could be mistaken for restoration. Instead follow the magnitude of the geometric distortion and the signed proper charge disturbance, measured against the stationary background with the same spatial volume element.

At order 28, over **every nonzero complex mixture of the three modes on this axis**, the following bounds hold.

- The integrated squared shear increases by at least **0.1893%** between endpoints of one reference circuit.
- An endpoint measurement of integrated squared charge disturbance can fall by as much as 0.1977%.
- Comparing averages over consecutive circuits, the squared shear and squared charge disturbance each increase by at least **0.2041%**. In root-mean-square magnitude this is approximately **0.1020%**.

These are extremal eigenvalue results with the cross terms included. The minimum gain in either circuit average is 0.1972%, 0.2046%, 0.2041% and 0.2041% respectively at cutoffs 16, 20, 24 and 28, rounded down. A separate [continuous averaging bound](replacement_balance.md#removing-a-preferred-averaging-period) shows that both squared readings increase after two successive moving averages of any equal width at least 81 optical time units, with no need to align the windows with returns. The intervals are measurement choices. They impose no timing law on the trajectories.

## Local motion and limits

The moving charge level changes which volume is counted. In the normal frame, near $+1$ the excess-energy sweep into the positive side is about $+1.3692\times10^{-4}$ per squared amplitude per optical time. The change attributable to the whole swept strip, including its changing density, is just $+1.181\times10^{-7}$. The opposite side has the complementary change. Adding the sweep to the closed-surface work would double count an internal transfer. See the [local calculation](replacement_cut.md).

The near $-3$ mode needs a finer grid locally. The discrepancy between directly integrated total density and the curvature constraint is 0.005805 at order 28. In the [refinement](../scripts/bhsm_replacement_refinement.py) it falls to $3.19\times10^{-5}$ at 32 and $8.64\times10^{-8}$ at 36. The normal sweep converges to about $-0.007631$. The whole-metric work remains $+4.085234\times10^{-6}$ at both higher orders. This improves the linear comparison only. The nonlinear momentum and gravity failures recorded previously are unchanged.

## Follow-up on the three-mode interaction

The [nonlinear calculation](BHSM_THREE_MODE.md) follows all three temporal modes together. The formal running branch fails the paired optical positivity check at the orders tested.

## What this settles

There is an internal exchange that opposes growth of the shear through the original crossing population. That is a partial response in these trajectories. The combination still amplifies the disturbance. This refutes guaranteed recovery to the prepared state within the tested small-amplitude dynamics. It does not determine how a physical seed fills its gaps, select the formation history, prove de-encapsulation or exclude a finite-amplitude state. The three growing solutions were deliberately followed to test stability. Their positive single-mode growth rates are inherited from the same equations. The work identifies how those modes are supplied, without providing an independent experimental prediction.

The efficient next step is to search for a common bounded nonlinear motion of the **shear and charge distribution together**. Begin with the resolved near-unit modes. Keep the slow mode in the stability test and control its higher-order residuals before using its nonlinear coefficients. Require balance of work over the motion, bounded positive measures of distortion and recovery or bounded response to an independent displacement. A zero of one fitted growth curve would leave those requirements unanswered.
