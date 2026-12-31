# How the parent can organize flow during formation

[Next two-angle test](BHSM_SEED_FLOW.md) · [Whole system](BHSM_SYSTEM.md) · [Previous pressure result](BHSM_FORWARD_PRESSURE.md) · [Results](../artifacts/systems/formation_flow.json) · [Continue](BHSM_CONTINUE.md#continue-with-formation-flow)

**The parent can redirect a disturbance into circulation that pushes a distorted loop back toward its original shape. The saved moving surface supplies only part of the disturbance needed in this example.** The missing part involves motion in both angular directions together. Increasing the pressure uniformly cannot select it.

Norman P. Carberry proposes that a particle consists of a seed, its local spacetime and the dynamics of the hypersphere surface. In this interpretation the flow is continuous, the seed can carry zero mechanical spin, and current, magnetism and gravity are different responses of folded spacetime. We can test a precise part of that proposal. Given two flows with the same starting energy, net motion and pressure, can the paths they take produce different restoring forces and different fields?

![The two pure directions have the strongest average response but reverse sign. A four-component wave retains a positive pressure contribution at the first return. Equal power in all directions cancels the response. The saved contact gives a negative average when its two projections are isolated.](../artifacts/systems/formation_flow.png)

## Work backward from stability

A loop can be squeezed equally from all sides and still buckle. A small bulge needs the redirected paths to come back in a way that pushes it inward. The [previous calculation](forward_tube.md) gave a condition for that response on a reflecting tube. We used it to evaluate what emerges when the parent changes the directions of the paths.

Imagine following the motion around two circles on the hypersphere. Some patterns vary only around one circle. Others wind around both at once. We compared spatial patterns with the same initial strength, including every scalar harmonic of degree three in the reference geometry. Within that class, the decisive distinction is how a pattern changes when both angles advance together.

- **Three variations per common turn.** Sharing the disturbance equally among the four patterns in this group makes paths along the common rotation more prominent. Both first distortions receive a restoring pressure contribution. Reversing the relative orientation changes the shear while preserving these two responses.
- **One variation per common turn.** Sharing the same strength equally within this group gives the opposite pressure contribution, with the same change of total reference energy.
- **All directions equally.** The two effects cancel. A uniform increase in available energy does not tell us which paths the parent favors.

The [calculation of the returning paths](formation_selection.md#rotating-both-angles-together) shows how this can happen with no net change in either signed angular momentum. The flow redistributes energy among paths that carry angular momentum in both senses. This does not assign the electron a spin or a charge.

## Follow the disturbance forward

**First the directions change.** In a uniform radiation model of the parent, an imbalance in how the paths are arranged can initially be invisible to measurements of energy, momentum, pressure and curvature. As the paths move, the imbalance produces directional stress and tidal gravity. Energy flow follows, then a density change. The [coupled gravitational solution](formation_gravity.md) gives two free oscillations. Both the geometry and the rays respond without an externally imposed clock change. The stationary shortfall found earlier still applies to a stationary source. An exactly uniform initial distribution stays uniform.

**Then the existing charged state responds.** The same variation in the local clock relative to spatial distance alters the transport of charge. Across the existing electric field its gradient also changes the magnetic field. Applied to the five saved states, the [initial field derivatives](formation_magnetic.md#three-spatial-patterns-at-equal-normalization) resolve these effects before averaging around the circles. The magnetic change survives even where two contributions to radial electromagnetic pressure cancel. In that component the remaining bulk pressure change comes from the charged matter. Smooth bulk pressure supplies no jump across a purely mathematical cut.

**The returning paths change the force.** The [second-order calculation](formation_selection.md#which-sign-survives-a-return) finds that using just the two pure directions maximizes average support to the weaker side of the loop in this class. That contribution reverses at the first return of the relative clock. Sharing power with the two mixed paths avoids that reversal over a range of weights. The pressure contribution in the four-component example stays positive for every finite time after release, yet becomes arbitrarily weak near later returns. A favorable sign gives no guarantee that it overcomes tension.

These are different calculations with a common input. The gravitational solution is linear in a small disturbance. The electromagnetic calculation measures initial changes on an already occupied state. The pressure test projects the evolving population onto conserved paths, then tests each projected distribution on a stationary tube. A complete formation calculation must evolve all three on the same moving surface, including their reactions on each other.

## Compare with what the parent supplies

The [stored meridian](formation_contact.md) has a symmetry. All longitudes around the second circle are equivalent. A change of speed can affect the first direction, but the contact cannot distinguish where a path is on the second circle. This conserves an angular inventory that the favorable four-component example changes.

We read the actual incoming flow and motion at trip 1431. The [contact projection](formation_selection.md#test-the-source-on-the-saved-moving-layer) finds two nonzero components of the required angular disturbance on the original arm. Both are confined to the first circle. In all five states about **23.65%** of their combined squared overlap is in the three-variation component. The remaining **76.35%** is in the one-variation component. If those two components alone were released, at least one shape direction would fail the mean restoring test. The matched initial launch itself has zero mismatch. These are checks of a single contact, with no claim that the later state was present at formation.

| Test in optical units | Result | Limit |
|---|---|---|
| Gravitational frequency pair | 0.81467 and 2.85242 | Unit radiation sphere with initially specified directions |
| Four-component current and magnetic responses | 9.09029 and 0.012243 | Normalized sine second derivatives on the original occupied state, in distinct units |
| Pure pair and four components at the first return | −1.83933 and +0.40874 | Aligned pressure contribution per unit intensity and squared amplitude |
| Mean of the four-component variation | +4.03056 | Central stationary loop, before the bare stiffness of −2 |
| Two saved contact projections released in isolation | −1.20356 | Average of both directions and both temporal phases at equal overall normalization |

In this study a direction means an angular pattern on the reference sphere. The four-component choice came from searching for a restoring response, so it still needs an independent physical explanation. The pressure and field coefficients carry different units. We did not infer their physical normalization, length scale or ratio from an electron measurement. The fourth angular moment identified in the earlier work remains an independent check on other preparations.

## What would settle the formation question?

The next calculation needs the actual contact between the seed and the moving surface **before** averaging around either circle. Determine whether its geometry and motion exchange the second angular momentum, and where the opposite momentum goes. Measure the power in each angular component, including the lower moments and the correlation between successive contacts. Neither equal power in the four favorable components nor a supply of charge should be inserted by hand.

Then follow the moving layer through the weak parts of the return. Compare its shape, its pressure difference and work, the charge remaining near the seed, and the energy and momentum carried back into the parent. The [resolved torque test](formation_selection.md#a-separate-check-from-torque) can distinguish changes of intensity, circulation and the previously invisible fourth moment in a restricted model. It provides an independent way to check the calculation.

This advances a conditional mechanism for persistence. It leaves open the origin of the directional disturbance, the identification of the optical flow with forward time, the creation of an occupied electron and its long-term stability. No Standard Model parameter or physical prediction has been assigned.

## Reproduction

The [driver](../scripts/bhsm_formation_flow.py) checks the three input files against checkpoint `030d1068`. It reuses the saved five states at trip 1431 with zero additional flights and verifies the [numerical record](../artifacts/systems/formation_flow.json). The [figure](../scripts/plot_bhsm_formation_flow.py) uses that record. Both check repeated generation. See the [restart and verification instructions](BHSM_CONTINUE.md#continue-with-formation-flow).
