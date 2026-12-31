# Where the opposing current comes from

[Whole system](BHSM_SYSTEM.md) · [Previous return calculation](BHSM_RETURNING_FLOW.md) · [Equations and checks](opposing_motion.md) · [Numerical record](../artifacts/systems/opposing_current.json) · [Resume](BHSM_CONTINUE.md#continue-with-the-opposing-current)

**The charged excitation and its electromagnetic field can supply the opposing angular pattern in this optical model.** Its strength depends on where the charge is concentrated and how the two directions of surrounding flow respond. A prepared circulating state sustains that pattern through the disturbances tested here. Starting the charges on top of one another produces large currents that keep changing direction.

This tests Norman P. Carberry’s proposal that the surrounding spacetime differential carries the observed angular response. The calculation separates the excitation, its fields and the passing population used to model the surroundings. All occupy one optical comparison. The identity of that population with physical spacetime, the formation of the underlying seed and the identification of an electron remain open.

![The leading angular current oscillates widely after neutral release but stays close to the circulating value after a small push. The lower panels show a launch budget and a successful recovery.](../artifacts/systems/opposing_current.png)

**Follow-up.** The [flow preparation study](BHSM_FLOW_PREPARATION.md) tests a deformable material layer, the pressure response and the preparation of the conserved orbit means.

## Work back from what has to last

At `382e7f8e` the moving support and returning flow shared a finite angular inventory. The model restored a local difference if a separate spatial current stayed in place. Removing it allowed the two to rotate together without any lasting difference. The question was whether the spatial current could come from something already present in BHSM.

The earlier [stationary flow](circulation_streams.md) had been reconstructed to balance a charged column, its reflected partner and their electromagnetic field. We can therefore check the source before assuming any new mechanism. Three results follow.

1. **The missing spatial profile is recoverable.** Directly integrating the [momentum of the pair and field](opposing_origin.md) accounts for all nine nonrigid angular moments of the earlier opposing input to within $10^{-9}$. With the earlier source held still, the current reading is $-0.0004981465$. The moving charged matter contributes $-0.0004981901$ and the electromagnetic field momentum contributes $+0.0000000436$. The matter term already includes electromagnetic coupling. These are optical contributions to a current diagnostic, not percentages of an electron.
2. **Location matters.** The same total angular momenta $+5,-5$ allow opposite spatial patterns. The [sign bound](opposing_sign.md) shows that perfect local charge balance forces the wrong sign for the first-plane contribution of the circulating state. Some spatial separation is necessary. The supplied angular labels alone cannot pick the pattern.
3. **Both directions matter.** A single moving face turns part of the first angular flow. The second keeps a memory of its distribution along every orbit. The two fields act back on the charged pair through their difference. Their sum determines the measured spatial differential. If both directions pass through freely with mirrored initial data, the differential cancels even while the charged source changes.

The opposing current here is an angular momentum distribution. The electric current sources Maxwell’s field. They are coupled and can have different zeros. The differential $D$ is the earlier signed difference in how two reference states sample the flow. It is not a measurement of charge or spin.

## Allow the source to move

The [joint equations](opposing_motion.md) calculate the charged wave, the electric field constrained by charge, the changing magnetic and transverse electric fields, the rotation of the surrounding geometry, the support motion and both returning populations. Work given to the charged sector appears with the opposite sign in the surrounding response. The previous externally held opposing profile disappears from the dynamics.

Two preparations test what we inherited. Both keep the initial angular inventory and use the same single meridian. The stationary states below are self-consistent numerical solutions in the reflected $n=5$ sector. The charged state is selected by continuing the earlier bare positive angular branch, without fitting its current.

| Initial motion available to the parent | First contribution | Second contribution | Settled solution for $D$ |
|---|---:|---:|---:|
| Rigid rotation only | −0.0004971341 | +0.0005570184 | **+0.0000598844** |
| Earlier spatially varying sky | −0.0004976662 | −0.0000005699 | **−0.0004982361** |

The first solution needs no preloaded nonrigid angular pattern in the conserved orbit means. It still assumes a charged angular sector. In the second solution the old answer survives to about 0.02% when the charged source is released. The old sky was prepared to balance that source. Its agreement is a consistency check. **The preparation of the parent can reverse the measured sign even with the same charged branch.** It would be premature to select either sign for an electron.

## Follow the coupled motion forward

Use equal support and ray inertias and one quarter reflected per encounter, as at the previous checkpoint. Each full return period is $2\pi$ in the stationary optical reference. The results below are sampled numerical trials.

| Preparation | Result |
|---|---|
| Reverse the surrounding reading at either stationary solution, keeping angular momentum fixed | In the eighth period both readings are within 2% of their own steady values at every sampled time. The charged state and fields respond throughout. |
| Directly disturb the circulating column with a $1/32$ amplitude of the next radial mode | The leading angular moment stays between 10.66 and 11.46. The measured differential keeps its sign for eight periods. |
| Start with the bare circulating column, the Gauss field it requires, no transverse field and only rigid parent motion | The charged state stays very close to the circulating branch. The total differential still changes sign in the eighth period. The freely passing direction can retain oscillations. |
| Start the two contributions locally overlapped, with zero electric current and zero electromagnetic field, on the same rigid parent | Charge contrast reaches 0.9895, yet the squared overlap with the circulating column reaches only 0.08052 in four periods. The opposing angular moment swings from −9.97 to +14.42. |

### The neutral launch misses for a calculable reason

The circulating solution minimizes the surrounding quadratic cost **at its own charged state** with the given angular inventory and second-plane orbit means. The neutral launch starts only 0.007229 above that combined value. By the first full return the mixing of incident intensities has reduced the available total by 0.018230. The total can only decrease in the projected equations. The launch can no longer settle into that particular charged state even if some flow keeps circulating. The [derivation](opposing_motion.md#why-the-neutral-release-cannot-reach-this-solution-in-the-trial) also exhibits arbitrarily close, lower-cost perturbations if the entire signed spectrum is allowed.

This is a bound on a charged Hamiltonian plus a cost measuring organized variation of the passing flow. It does not mean energy disappears from the parent. It identifies where other active degrees of freedom or a different physical preparation would have to enter. Large charge separation alone does not establish capture.

## What to resolve next

Determine which orbit means, angular sectors and material interactions the parent actually permits at formation. In particular, test whether the moving material and deformations already in the [directional equations](directional_flow_equations.md) can change the second direction’s retained pattern and the launch budget together. Include their work, and allow the charged columns to respond independently to the asymmetric face. Adding a favorable current or an unaccounted source of power would bypass the question.

The model closes the angular exchange in a restricted setting. It leaves the microscopic reflection law, the physical inertia and the nonlinear response of the full geometry open. No frozen prediction or completion status changes.
