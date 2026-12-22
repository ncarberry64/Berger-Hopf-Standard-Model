# How the particle and its environment change each other

[Whole system](BHSM_SYSTEM.md) · [Formation and current](BHSM_STATE.md) · [Calculation record](../artifacts/systems/coupled.json) · [Replay](BHSM_CONTINUE.md)

**The same particle can drive a field, change the background that gives it mass, and change the geometry through their combined stress.** We have a short, self-consistent numerical solution of those reduced equations. At the endpoint the two boundary forces and their field values recover the particle current and the change of mass algebraically. The changing geometry independently recovers the total energy and the pressure difference.

**The remaining physical question is how the particle loads the parent.** Treating it as a source concentrated exactly at the shared boundary changes the smooth transmission law in the saved parent action. We calculate what that choice would do and show precisely where the original smooth law disagrees. The choice, the gravitational approximation and the units remain conditional.

## The feedback in one calculation

Starting at `aad0a86e`, keep the saved family weights, local formation rule, occupation difference, responding scalar, starting size and elapsed proper time. Prepare one particle and one reference deficit per charged family. Allow the spatial lengths to evolve. The previous history supplied the geometry throughout. The new trajectory shares its starting size and clock interval only. No long continuation, observational input or change to a historical prediction is required.

```mermaid
flowchart LR
    S["Particle and reference deficit"] -->|"current"| W["Field at the shared boundary"]
    W -->|"outgoing waves"| P["Both sides of the parent"]
    P -->|"return field"| W
    W -->|"changes motion"| S
    S -->|"scalar source"| H["Shared mass background"]
    H -->|"mass"| S
    H <-->|"neutral response"| W
    P --> G["Combined stress and gravity"]
    H --> G
    S --> G
    G -->|"size and shape"| P
    G -->|"clock and spatial energy"| S
```

The two sides receive waves with equal energy by reflection. Each step of the calculation includes how the field changes the state that drives it. The geometry has two lengths because a current along one direction produces different pressures along and across that direction. The gravitational calculation includes field energy once. A separate local Maxwell comparison tests what changes if the field has independent local dynamics.

### Main result over the saved interval

The [retarded parent calculation](retarded_caps.md) starts with empty caps and no arriving wave. A cap here is one side of the parent enclosure. The source is switched on at local formation. All entries are in **dimensionless comparison units**. The smallness of a particular entry has no calibrated physical significance.

| Quantity | Result | Meaning |
|---|---:|---|
| Proper duration | $1.47684717\times10^{-4}$ | Same interior interval in each run |
| Energy delivered to both caps | $2.16124191\times10^{-5}$ | Agrees with the integrated normal field flux |
| Work on the cap fields from the changing geometry and coefficient | $-1.01980206\times10^{-9}$ | Included when converting transfer into stored energy |
| Final stored energy on both sides together | $2.16113993\times10^{-5}$ | Half in each cap |
| Final electric current | $-5.41061427$ | Structural charge units for the three occupation changes |
| Fractional change of the shared mass scale | $-2.69963114\times10^{-14}$ | All three masses respond to one evolving background |
| Integrated axial pressure minus one transverse pressure | $-2.13600511\times10^{-5}$ | The source for departure from a round slice |
| Logarithm of axial length divided by transverse length | $-3.24775880\times10^{-14}$ | Starts at zero and evolves freely |

Checking energy alone would miss a directional error. The [gravity test](axis_gravity.md) evolves both lengths and checks the constraint without resetting it to zero. The [stress calculation](round_stress.md) shows why enforcing exact roundness requires an additional compensating stress for this polarized source.

## Magnetic structure, electric energy and radiation

Norman describes magnetic structure as a spacetime fold or ripple, with electric fields carrying its radiant energy. We applied Maxwell's equations to distinguish three things that can happen in that picture.

| Test | What happens |
|---|---|
| A magnetic field initially along the same axis as the circulating current | The field builds electric energy. In the [local calculation](coupled.md), magnetic conversion supplies $7.9930\times10^{-9}$ and matter supplies $3.4263\times10^{-9}$ in the electromagnetic direction. Geometry supplies $-3.6374\times10^{-13}$. The aligned electric and magnetic fields have zero spatial Poynting flux. |
| A magnetic field with two spatial curls | The [independent Maxwell solution](hopf_radiation.md) has a nonzero spatial energy flux through a tube. The energy can return on the closed slice. This configuration needs an additional spatial mode and produces nonuniform stress. |
| A current launching an outgoing parent wave | An electric field and a field gradient into the parent appear together. The normal flux is nonzero while the intrinsic angular magnetic component initially vanishes. This is transfer into the parent depth, distinct from energy traveling across the local tube. |

These are distinct preparations. Summing their energies would count incompatible field solutions together. The tests give measurable conditions on a proposed fold mechanism. They do not yet derive the electromagnetic field tensor from the spacetime geometry. In particular an electric field can store energy without energy leaving a region.

## Two enclosures, two balances

The [parent median](parent_enclosure.md) covers the whole spatial universe of the intrinsic model. Its area changes even when it has zero normal speed. The intrinsic matter loses energy into both parent caps. Forces on their shared trace account for exactly that transfer.

Inside the spatial universe we follow a separate tube at fixed proper distance from a Hopf circle. This gives a local balance even when the material spreads uniformly. An expanding geometry moves the tube relative to that material. For the parent run the tube loses $4.37614138\times10^{-4}$ by this motion, supplies $5.40264919\times10^{-6}$ to the two caps, and receives $-1.91069163\times10^{-4}$ of metric work. The material outside the tube receives the first amount and supplies the rest of the parent transfer. Electric charge from each particle cancels its reference deficit. The rotating shared background balances the weak charge. The normal pressure acts across both faces even with zero intrinsic energy flow along the normal.

This tube is a measuring surface. The homogeneous preparation cannot locate a particular particle's material wall. A physical envelope needs spatial structure and a rule for following it. The total energy account uses the tube, its exterior and the cap fields, each once.

## Working back from what happened

1. The [two neutral forces](retarded_caps.md#working-backward) recover the current from their sum. The weighted difference $3D_3-D_Y$ together with the potential difference $w-b$ also determines the mass change when the two potentials separate. Using only the electromagnetic combination would erase this second reading.
2. Under the common kinetic weights and no incident wave, exactly $15/16$ of the **initial parent power** lies along the shared electromagnetic direction and $1/16$ in the orthogonal neutral direction. This ratio follows from the source ratio $1:3$ and the kinetic weights $6:10$. It applies only to this preparation. It is not a measured branching fraction.
3. The two gravitational rates and accelerations recover the energy and pressure difference. The largest absolute disagreement in these four inverse checks is below $3\times10^{-27}$ for the main run, using unrounded internal values and the assumed constants. The inverse becomes ill-conditioned as the two potentials coincide.
4. Replacing the responding parent coefficient by a constant leaves the initial field and power unchanged. Final power changes from about $0.143560$ to $0.143660$. Matching the initial response alone cannot select the law.
5. In the empty local Maxwell comparison the potential starts quadratically in elapsed time. The [empty parent response](parent_launch.md) starts linearly. The [geometry also distinguishes them](retarded_caps.md#an-early-test-that-separates-the-two-geometries). The first change of shape scales with the fourth power of time in the empty local comparison and the third power for the retarded parent. No finite scalar normalization changes those powers. An incoming field can change the onset, so a physical formation history matters.

## What remains to establish a physical BHSM solution

The [distribution follow-up](BHSM_DISTRIBUTION.md) evaluates the volume-source possibility and finds a separate condition at the poles. The concentrated-source calculation here is retained as a comparison.

The [smooth parent law](../theory/ae3_reciprocal_join_localization_enclosure.md) cancels opposing normal gauge and metric variations. In the tested shared-trace model the extra intrinsic variation is nonzero already at formation. A smooth unsourced join and an uncompensated concentrated source cannot both apply there. The [saved transverse calculation](../theory/ae3_c2_photon_symbol_audit.md) also gives a positive value on the reference Maxwell shell. Attaching an independent surface Maxwell term would [change the retained action](../theory/ae3_c2_gauge_mismatch_resolution.md).

The highest priority is to **derive the spatial distribution or boundary variation of the same particle's current and stress together**. Test the resulting normal fluxes against this calculation. A smooth distributed source would require its own profile and would change the wave calculation. A concentrated source requires gauge and metric transmission conditions from the same variation. Initial cap data must also come from formation. Either route has to explain the electromagnetic normalization and the relation between geometric folds and field strength.

Then vary the parent metric, fiber and material profile beyond the projected radius and shape, and use an angularly resolved state to locate the particle envelope and evolve the stress of spatial radiation. The controls here do not select a physical vacuum, clock, gravitational constant, dressed particle or full parent solution. All [18 formal requirements](../artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json) keep their previous status.
