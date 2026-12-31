# Can the moving surface sustain the differential?

[System](BHSM_SYSTEM.md) · [Previous calculation](BHSM_ELECTRON_INTEGRATION.md) · [Momentum budget](moving_momentum.md) · [Charge transport](moving_flux.md) · [Numerical record](../artifacts/systems/moving_support.json)

**The closed model redistributes support and nearly preserves the separated charge during a small bend. It does not restore the prepared smooth state along the tested growing direction.** The larger of two bends slows more, so their relative disparity begins to shrink even as both grow. No locking of their angular phases is needed for this effect. A different bounded motion at finite amplitude remains possible.

Norman P. Carberry's proposal distinguishes the pure-energy seed from the single spacetime surface. The question is whether their changing relationship can maintain an identifiable particle as the surface moves. In this test the adjustable charged profiles and electromagnetic fields represent the **spacetime response at contact**. They share the moving metric with a neutral distribution of passing paths. Each source responds to the others. The seed's permitted routes, winding five, signed pair, internal mass input and optical units are inherited assumptions. No independent spacetime coordinates or clock have been assigned to the seed. The calculation does not derive an electromagnetic seed or show that neutral rays represent the underlying medium.

## One Aether and the choice of paths

**Interpretation corrected after `46a48a25`, 29 December 2026.** Norman P. Carberry identifies spacetime as stretched Aether and pure energy as condensed Aether without intrinsic spacetime. He proposes that their interaction accounts for all physics. This restates the [September clarification](BHSM_AUTHOR_AETHER_SCALE_CLARIFICATION_20260908.md). In *A Treatise of Hypothesis*, printed pp. 10 and 20, the interaction already involves flow around and through an excitation on one surface. The [October amendment, section 1](BHSM_NORMAN_CORE_SURFACE_AMENDMENT_20261022.md) expresses contact as a joint compatibility condition. Asking the seed alone to reorganize the paths missed this dependence.

A loop can keep its shape while the balance of flow through and around it changes. The [carried support account](BHSM_CARRIED_SUPPORT.md) also distinguishes spacetime between the features of a seed from the absence of spacetime in the energy itself. In the [stationary comparison](electron_profile.md) the greatest contraction of proper volume and the largest decrease of passing energy density occur at different places for the slice-normal observers. A smaller volume on the skin is insufficient to identify condensed Aether.

The [directional comparison](BHSM_ELECTRON_INTEGRATION.md) admits different passing populations at the same resting geometry, charged profiles, electromagnetic field and stress. The leading growth rates differ by about a factor of six. This leaves a specific mathematical question. Which of those populations can the joint interaction and its history produce? A common origin alone gives no numerical rule for selecting one. The growth and formation results below retain their original hypotheses. In particular, the optical inventory is conserved under the specified transport law. Its status as a physical invariant of Aether remains open.

**Follow-up.** The [reciprocal flow test](BHSM_RECIPROCAL_FLOW.md) compares matched directional populations, two local energy responses and the effect of all admissible initial shear and Maxwell phases for a fixed charged disturbance.

## What changed in the coupled solution

We restored the [constrained growing mode](coupled_response.md), the [five driven spatial deformations](deformation_solve.md) and their [cubic return](deformation_return.md) from ef8acb2c. We solved the field equations again with the second angular wave removed, then checked a separate unequal pair. Metric, charged columns, Maxwell field and passing directions change together. The time dependence is the particular response to a disturbance that vanishes in the remote past. No later pulse, fitted damping, imposed angular torque, independent higher-order incoming wave or external reservoir enters. The prepared stationary population already contains circulating paths. The finite optical histories at trip 1432 serve a different comparison and were left intact.

Three results constrain the interpretation.

* **The moving support requirement falls.** The weighted ray momentum falls by $14.04086\,a^2$ for equal amplitudes. The induced change of the geometry opposes part of that decrease. The canonical ray energy also falls. In the [transport inequality](moving_momentum.md), the energy change outweighs the momentum relief. All three equal-energy formation controls still fail the necessary condition through quadratic order. There is a separate, amplitude-independent inventory obstruction to forming this exact collisionless history from those controls.
* **The sign boundary transmits charge.** [Direct current integration](moving_flux.md) finds alternating local passage in the first harmonic and a small net reduction of charge separation at second order. At $a=0.010$ on each axis the quadratic estimate of the maximum separated occupation on the slice falls from 0.968722 to 0.968691, a decrease of about 0.00325%. The total signed occupation remains zero. This quantity concerns a loop-shaped region and cannot certify localization in a small ball.
* **The larger bend slows more.** The response to each bend alone reduces its growth. The second bend weakly increases the first bend's growth. Their combination reduces the relative difference in the two normalized magnitudes without removing the growing distortion. The calculated effect is independent of the choice of origins around both circles.

## Separating motion around the two circles

Use the harmonics $A=(1,0)$ and $B=(0,1)$ with frequencies $z$ and $-\bar z$, in the convention $\exp(i m\phi+i n\psi-i Z\tau)$. Let $a,b$ denote the magnitudes of their leading charged coefficients, with independent complex phases. The linear growth is $\sigma=\operatorname{Im}z=0.00112760035$ per optical time. For each measured first harmonic $d$ define its growth by $d\log|d|/d\tau$. A phase shift alone has zero effect on this quantity.

To contribute to the first angular harmonic through order three the wave numbers must add to $A$. The only triples are $A,A,-A$ and $A,B,-B$, with all permutations. The induced mean and the double, sum and difference enter through the same products. Thus the growth of a nonzero first-axis signal reads

$$
  G_A=\sigma+s\,a^2+c\,b^2+O((a^2+b^2)^2).
$$

The exchanged signal uses $G_B=\sigma+s\,b^2+c\,a^2$ to this order. The frequency shifts reverse under exchange. The isolated-axis solve gives $s$. Subtract it from the two-axis result to find $c$. The [solver](../src/bhsm/systems/support_axes.py) recomputes the canonical optical term and the two quadratic field sectors that survive for one axis. The same constrained cubic equation returns the matter and geometric signals. The density projection includes the direct brightness term as well as the field-induced response.

| Measured magnitude | Own coefficient $s$ | Other coefficient $c$ | Lowest retained growth as a fraction of linear growth |
|---|---:|---:|---:|
| Dominant charged coefficient | −1.273662 | +0.001897 | 88.70% |
| Proper circumference at the signed zero | −1.259502 | +0.002149 | 88.83% |
| Canonical path density projected along its leading variation | −5.394802 | +0.003428 | 52.16% |

The last column minimizes the **truncated** rate over $0\le a,b\le0.010$ for a present mode. This is the earlier diagnostic range. The rate is affine in the two squared amplitudes. The minimum occurs for the largest own amplitude and the other wave absent. There is no cancellation by adjusting the relative phase or the amplitude ratio in that range.

For two present waves,

$$
 \frac{d}{d\tau}\log\frac{|d_A|}{|d_B|}
    =(s-c)(a^2-b^2)+O((a^2+b^2)^2).
$$

The coefficient is negative for all three readings. This local tendency distinguishes redistribution between directions from recovery of the whole organization. The relative contribution of the two amplitudes can change while the norm grows. Phase freedom here means independent angular origins and no imposed timing of a return. The linear frequencies are related by the background symmetry. The calculation does not test arbitrary incoming transients or unrelated frequencies.

## Checks and limits

The two axial solves use orders (18,24,42,56) and (24,30,50,64) in the [same convention](deformation_return.md). The largest change of any coefficient component is $5.41\times10^{-5}$. The largest omitted clock or rigid rotation residual is below $1.4\times10^{-8}$, and the unused cubic gravity row is below $2.1\times10^{-10}$. Both signed occupation norms agree through order two within $1.8\times10^{-9}$. Exchanging and adding the axial responses recovers the equal-amplitude ray moments within $4.2\times10^{-10}$ and the change of separated charge within $2.5\times10^{-9}$. A [direct check](../tests/test_systems_moving_support.py) also drives the second wave at $0.6\exp(0.731i)$ times the first and solves the four quadratic channels entering the first-axis return.

The rate estimates do not bound the omitted orders. The earlier [relative motion test](deformation_return.md) loses perturbative ordering before the extrapolated zero of boundary growth. There is no evidence here for indefinite growth, a lifetime, or the decay of a physical electron. A single growing direction is enough to challenge stability of this prepared state if the constrained solution continues. It cannot exclude an alternative stable motion.

## What would change this conclusion?

For formation, start with an independently specified full distribution and evolve its own permitted response. Determine whether the matter and field equations supply an actual change of occupation or only redirect existing paths. Use the inventory and instantaneous momentum tests before advancing a history. A different initial distribution needs its own budget.

For persistence of the already prepared state, continue the two unequal disturbances with the nonlinear constraints enforced. Compare charge relative to a proper passing-energy level, the moving-cut current, both angular momenta and the spatial gravity residual. Test whether growth turns into bounded motion while the signs remain localized, then perturb that motion. Exact return of every phase would impose a stronger condition than persistent identity. Determine which incoming configurations are consistent with the evolving contact and the history of the whole surface. Use the subsequent growth as a test of that determination.
