# What can a stack of carbon sheets tell us about the electron?

**Norman P. Carberry’s Berger–Hopf Standard Model · 15 December 2026 · from `f29a0352`**

[Whole system](BHSM_SYSTEM.md) · [Earlier electron calculation](BHSM_KNOT_SPACING.md) · [Carbon derivation and sources](graphene_registry.md) · [Results](../artifacts/systems/materials.json) · [Replay](BHSM_CONTINUE.md#continue-with-the-magnetic-materials-and-stacked-sheets)

Norman suggests offsetting and twisting carbon sheets to change the gaps through which spacetime might be compressed. This gives us three separate controls. **Slide** a layer to change which atoms line up. **Twist** a layer to change the distance over which the alignment repeats. **Load** the stack to change the cost of opening and closing it. The sheets can bend, stretch and rearrange their electrons in response. A proposed underlying flow has to account for all these responses in the same specimen.

[Continue with gap flow, current and pressure](BHSM_GAP_FLOW.md) to test the saved shapes against the vector constraint, electric boundary conditions and a charged path.

## Start with the gaps

In [Li et al.’s reconstructed graphene sheets](https://www.nature.com/articles/s41563-026-02817-x) the local vertical spacing is larger where the two honeycombs line up (AA) than where one sublattice lies above holes in the other sheet (AB). We checked all 20,541 atom rows and recovered the authors’ selected class statistics. A picometre is a trillionth of a metre.

| Scan | Aligned gap, pm | Offset gap, pm | Difference, pm | Layer with larger height contrast |
|---|---:|---:|---:|---|
| Fig. 4, near 1° | 359.83 | 355.07 | +4.76 | Lower |
| S12, 1° | 355.76 | 349.48 | +6.28 | Upper |
| S13, 2.8° | 339.09 | 338.56 | +0.53 | Lower |

Compare regions **within each scan**. The images cover different fields, the heights share reconstruction steps and the absolute spacings differ. The central values challenge a rule in which the two sheets always respond equally and oppositely. They do not give a pressure or a time sequence of motion. Ordinary elasticity can account for a decrease in corrugation at shorter periods. With the nominal angles and a fixed load, one bending model fits each pair of contrasts but misses the central value for a third stacking class. [The size of the miss and the limitations of that test](graphene_registry.md#what-the-change-in-contrast-can-constrain) matter.

## Look through three sheets

With two rigidly twisted layers, a slide moves the pattern past a chosen point. Every possible alignment still occurs over a full repeat. Consequently a response depending only on local alignment has the same average. The observed change with angle has to come from more physics or different sampling.

Now keep the **outer sheets parallel**, twist the middle one and slide just the top sheet. The two interfaces can have exactly the same individual distributions of gap sizes throughout the slide. What changes is **whether a wide region at the first interface meets a wide or narrow region at the second**. The difference survives averaging over many repeats. A perfectly rigid, flat sheet pair has constant vertical separation, so any spatial variation in that separation additionally requires relaxation or an imposed height profile.

Our [sliding calculation](graphene_registry.md#slide-one-outer-sheet) gives a way to distinguish two possible surface patterns that match all three Fig. 4 averages when interpreted as point heights. Both predict the same three assigned heights, yet a slide of one carbon bond gives different root mean square differences between the two local gaps, **2.25 versus 3.62 pm**. A test of the full measured height maps could distinguish them before invoking any magnetic mechanism.

For a second test, suppose the extra magnetic response is proportional to the product of the two local height deviations at each point on a fixed magnetic branch. Compare the change from aligned outer layers at two specified displacements. One pattern predicts a ratio of **1.134**, the other **0.795**. The unknown common proportionality cancels. These numbers belong to the example shapes and response law. Actual measured height maps should replace both examples. A response that is purely the sum of two independent local contributions gives zero change at both offsets under the same assumptions.

## What is already magnetic?

- [Kim et al., Extended Data Fig. 2](https://www.nature.com/articles/s41586-022-04715-z#Fig6) compare two registries in one trilayer at 1.46° and 3 T. Flat-band tunnelling peaks stand out at AAA sites and dispersive Landau levels are easier to see at ABA sites. The outer sheets stay aligned in both locations. Local electronic spectra sense the middle sheet.
- [Mukherjee et al., Extended Data Fig. 2](https://www.nature.com/articles/s41563-025-02252-4#Fig6) report about 40% magnetoresistance at a doped bias versus about 5% near charge neutrality at an in-plane field of 0.5 T in a middle-twisted device. Changing occupancy matters even at the same nominal geometry. Resistance in a field is a transport observable.
- [Tschirhart et al., Fig. 1](https://arxiv.org/pdf/2006.08053#page=2) infer a peak **2–4 Bohr magnetons per repeating cell** in a different, boron-nitride-aligned bilayer near filling three. This exceeds the one-hole spin allowance of one in their band description. An explanation needs orbital magnetization. Opposite field histories produce different magnetic images at the same read field. The geometry alone cannot select which magnetic state was prepared.

Combining these as though they measured height, current and magnetization at the same place would create a spurious law. The data constrain three different pieces. No experiment above measured compression of spacetime. BHSM still has to specify the field carrying the proposed knot, the stress or metric quantity meant by compression and how a change in it produces a conserved electric current and a magnetic moment. Charge density, mechanical strain, conductance and metric curvature have different units and measurement procedures.

## Work back from other magnetic materials

| Observation | What the shared response must reproduce |
|---|---|
| [Titanium on MgO](titanium_spectrum.md) | The signed splitting changes from +48 to −60 MHz when a bond of fixed length turns. The earlier linked-field profile fails the short-bond sign. Adding a freely scaled dipole still overshoots a fourth reading. An ordinary short-range exchange plus dipole does much better. |
| [Oxygen and bridge sites](spin_spacing.md) | The fitted attenuation length changes from 40 to 94 pm. A mixed-site fit gives 64.6 pm. Under a local derivative assumption the two spin states exert forces differing by about 0.30 pN. The host must supply a restoring force and sufficient stiffness. |
| [Cobalt pairs](site_exchange.md) | At 0.72 nm nominal separation the fitted exchange magnitudes differ by a factor of 9.09. A single function of distance fails. |
| [Iron–rhodium](material_strain.md) | The volume jump corresponds to about 0.27% cubic dilation. Pressure and magnetic field shift the transition in opposite directions. Phase coexistence requires a separate treatment from a smooth elastic branch. |
| [DTN under pressure](dtn_response.md) | The saturation field and lattice slopes constrain a combination of anisotropy and exchange to about −31 K/Å along the pressure path. They cannot separate the two. |

These checks constrain the response of the combined electronic state and its surroundings. None measures the diameter, handedness or topology of an individual electron. The [previous profile](knot_spacing.md) remains useful because its explicit transfer to a measured spectrum can fail.

## A common calculation in both directions

Let $x$ contain the two separations, lateral shifts and any other free elastic coordinates. At fixed temperature and carrier number, relax the electronic state on one reversible branch. Let $F(x,b)$ be the resulting free energy per cell including supports and the field coupling once, with applied field variable $b$ in tesla. Set $m=-F_b$. At equilibrium with the prescribed loads included in $F$,

$$
 F_x=0,\quad K=F_{xx}>0,\quad
 K\,\frac{dx_*}{db}=\nabla_x m,\qquad
 \frac{dm_*}{db}-\left.\frac{\partial m}{\partial b}\right|_x
 =(\nabla_xm)^T K^{-1}\nabla_xm\ge0 .
$$

The identities follow by differentiating force balance on the free coordinates. A field-induced change of spacing and a spacing-induced change of moment must agree once the stiffness matrix and support conditions are known. A scalar gap discards bending of the common midpoint and shear. A voltage-controlled device needs the thermodynamic potential appropriate to its charge reservoir. Switching between domains invalidates this differential comparison.

**Next decisive measurement.** In one stack record both local gap maps and the strain, filling, temperature and trained magnetic branch. Move one outer sheet through the three specified offsets and measure the moment and lateral holding force together. Check the reversible force derivative against the moment derivative. Use the measured cross-correlation to predict the last displacement after calibrating only the first change. Repeat after reversing magnetic preparation and repeat on a control bilayer. Compare to ordinary lattice relaxation, tunnelling, exchange and orbital magnetism with the same loading. A reproducible discrepancy would be a target for BHSM. A BHSM explanation requires an independently derived magnitude or symmetry beyond that baseline.

The reference action and formal completion count are unchanged. This study tests proposed transfers from geometry to observables. It leaves the physical particle state and self-consistent response open.
