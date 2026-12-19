# Where the particle acts on the parent

[System overview](BHSM_SYSTEM.md) · [Earlier feedback calculation](BHSM_COUPLED.md) · [Saved results](../artifacts/systems/distribution.json) · [Reproduce the study](BHSM_CONTINUE.md)

**The current and pressure can be spread through the parent without a concentrated source at the middle boundary.** In the strongest comparison below, one extended state supplies the current, energy and stresses. The field and its normal derivative match across the middle. The pressure on each side is finite and equal there. Power passes from matter into the field throughout the occupied region.

**A physical solution still needs a response at the two poles.** The orbit volume shrinks there faster than the radial force transmitted through the material. With the material held in its existing shape, the calculated addition to radial pressure per physical volume is unbounded. This gives a precise test for the missing reaction. The calculation does not select a new physical action.

The [electron study](BHSM_ELECTRON.md) separates the contribution of a single charged occupation and its deficit, then tests the static and periodic electromagnetic response against the missing pole pressure.

## What changed since `ade9db5b`

The previous test put the entire particle source on the shared boundary. The smooth parent required the two normal contributions to cancel, while the particle required their sum to be nonzero. The [existing intrinsic action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) really does give a surface distribution if its fields see only the value there. Spreading its current by hand leaves the stress inconsistent.

This study follows a different possibility already suggested by the [normal particle mode](BHSM_FOUNDATIONAL_DIRAC_SPIN_GLUE_V14_45.md) and the [enclosure transport](../theory/ae4_current_c2_physical_enclosure_state_integration.md). Treat the observable particle as one projection of an extended state. Vary the same projected energy with respect to fields, geometry and material. That produces a distributed force, unequal directional pressures and a normal reaction together. There is no second copy of the intrinsic particle on the interface. The projection of the shared mass background with the same state is a hypothesis being tested.

We used the saved family data, occupation, scalar rotation, starting size and proper interval. The original trajectories and previous research campaigns were left intact. The middle boundary is the **parent enclosure**. The particle's local tube is still a distinct measuring region within the observed universe.

## Three possibilities tested

| Input to the projection | What works | What prevents a physical identification |
|---|---|---|
| [Historical wall mode](wall_measure.md) on both sides | Normalizes charge and yields a definite spatial current. | The reflected profile has a cusp. Starting from empty fields gives infinite squared acceleration in the kinetic norm. |
| [Same mode after enclosure transport](carried_wall.md) | Applying the existing carrier to the amplitude makes the initial field acceleration finite. | The cusp remains. The transported state leaves the old normal zero mode. A matched companion and unit normalization after restriction are additional choices. |
| [Oriented normal equation](normal_domain.md) with a vanishing half-density at both poles, followed by the same transport | Gives an even profile with no concentrated middle term. Its probability agrees with the material measure before transport on the identity geometry. | This uses a different domain with positive normal energy. Its continuation with the moving material and the omitted normal stress need a joint derivation. |

The third case is useful because two routes give the same density. Solving the squared normal equation gives a sine. Squaring that sine gives exactly the rate at which the existing material label changes. This equality holds on the starting geometry. We explicitly test continuing it by following that label.

## The distribution

Let $x$ be angular depth into either side, from $0$ at the median to $\pi/2$ at a pole. Set

$$
 F=\frac{2x+\sin 2x}{\pi}=2|\sigma|,\qquad
 dP=\frac{15}{8}(1-F^2)^2\,dF .
$$

The two sides together integrate to one. Each side carries half. The factor $1-F^2$ acts on the **amplitude**, so it occurs twice in the density. In the round case the spatial connection force has a further factor $1/\cos x$, normalized by its own integral. The pressure comes from a metric variation, including the change of the normalizing integral. It cannot be inferred by copying the charge density.

| Fraction of distance from median to pole | Cumulative particle probability | Cumulative angular force weight |
|---|---:|---:|
| 1/6 | 56.91% | 54.20% |
| 1/3 | 89.10% | 86.89% |
| 1/2 | 98.70% | 98.07% |
| 2/3 | 99.95% | 99.90% |
| Entire depth | 100% | 100% |

These are conditional fractions in the parent depth. The particle and its reference deficit still carry opposite electric charges. The table does not assign net charge to the universe or give a particle radius in meters.

## Working backward from the earlier answer

The [inverse tests](source_inverse.md) rule out keeping the old parent geometry, old values on the median and all three intrinsic readings unchanged in the positive common-profile model. A regular axial probe and its shape response weight different depths. Giving them all the same value forces the profile back onto the median.

The [projection and its inverse](volume_source.md) instead keep the **observed** starting radius fixed. On this interpretation the parent radius must exceed it by 21.44% for the bare mode, 5.11% for the transported mode or 6.13% for the oriented comparison. These are calculated conversion factors for three different hypotheses. They are not measured corrections to the universe.

Even allowing twice the energy-based amplitude bound, the old outgoing wave supplies less than 0.15% of the required projected potential in either neutral direction for every profile tested. The old field history cannot simply be relabeled. We therefore evolved only the new distributed equations.

## Forward checks and remaining physical condition

The [new finite calculation](distributed_fields.md) evolves the shared scalar, the three charged occupations, two neutral fields and two gravitational lengths. It checks the energy delivered to both sides, the local tube and its exterior separately. Under even reflection the normal energy flux across the median is zero. With nine regular radial functions per neutral direction the oriented case stores $2.77769\times10^{-9}$ in the fields over the saved interval, in comparison units. The particle state also changes its mass and the shape of the geometry. Time refinement and normal resolution are tested separately.

The [normal force test](normal_balance.md) explains why copying the same density onto all stresses fails. The [material calculation](material_reaction.md) then includes how the carrier changes when the material moves. At formation the oriented case has a dimensionless residual moment $+1.52199036$ in the convention used there. **Other contributions must supply the opposite leading effect** to keep radial pressure bounded on the same regular cap. This number is a test of the equations. Inserting it as a new coefficient would conceal the problem.

Next derive the normal spinor, material and metric variation together, including the effect of the normal energy, the background response and the fiber. Test whether they remove the pole term without producing a sheet at the median. Resolve how the mirrored state is prepared. The intrinsic tube, photon normalization, full gravitational solution and empirical calibration remain open. All [18 physical requirements](../artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json) retain their previous status.
