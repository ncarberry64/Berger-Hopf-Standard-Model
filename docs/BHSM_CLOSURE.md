# Can the same parent response carry pressure, protect winding and restore charge?

[Whole system](BHSM_SYSTEM.md) · [Previous study](BHSM_REDISTRIBUTION.md) · [Continue](BHSM_CONTINUE.md#continue-with-the-parent-charge-and-pressure-test) · [Calculation](../scripts/bhsm_closure.py) · [Saved results](../artifacts/systems/closure.json)

**One change in the material can produce both an electric current and a mechanical reaction. The tested parent equations do not yet give a full recovery.** We found a conditional example in which the material returns all of its polarization charge and the winding stays defined throughout. The original charged states finish in a different distribution. The example requires a change in the field coefficient far beyond what the tested parent geometry supplies.

The starting point is `83ff6173`. The calculation reads seven pinned records, retaining the two occupied states, two missing reference states, their initial electric displacement and the common scalar. The clock is the same angular conformal clock. Time one is a full period of the prescribed radius tests. No claim about a physical electron lifetime follows.

## What actually moves?

The net signed charge of the closed system stays zero. The changing quantity is **where the charge is**. The initial dipole measures separation of positive and negative charge and starts just below one. A return to zero net charge says nothing about whether the charge has gone back to the same places.

1. **Charge crossing layers.** The [moving projection](closure_source.md) fixes the radial current from the charge and angular current at each depth. A change of width sends charge through the layers. Those internal transfers cancel when all layers are included. Even with fixed width, different depth weights for charge and angular motion require a radial current.
2. **Polarization.** A material change alters the relation between electric field and displacement. Expressed in the original field units that response appears as an extra density and current. It also generates a pressure. The same variation determines both. Counting this apparent current again as an independent source would count the same response twice.
3. **Free charge.** In the retained neutral sector the scalar and join material have no further independent electric source. The four charged legs still control the total free dipole. Other charged degrees of freedom in a larger action require their own equations, initial data and stress.

The simple distributed reading has a further physical difficulty. If interpreted literally as the local current of each occupied spinor, the radial and angular velocities together exceed the causal speed bound near a pole already at launch. The signed difference of occupations is not itself a single spinor. The test rules out that particular local interpretation and identifies a missing step in the reduction.

## Follow the same change into mechanical work

For a homogeneous weight $z$, electric displacement is $D=zE$. In the original field units the apparent polarization charge is $(1/z-1)\rho$. The current includes the time derivative of the polarization and a magnetic curl. If $z$ returns to one with zero rate, both the polarization density and current return to zero. At fixed canonical displacement the force on any material coordinate $u$ from this coefficient is
$$
 (T_{\rm electric}-U_{\rm magnetic})\,\partial_u\log z .
$$
Sum the two gauge directions once. This gives a way to test whether the same response that alters the current also supplies the required pressure at the right time.

The [full round cap at launch](closure_pressure.md) has genuine radial electric support. Varying the field energy also changes the material label. After cancellation of the leading normalization moment this reaction leaves a force proportional to pole distance raised to a power between **4.0827 and 4.0828**. The tested smooth material has no matching term. This problem occurs before the earlier sixth-order mismatch. The field has finite weighted energy but unbounded local strength at the pole in this solution.

Keeping one angular potential across depth instead gives a different, restricted test. In that [moving projection](closure_motion.md), the electric and magnetic energies have different depth weights. Their kinetic coefficients already differ by about 17% at launch after the electric coefficient is normalized. Both determine the pressure on the angular deformation and the evolution of the charged states. This projection does not solve the full cap equation at each depth.

## Follow one period forward

| Calculation | What returns | What fails or remains unproved |
|---|---|---|
| [Pressure deformation with both kinetic weights](closure_motion.md) | The imposed material coordinates and radius | The dipole ends below **0.606**, the current moment below **−0.804**. Winding is not determined by these moments. |
| [Modest radius change with a common weight between one half and two](closure_motion.md#control-the-interacting-states) | The imposed coefficients under the stated variation bounds | The dipole ends below **0.673**. |
| [Strong common response](closure_response.md), no extra free source | The imposed radius, the coefficient and polarization charge and current. The relative winding stays **−1** throughout. | The dipole ends below **0.542**. The field cannot have returned. The parent has not supplied this coefficient history or enough pressure through this term alone. |
| [Previous prescribed returning field](redistribution_current.md) | The field and imposed radius. Winding stays **−1**. | It needs additional free current and leaves a charge dipole in the surroundings. |

The sufficient strong-response class requires the peak coefficient to be at least 8000 times its launch value. In the tested depth projection the electric factor stays below 1.17. **8000 is not a necessary threshold for protecting winding.** It describes a sufficient class for which the proof controls every spatial mode. The profile is prescribed, without a material equation producing it. If its explicit radial work alone had to cover the earlier pressure deficit with all other terms unchanged, the logarithmic sensitivity to radial length would have to exceed 3000 somewhere.

## Work backward from a genuine return

The [endpoint calculation](closure_reset.md) removes the assumption of a particular waveform. Relative to the freely evolving preparation, restoring the dipole requires a change of more than 0.12149 radians in the combined state up to phase. Restoring one current moment requires more than 0.41489 radians. These are separate necessary conditions, not quantities to add.

With the specified small non-photon effect and the earlier field-energy allowance, **every** waveform returning the displacement leaves an extra dipole above 0.452 in the surroundings. At fixed round geometry the [charge-weighted Gauss test](closure_source.md#use-the-charge-distribution-as-well) would require over 30 times the launch photon energy to reproduce the earlier rapid field reversal, even allowing hidden depth modes. The [transverse work test](closure_pressure.md#how-the-launch-energy-fixes-a-transverse-test) independently excludes the nonzero magnetic part of that exact return under the matched fixed-cap assumptions. These tests use different premises. Their energy bounds cannot be added.

## Where the next calculation starts

The most direct unresolved quantity is the **charged state's distribution through depth**. Derive its radial, temporal and angular currents from the same local state, including any mixing between depth modes. The local velocity and Gauss tests can reject an inconsistent projection before propagation. Vary that same state with respect to the material and the metric, check the pole orders and supply the opposite work. Follow both the disturbed and undisturbed histories without resetting their phases. Exact recurrence of the initial pattern and recovery relative to a moving reference are separate questions.

This checkpoint leaves the reference action, frozen predictions and [18 open requirements](../artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json) unchanged.
