# How the two charged channels act during encapsulation

[System](BHSM_SYSTEM.md) · [Next study of moving mass and magnetic response](BHSM_MOVING_RESPONSE.md) · [Earlier mass work](parent_mass_reference.md) · [Previous response study](BHSM_ENCAPSULATION_RESPONSE.md) · [New results](../artifacts/systems/charged_channels.json) · [Resume at trip 1156](BHSM_CONTINUE.md#continue-with-the-two-charged-channels)

**Both interactions change the same exchange inside the excitation. The moving surroundings affect how that change returns.** In the retained model a single family feels one weighted combination of the two interactions. The combination differs across the electron, muon and tau. This gives a way to test the coupling while the surface moves.

The tests narrow the mass problem. On the original calibration every common positive static response of the form tested here would push the tau too low if it corrected both ratios. A time-dependent response can behave very differently. The two new returns are enough to see that difference and too short to determine a rest mass or demonstrate encapsulation.

![The scalar response on the two new returns and the separate bound on the calibrated tau mass](../artifacts/systems/charged_channels.png)

## From geometry to the moving surface

In Norman P. Carberry's picture a particle combines the seed geometry, surrounding spacetime and the dynamics of the hypersphere surface. Here the starting internal weights come from [the retained geometry](encapsulation_channels.md). The charged spatial column, fields, moving material and returning flow represent the local response. This identification is conditional. The calculation starts during the buildup, without imposing final equilibrium.

The [existing action](../theory/ae31_c2_lepton_composite_mixing_structure.md) supplies two ways to couple the left and right charged components. The intrinsic scalar carries the family's internal weight. The second channel represents the charged part of an existing gauge interaction and has the same vertex on all three families. It has inverse kernel $5/(3G_{C2})$ on the allowed positive coexact modes. The [auxiliary field construction](../theory/ae31_c2_gauge_composite_hs_action.md) rewrites that interaction. Adding it again as an independent force would double count it.

Normalize the intrinsic vertex by the tau value. For the same real spatially uniform probe profile, let $\delta a$ be the auxiliary change and $\delta b$ the rescaled intrinsic change. In the optical [two-row equation](encapsulation_rows.md), $M$ exchanges the rows, $c=(u,d)^T$ and $v_f=(1,t_f)^T$,

$$
 \delta H_f=M(\delta a+t_f\delta b),\qquad
 S_f=2c^\dagger Mc=4\,\mathrm{Re}(u^\dagger d),\qquad
 \delta(v_f S_f)(t)=\int^t v_f\chi_f(t,s)v_f^T\delta h(s)\,ds .
$$

Here $\delta h=(\delta a,\delta b)^T$. The [original weights](../artifacts/systems/operation_muon_family_pauli_20261215.json) are 0.000297291, 0.060074471 and 1. The term $t_f\chi_f$ is the mixed response. If $\delta a=-t_f\delta b$ the two inputs cancel for this family, even with feedback, provided they enter only through this exchange. Another family generally still responds. This establishes the coupling in the retained optical model. The physical spatial projection of both vertices and the finite scalar propagator remain open.

## What comes back?

We resumed the [trip 1154 states](../artifacts/systems/encapsulation_history.json) from checkpoint **54c66813**. Only the electron continues the original formation trial. The muon and tau are comparisons prepared at trip 1152 with their own accounted changes in energy. All keep the electric charge and winding. We followed two new trips with and without a small reversible rotation of the charged components. The [impulse calculation](channel_impulse.md) accounts for its work and checks charge and angular sources at contact.

For the tau the first and second responses are **+2.34315 and −2.60009** in optical units. With the fields held to their undisturbed moving history they are already +2.34270 and −2.58326. The [induced field calculation](channel_transport.md) separates the extra change due to the parent and electromagnetic fields responding to the disturbance. At the second return it is about −0.01683 for the tau and $+1.74\times10^{-7}$ for the muon. For the electron the difference is below numerical resolution.

The electron keeps substantial charge separation in the sampled torus while transferring 0.00207181 optical energy units to mixing. The [unforced restart](../artifacts/systems/charged_channels_history.json) preserves this history separately from all probes. The electron has yet to demonstrate loss-free restoration after a disturbance.

## Can the same coupling supply the missing mass corrections?

The [previous calculation](BHSM_ENCAPSULATION_RESPONSE.md) gave a muon to electron ratio of 202.072911 on the original weights and 207.570294 on the older candidate, against 206.768283 in Operation Muon. We used both independent ratios to the tau for comparison. No comparison mass enters the new evolution, scalar source or choice of occupation.

| Hypothesis tested | Consequence |
|---|---|
| [Static response with the parent readjusted](channel_reaction.md) | Any common positive quadratic scalar cost gives a unique adjusted coefficient on the tested branch. Matching both ratios from the original weights requires a tau reduction above 7.8%. The saved starting mass of 1758.931 MeV would drop below 1621.735 MeV against the archived 1776.86 MeV. A free scale admits algebraic solutions but selects none. |
| [Historical starting correction](channel_reaction.md#historical-starting-coefficients) | Even with a free scale, the same class leaves at least one ratio more than 0.04% off. The old $8/9$ factor remains a diagnostic. |
| [Both kinetic terms and a common complex mass term](channel_joint.md) | Under the saved inverse response shapes and nondecreasing positive kinetic forms, at least one ratio misses by 0.10217% or more. Independent left and right normalizations are allowed. |
| [Replacing delayed response by a single inverse matrix](channel_impulse.md#what-would-a-static-inverse-of-this-response-predict) | Using the inverse of the two-trip integral with a common kinetic offset and any signed strength leaves at least one ratio off by 1.0059% or more. A true causal inverse would require responses at different launch times. |

These are separate tests with different hypotheses. The static result uses [new bounds across the entire mass interval](channel_source.md) and inherits the finite numerical matrix assumptions. None is a measurement or an exclusion of all possible moving responses.

## What information is missing?

Two [explicit occupied states](channel_covariance.md) on the same moving geometry agree with each other on pressure, charge, scalar sources and their first scalar rates. Their delayed responses to the same probe differ. [The leading difference survives feedback](channel_covariance.md#does-adjustment-of-the-fields-erase-this-difference) when the fields respond through the summed row-diagonal occupation, the two scalar sources and common parent variables. The [reconstruction](channel_moments.md) shows exactly how two matrices of occupied-state data and one matrix time derivative recover the three initial scalar disturbances. Even the third time derivatives of the two scalar sources distinguish the constructed example. The fully responding problem also needs the underlying occupations. The instantaneous pressure and electric charge alone leave them undetermined.

The next physical calculation must supply the allowed spatial modes and the occupied and matched empty states, evolve their changes under both interactions and normalize both charged legs on the same clock. The [mass invariant](../theory/ae31_charged_lepton_pole_dressing_invariant.md), the other independent mass ratio and the magnetic vertex can then test the same solution. The missing mass corrections, physical particle stability and finite normalization are still open.
