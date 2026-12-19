# What changes together when carbon sheets slide?

**Norman P. Carberry’s Berger–Hopf Standard Model · 15 December 2026 · from `e65d04a1`**

[Whole system](BHSM_SYSTEM.md) · [Saved materials study](BHSM_MATERIALS.md) · [Calculation record](../artifacts/systems/gap_flow.json) · [Replay](BHSM_CONTINUE.md#continue-with-gap-flow-current-and-pressure)

Norman proposes that twisting and offsetting carbon sheets changes the passages through which spacetime flows. Three distinct measurements can test the proposal. **How much charge moves when a gap changes? Which way does a charge circulate? What force pushes back on the sheets?** We can calculate all three for specified sources and boundaries. We can also check whether the known spacetime response has the magnitude needed to account for the magnetism.

**The ordinary gravitational response is much too small in this calculation.** For a particular polarized source the [weak metric contribution](gap_metric.md) is bounded by about $1.88\times10^{-48}$ Bohr magnetons per eV of electrostatic field energy. The [magnetic bilayer measurement](https://arxiv.org/pdf/2006.08053#page=2) is on the scale of several Bohr magnetons per repeating cell. This directs attention back to the charged state and ordinary orbital motion. Any separate BHSM mechanism would need its own derived coupling and observable. This work makes no adjustment to the action.

## Follow the geometry forward

1. **Two changing gaps set the electric field.** We reused both candidate ripple shapes from the [carbon reconstruction](graphene_registry.md). The middle sheet can transmit the electrostatic influence of one gap into the other, screen it partly or screen it completely. Screening refers to how the field penetrates. It does not specify whether an electron crosses.
2. **The field gives a force and a charge.** Changing the stack changes its capacitance. The same solution gives the charge delivered by a gate, the attractive pressure, the shear and the torque. Moving charge during a slide does not by itself explain sustained current after motion stops.
3. **Polarized momentum gives a direction.** In the [previous BHSM source](geometry_sources.md), spin and a density gradient supply a transverse momentum even when the initial spatial charge current vanishes. In a flat local comparison that momentum produces a shift of inertial frames proportional to the electric displacement turned through a right angle about the spin axis. The geometry of a gap alone cannot pick the spin direction.
4. **The shifted geometry acts on charge and on the electric field.** The [charged path calculation](gap_orbit.md) gives separate contributions from the shift and the magnetic flux it induces. Differentiating the same orbital energy gives circulating current, magnetic moment and the force on opening the gap. A specified test path makes this calculation possible. Its existence and occupation in carbon remain to be derived.

The comparisons below differ in which quantities are held fixed. They test the same equations under different conditions. Their outputs cannot be added to produce a total material moment or pressure.

## A direct relationship between current and pressure

Imagine two sheets with a repeating excess and deficit of charge, with the stripes offset. Allow charge to follow the normal observers. The [two-plane solution](gap_counterflow.md) gives an outward electric pressure proportional to the cosine of the offset phase and equal opposite currents proportional to its sine. The first is largest at alignment. The second is largest a quarter period away. The force trying to slide the sheets back determines the current in this control. A separate derivative gives the work of the metric shift itself.

This example has a useful trap. The two actual currents would by themselves create an average magnetic field inside the gap. The shift of the same electric field gives an equal and opposite contribution. **The mean cancels while a local source repeats twice per charge period.** Holding the charges fixed in the laboratory instead removes the moving-charge contribution. A mean measurement and a local field map can therefore lead to quite different conclusions. The example uses a prescribed, stationary striped charge distribution. Free advection in a general two-dimensional pattern need not conserve that distribution.

## What changes in the three-sheet example?

Take a fixed 0.1 V bias, a 1° twist and the transmitting limit of the [boundary problem](gap_stack.md). Translate one outer sheet by one carbon bond. The table gives the calculated change from aligned outer sheets. Both surfaces are imposed, each model uses its own mean opening and the middle sheet carries no imposed net charge. These numbers are **conditional comparisons**, without a fitted material coefficient.

| Change after the slide | Saved shape with harmonics 1 and 3 | Saved shape with harmonics 1 and 4 |
|---|---:|---:|
| Charge on the upper electrode, nC/m² | −12.21 | −31.09 |
| Opening pressure, Pa | +2.62 | +6.66 |
| Electric energy in lateral fields, J/m² | $+1.35\times10^{-11}$ | $+4.46\times10^{-11}$ |

Both examples remain attractive, with less attraction after sliding. The lateral field energy increases even as electrode charge decreases. Under perfect screening the averaged offset changes vanish. With partial screening the effect depends on which spatial frequencies the middle layer transmits. The [fifth-order check](gap_stack.md#independent-checks-and-limits) changes each of the leading charging estimates by less than 1% at the displayed settings. It provides no error guarantee for an actual sample.

The same calculation connects the pinned magnetic contribution to the electric torque. At fixed shape, changing the wave number of the pattern differentiates the energy stored in lateral fields. This gives a magnetic test without assigning the size of an electron from the size of a gap. The torque relation excludes strain, changing occupancy and other material forces. It cannot convert an unseparated laboratory torque into the magnetic moment.

## Use hindsight to design the next test

**Prepare one stable branch.** Keep temperature, carrier filling, twist and magnetic history controlled. Measure both interface maps, screening, the charge supplied at the contacts, the local magnetic field and the restoring forces. Record the actual offset after relaxation. Compare a slow forward slide with its reverse. At a first-order switch stop applying reversible derivatives. [Experiments on four sheets](https://www.nature.com/articles/s41565-026-02306-x) show why history matters.

**Separate circulation from charging.** On a reversible branch compare the change of charge with the voltage derivative of force and the change of moment with the magnetic-field derivative of force. Repeat with the middle sheet clamped and free. A [two-coordinate test](gap_reciprocity.md) can rule out a description with only one responding gap. A nonzero magnetic effect on a stationary closed path is distinct from charge delivered to a terminal.

**Use the signs before fitting a strength.** At the middle plane, reversing the bias or interchanging the two ripple maps reverses the leading shift circulation but preserves the induced magnetic flux in the pinned model. Reversing the source polarization flips both. Sampling every center equally cancels the first-order orbital correction. A macroscopic moment requires a calculation of occupied states and their weights. Ordinary magnetism, screening and changing domains must be evaluated on the same branch.

**Check the scale against independent observations.** The [experimental comparison](gap_observations.md) gives a reversible pressure response in one device and a magnetic energy-window test in another. A gap of 2.5 meV gives an equivalent equilibrium current change of 96.85 nA on the specified Chern branch. A difference between this estimate and an indirect magnetic linecut remains unresolved. No joint pressure, current and moment observation has been inferred by combining samples.

[Continue with the detached electron and its environment](BHSM_KNOT_COUPLING.md). The next study uses the charged spinor and the material constraints above, including a test of how the surrounding field would have to follow the knot.

## What remains to derive

The calculation uses the existing local Einstein–Maxwell comparison for the phrase “spacetime flow.” It does not identify a measured interlayer distance with a metric compression. In particular the shift is transverse, controlled by momentum and the observer convention. If the intended flow is an additional electromagnetic surface degree of freedom, its equation, normalization, stress and coupling to charged matter are still needed.

The next calculation is to solve for a **single occupied carbon state** that supplies polarized charge, direct current, screening, mechanical supports and the corresponding momentum. Feed those quantities back into the field equations once, vary both interfaces, and test the resulting current, magnetic texture and pressure against a reserved displacement. The older knots, this test orbit and the earlier compact geometry are separate comparisons. The identity of the physical electron, its stability and the 18 formal requirements remain open.
