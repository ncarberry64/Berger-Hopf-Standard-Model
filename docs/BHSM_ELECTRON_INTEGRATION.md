# Can the same moving surface sustain the electron?

[Working context](BHSM_WORKING_CONTEXT.md) · [Whole system](BHSM_SYSTEM.md) · [Numerical results](../artifacts/systems/electron_integration.json) · [Calculation](../src/bhsm/systems/electron_integration.py)

**The seed can keep organizing the surface even while the surroundings change. The missing step is to show that what arrives at the seed and what returns from the parent select a stable pattern together.** The resting pressure leaves room for many patterns of passing flow. Changing the directions of passage without changing that pressure changes how fast a disturbance grows. In two new examples the growth slows by a factor of about six and persists. A relativistic comparison still detects a change of charge relative to the surrounding flow.

This follows [Norman's account of renewal](BHSM_FLOW_RECALL.md) at checkpoint `72bfea87`. The test uses his distinction between the field excitation and the moving surface. It asks what the existing equations can implement. A stationary pair of charged occupations on the hypersphere represents a candidate differential. The geometry of an independently formed physical seed remains to be identified.

## Work backward from what has to survive

The surroundings can take away the disturbance while renewing a localized pattern. To distinguish that possibility from simple dispersal, compare the disturbed state with the undisturbed moving state. Separately compare the parent with and without the excitation to measure the effect of its presence. An unoccupied parent is the wrong reference for a recovery test with continuing contact.

1. **Locate the change on the same surface.** The [matched unoccupied comparison](electron_profile.md) shows a slight contraction despite lower energy in the passing paths. The pair and its electromagnetic field almost exactly compensate for their loss. In the normal frame the strongest relative volume contraction meets the zero of signed charge. The sharpest change in passing energy density lies closer to the charged circle. The charge out to that change is 0.46828 of the model unit, compared with 0.96872 out to the zero. This is a loop integral in the saved geometry.
2. **Change observers consistently.** An observer rotating equally around the two angles at about 0.9999662 of light speed measures zero charge density at the *old* steepest gradient. The measured slope there is about 667. At a different orbit the same observer measures a slope over four million in the same units. [Eliminating the speed](electron_observer.md) excludes coincidence for this entire family on the finite fitted profiles. The local charge reading can change while the integrated conserved charge on a closed slice stays fixed. The test leaves other definitions of the differential and other observer families open.
3. **Check what survives a bend.** A [relative map of the two occupations](electron_knot.md) has absolute Hopf invariant 25 and nonvanishing electric flux through the moving charge zero in the restored quadratic approximation up to amplitude 0.01. This uses winding five as an input and a specified mass pairing. The conclusion concerns that map. It supplies neither a derivation of electron spin nor a proof that the exact state retains contact for all time.

## Work forward from the same stress

The [directional calculation](electron_sky.md) keeps the local stress, geometry, charged states and electromagnetic fields fixed. It derives which changes in direction are invisible in equilibrium, then chooses two examples independently of the growth rates. One minimizes the variance of intensity. One nearly maximizes an integral of intensity to the three-quarter power, the inventory preserved by complete reversible optical transport. Both are positive on the entire orbit square. Direct local stress tests changed by less than $8\times10^{-14}$ in model units.

**Formation is a separate constraint.** Even the upper estimate of this inventory leaves a mismatch of at least 0.0131% of the initial value for the three tested equal-energy launches. The homogeneous unoccupied comparison at its own energy gives a mismatch of about 0.70%. These are fractions of optical inventory, with no direct interpretation as missing energy or missing electron mass. The endpoint accepts less than the starting value. The stated mixing can only increase that value. Simply redirecting the existing complete paths cannot bridge the mismatch in this model. This test assumes stationarity at the endpoint and an intensity depending on the two conserved angular ratios.

### Measure relative motion after changing the angular distribution

Solve the existing [constrained equations](BHSM_COUPLED_RESPONSE.md) with each new angular distribution. The saved tangent supplies the original row. All modes have unit charged-column norm. The sign convention is $\exp(i\phi-iz\tau)$, with growth $\Im z$ per optical time. The table compares the dominant growing mode in the retained sector. The two new modes travel in the opposite angular sense to the saved one.

| Passing paths | Real frequency | Growth | Relative charge change, slice normal | Relative charge change, energy frame |
|---|---:|---:|---:|---:|
| Saved | −1.000277 | 0.00112760 | 2.69879 | 2.64142 |
| Least variance | +1.000119 | 0.00018377 | 0.37750 | 0.37749 |
| Near maximum inventory | +1.000122 | 0.00018437 | 0.37720 | 0.37719 |

These are amplitudes for normalized linear disturbances. No trajectory was launched at this amplitude. The charge comparison follows the **level** of proper passing energy density that crosses the stationary steepest gradient. It makes no assumption about where the steepest gradient moves.

Let $q,e$ denote proper charge density and passing energy density and $y$ the orbit coordinate. To stay on the same level the displacement is $-\delta e/e_y$. Therefore the charge change there is

$$
 \mathcal D=\delta q-\frac{q_y}{e_y}\delta e .
$$

A common radial relabeling adds the same shift times each background derivative and cancels out. At first order the [measurement](../src/bhsm/systems/electron_relative.py) converts the optical readings to proper densities with factors $S^{-3}$ and $S^{-4}$ including their variations. The direct change of passing energy at fixed covector due to trace-free shear $Q$ is $-Q:\Pi/2$ in optical units.

To fix a physical observer, use the frame with zero total energy flux. At rest the total angular momentum density vanishes locally. In the stationary principal angular directions the first-order tilt is $v_i=\delta j_i^{\rm total}/(E_{\rm total}+P_i^{\rm total})$. The spatial momentum constraint supplies the numerator from the same moving metric. Specifically, in the round reference frame write the perturbed mixed extrinsic curvature as $-A\,1+B$, where $A=(\dot u-\beta^r S_r)/S^2$, $u$ is the scale perturbation, $B=(\mathcal L_\beta g_{\rm round}-\dot Q)/(2S)$ and $\beta$ is the transverse shift. The angular momentum in optical units is $S^3/\gamma$ times the angular components of $2\nabla A+\operatorname{div}_{\rm round}B+3S_r B^r/S$. The background radial current and passing flux vanish. Use the angular tilt to replace

$$
 \delta q\ \longrightarrow\ \delta q-v\cdot J,\qquad
 \delta e\ \longrightarrow\ \delta e-2v\cdot F
$$

with proper angular current $J$ and passing flux $F$. Starting from another infinitesimally boosted observer subtracts its tilt from $v$ and gives the same result. [Independent tests](../tests/test_systems_electron_relative.py) check the divergence, this cancellation and invariance under a change of mode phase.

The two new leading growth rates change by less than $10^{-9}$ between the tested resolutions. The corresponding relative readings change by less than $1.4\times10^{-5}$. The number of smaller growing eigenvalues changes with resolution. The finite radial projection, linearization and truncation limit these results. The full first-order equations and quadratic forms are checked. The [second-order release condition](timing_constraints.md) and nonlinear evolution still matter. No conclusion about every possible population or the physical electron follows from these three modes.

## Independent check on actual return histories

The [saved finite optical histories](electron_exchange.md) answer a different question. During the last two returns the combined difference from the reference shrinks by 0.029% to 0.349% across four disturbances. In the part of the angular flow that interacts with the moving source, that source replaces 100.76% to 104.34% of the mixing loss. That particular difference grows slightly. This is how total settling can coexist with continued local driving. Those histories omit the smooth model's bends. Their coefficients have not been inserted into it.

**Follow-up.** The [moving support calculation](BHSM_MOVING_SUPPORT.md) now evaluates the required momentum, current through two moving contours and the independent effect of each angular bend.

**Further test.** [Reciprocal flow](BHSM_RECIPROCAL_FLOW.md) matches the optical inventory as well as the resting stress. A reversible history restricts the possible endpoints. A nearly compensated local energy response still permits growing relative motion.

## Next discriminating question

**Does formation leave the directional distribution that the restoring response needs?** Follow what a small region sends to the rest of the hypersphere and receives back, resolving direction and energy in one physical frame. Use the existing charged and electromagnetic source to account for any change in the optical inventory. Test whether an evolving state repeats its localized observables with a closed energy, momentum and charge budget even when an exactly stationary population is inaccessible. Compare with the matched undisturbed history. An imposed source, fitted loss term or chosen distribution would assume the selection being tested.

The [driver](../scripts/bhsm_electron_integration.py) verifies eleven saved inputs and advances no history. Run `python -B scripts/bhsm_electron_integration.py --check` to verify the result. Full BHSM completion remains open.
