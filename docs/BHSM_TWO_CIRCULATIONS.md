# Can both circulation regions sustain themselves on one moving hypersphere?

**Norman P. Carberry's Berger–Hopf Standard Model · 31 December 2026 · Continuation from `97edf50f`**

**Both circulations survive the measured interval with their phases free. The weak feedback helps the pattern persist, but does not restore it.** The combined charged current decreases slightly, even as the pressure of the flow through the two narrow regions increases. A larger surrounding region gains directed flow. Finding support nearby and returning that support to the two cores are different physical requirements.

[Calculation record](../artifacts/systems/two_circulations.json) · [Reproduce and continue](BHSM_CONTINUE.md#continue-with-both-circulation-regions) · [Earlier result](BHSM_SIXTH_BALANCE.md)

## Which physical question the calculation answers

In Norman's picture, a pattern can persist while the material passing through it changes. This test lets the charged excitation, electromagnetic field, geometry and passing energy respond together. There is one spatial surface with two regions, one global change in volume and one set of energy and angular momentum equations. The clocks of the normal observers need not agree locally. Compare common slices at equal increments of volume-averaged normal proper time. Keep the scale and its momentum free.

The calculation starts with an occupied winding-five pair and three disturbances. Their approximate optical frequencies are $+1,-3,-1$. They have independent amplitudes and phases on the same active angular axis. A disturbance on a second axis, arbitrary incoming radiation and the formation of the pair from initially overlapping columns are separate problems. No external source or phase reset is applied after the preparation.

Increase the primary spectral order from 16 to 24. Raise the induced geometry and matter orders from 24 and 30 to 30 and 38, respectively, and the optical quadrature from $50^2\times72$ to $62^2\times104$. The common latitude quadrature remains at 112 nodes. The [finite releases](finite_regions.md) use smaller grids for the nonlinear ray terms.

## What counts as recovery

- **Retention** requires that the two regions keep their separate signed occupations and the direction of their currents. This happens in the weak tests.
- **Restoration** requires that the perturbation stop moving the organized state farther from its own moving reference. The combined current deficit grows and the shape contrasts increase.
- **Indefinite persistence** would require a bounded organization on the full coupled equations. The projected equations exclude a nonzero trajectory confined forever to the tested weak range. A bounded state at a larger amplitude or with a different organization remains an open question.


## Two moving regions on the same slice

Track the upper and lower latitude regions by their own fractions of instantaneous proper volume, each just under 10% of the surface. Repeat with twice the latitude widths. The regions can exchange matter and the boundaries can move. Normalize the local scale by $a=(V/V_0)^{1/3}$ when comparing the shape. An overall expansion by itself cannot make the pattern look washed out in this measurement.

The [charged calculation](two_cap_charge.md) compares successive means over $2\pi$ of common normal time. For strengths one sixteenth of reference and phases $(0.4,-0.7,1)$ radians, the stationary combined current is $0.91485591$ in the inherited units. At order 24 the changes are

| Contribution to the combined current | Change |
|---|---:|
| Quadratic response | $-2.68119\times10^{-9}$ |
| Fourth degree | $+8.49948\times10^{-11}$ |
| Sixth degree | $-2.61923\times10^{-12}$ |
| **Total** | **$-2.59881\times10^{-9}$** |

Nonlinear terms offset **3.07% of the leading decline**, compared with 3.04% at primary order 16. The actual decline amounts to 2.84 parts per billion of the stationary sum. The high and low regions contribute $-1.922\times10^{-9}$ and $-0.677\times10^{-9}$ respectively. The two signed occupations remain opposite. The total signed charge on the whole hypersphere is a separate check.

For **every nonzero mixture** up to one sixteenth of each reference strength, including unequal amplitudes and independent phases, the computed high and combined current deficits increase. The higher degrees oppose the quadratic decline but offset less than one fifth of it. The lower region can gain current when the disturbance near $-3$ acts alone. The two widths agree on these conclusions. They apply to the calculated expansion through degree six.

### Where the response appears

At order 24 the [passing radiation](passing_regions.md) supplies more axial pressure to the narrow pair, up $9.0870\times10^{-7}$ in scaled units. Its directed flow in those regions falls by $7.1905\times10^{-7}$. The adjacent bands gain $8.8687\times10^{-7}$, so the wider pair gains directed flow. These are fourth-degree measurements of integrated angular moments. We cannot infer which rays crossed the boundary or how much work returned to the charged currents by subtracting these different observables. The distinction makes the location and direction of the response important.

The [direct finite releases](finite_regions.md) give the same signs for each charged current and for the narrow and wider sums of directed flow. Over two optical circuits the relative phase advances by 0.006435 radians in the finest release. Halving the time step changes the combined current loss from 2.648 to 2.607 in units of $10^{-9}$. The latter lies within 0.30% of the magnitude from the sixth-degree expansion. The low region's small individual change in passing flow is especially sensitive to the optical representation.

## Can the disturbances settle into a bounded motion?

Two different calculations answer parts of this question.

1. **Let the three mode amplitudes change under their own nonlinear feedback.** For the autonomous [projected equations](region_norm.md) through degree five, $\tfrac12 d\|b\|^2/dt>10^{-4}\|b\|^2$ in optical time for every nonzero state with $|b_i|\le a_i^{\rm ref}/5$. This survives independent 1% variations of the tested rate coefficients at both resolutions. No phase relation is assumed. A nonzero solution must leave the box, even if it is allowed to rotate as a whole. This norm measures disturbances. Its growth does not imply creation of energy or disappearance of a circulation.
2. **Follow the fields on the history that decays into the past.** Starting at or below one sixty-fourth of reference, the [squared contrasts](resolution_windows.md) in charge density, electromagnetic fields and spatial strain each increase by more than 0.19% at every adjacent comparison over 195 equal intervals. The high and combined current deficits also grow. These are polynomial integrals from one origin. The independent finite evolution covers only two intervals.

A larger excitation near $-3$ alone has a zero instantaneous radial derivative near 0.431 of its reference in the projected equations. It drives the other modes at that point. At half strength the order-24 expansion reverses the earlier signs of two contrast changes and gives a negative mean for a squared strain. This unphysical control prevents treating that turnover as evidence for a stable state.

## What the higher resolution settles

We solved all 55 independent sixth-degree mean products again using the new fifth-degree history and matching linear and nonlinear optical grids. For the [conservation comparison](sixth_balance.md) the first row uses sums of absolute contributions at the reference ratios, with the largest result among energy and the two rotations. The maximum population error instead runs over the individual products.

| Check | Primary 16 | Primary 24 |
|---|---:|---:|
| Largest weighted relative energy or rotation residual | $5.46\times10^{-10}$ | $4.42\times10^{-10}$ |
| Largest relative population residual | $1.64\times10^{-8}$ | $3.58\times10^{-8}$ |
| Scale dipole magnitude at the zero-phase $1/64$ launch, before conjugation | $3.35\times10^{-16}$ | $2.30\times10^{-18}$ |
| Last radial comparison, geometry functions | 23 to 24 | 29 to 30 |
| Weighted change in local scale and shear coefficients | 3.60%, 3.68% | 2.29%, 2.33% |
| Residual of the dropped rows relative to the direct field drive | 21.18% | 19.84% |

The [mean](../artifacts/systems/sixth_mean62_24.json), [dipole](../artifacts/systems/sixth_dipole_24.json) and [radial](../artifacts/systems/sixth_radial_24.json) tests probe different equations. The local shape still changes appreciably. The direct releases also retain measurable constraint defects. The agreement in direction between methods supports a weak-response interpretation. It supplies no continuum error bar on a change as small as the measured current loss.

## Does an initially overlapping pair have enough support?

The [two earlier preparations](joint_allowance.md) describe formation. The free release above starts with both circulations already present. Under the inherited collisionless law, the two initial overlaps have invariant inventory at least 229.869401 through the tested cubic perturbations. At the most favorable passing energy and the same moving volume fractions, the [two narrow regions together](passing_regions.md#what-the-initial-overlap-could-pay-for) permit at most 229.868971. The more permissive preparation would still require at least 0.00351 additional scaled passing energy from somewhere on this surface. The occupied state's own inventory, 229.841202, fits. These conditions leave other distributions of pressure, other initial data and exchanges among fields open.

## Next discriminating test

Close the finite initial energy, both rotations and both charged populations simultaneously, retaining the common scale momentum. Match the optical grids, then vary each discretization separately. Measure the exchange of tangential momentum across the two moving boundaries and through the added bands, including the reaction on the other fields. A genuine return would bring organized current back into both regions while keeping the combined occupation, fields and deformation bounded as the phases drift. Relax the one-axis restriction before drawing a general conclusion about the full moving hypersphere.

[Restart instructions](BHSM_CONTINUE.md#continue-with-both-circulation-regions) · [Dependency check](../scripts/bhsm_region_audit.py) · [Numerical record](../artifacts/systems/two_circulations.json)
