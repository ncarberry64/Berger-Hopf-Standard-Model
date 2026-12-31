# Spacetime support, the two steps of a pulse and the fine-structure ratio

[Whole system](BHSM_SYSTEM.md) · [Previous clock test](BHSM_FORWARD_CONTACT.md) · [Cycle checks](../src/bhsm/systems/support_pulse.py) · [Results](../artifacts/systems/support_pulse.json) · [Continue](BHSM_CONTINUE.md#continue-with-the-support-cycle)

## Norman P. Carberry’s definition

In Norman’s BHSM account the seed leaves the gravity topology and returns. Its geometry [envelops the spacetime already between its features at that moment](BHSM_CARRIED_SUPPORT.md) and carries that portion toward its own field. In a stable pulse the two are pushed back together. Departure means absence from the gravity topology while this association persists. The gravity skin stays connected. Each change of side is one step. De-encapsulation strips that local portion away, preventing the seed’s return. The rest of the surrounding spacetime remains.

Norman identifies the fine-structure constant with a **ratio of amounts of spacetime support**. For a field geometry $G$ in a specified local environment and a full cycle $C$, write his proposal as

$$
 \boxed{\displaystyle
 \alpha_{\rm FSC}=\frac{S_{\min}(G,C)}{S_{\rm available}(G,C)}}
$$

* **Numerator.** The minimum spacetime support needed to hold the geometry in place over a cycle.
* **Denominator.** All spacetime support available to that geometry over the entire cycle, including the part during which the seed is away.

The proposal applies to the geometry of other fields generally. It gives a definition to test. Neither support amount has been independently calculated. Identifying this ratio with the measured electromagnetic coupling requires the physical normalization at a common scale.

## One cycle viewed from the parent

| Parent event or interval | Seed on gravity topology | Change count since start |
|---|---|---:|
| Start just after an arrival | Present | 0 |
| Departure | Absent | 1 |
| Away with the spacetime in its gaps | Absent | 1 |
| Next arrival | Present | 2 |

Use a forward parent clock to order events. The intervening duration belongs to that observer. Nothing in this description assigns a clock to a [spacetime-free interior](BHSM_AETHER_PREGEOMETRIC_PARENT_CALCULUS_V15_0.md). The seed’s whereabouts and evolution between events require a physical account of the other field. The parent persists, so the [connected skin](BHSM_CONNECTED_SKIN.md) can continue to move and settle throughout.

Let $b$ be one for presence on the gravity topology and zero for absence. With resolved transitions,
$$
 N_{\rm steps}=\sum_j |b_{j+1}-b_j|,\qquad
 b_{\rm end}-b_{\rm start}=N_{\rm return}-N_{\rm departure}.
$$
A return to the initial side takes an even number of steps. A simple cycle has two. A numerical time step, a sample of the same state or a reversal of energy flux contributes no step by itself. Sampling that misses a departure and return will undercount. A period $T$ gives two steps per $T$ on average, with no assumption of equal spacing.

**Persistence now means that the geometry survives the repeated passage.** The earlier [relative-periodic description](bhsm_machian_geometric_envelopment_foundation_v10_0.md) supplies a way to compare like phases up to the permitted symmetries. A solution needs a departure map and a return map. Their composition with the intervening evolution must restore the same physical geometry and admit stable repetition. A contact flag alone cannot establish that identity. The [earlier pulse study](BHSM_AETHER_SIGMA_SATURATION_EJECTION_V15_19.md) already distinguished transient activation intervals from a periodic orbit.

A departure alone is also insufficient to diagnose annihilation or permanent de-encapsulation. Check what comes back, whether the original geometry remains identifiable, what has dispersed and whether fragments have been caught afresh. One missed return in a finite observation is inconclusive without a bound on the cycle time.

## Turning the ratio into a test

First fix the physical environment, support units, accessible region and cycle convention independently of the target coupling. On a recurring branch, let $dA$ count the support the parent makes available during that cycle. Then $S_{\rm available}=\int_C dA>0$. This notation leaves the physical measure open. If a rate exists on the parent, $dA=a(\tau)d\tau$. Under a change of clock the rate and the time element must transform together. A time fraction alone measures something else.

The [existing volume observable](BHSM_AETHER_BOUNDARY_IDENTITY_EJECTION_V15_13.md#enclosed-reconstructed-spacetime) measures reconstructed spacetime on a specified slice. A volume, an integral of that volume over time and a flux of newly arriving support have different meanings. Repeatedly counting the same volume can change the denominator. The support calculation has to specify which contributions count and whether support can be stored. The same rule must apply to both amounts.

For a proposed support law, one operational test of the numerator is
$$
 S_{\min}=\inf\{S_{\rm used}(\Gamma):\ \Gamma \text{ maintains the same geometry in a repeatable cycle under the fixed conditions}\}.
$$
A working cycle gives an upper bound on the minimum. To establish the minimum, show that smaller amounts fail and that the bound is attained or approached. If there is no admissible return, this test supplies no measured ratio. The minimum amount needed over a cycle is distinct from the smallest instantaneous reading. Absence from the gravity topology does not set the carried support to zero.

If the same constant applies to two field geometries at the same scale, there is a direct comparison independent of its numerical value,
$$
 S_{\min,1} S_{\rm available,2}=S_{\min,2} S_{\rm available,1}.
$$
For example, twice the available support would require twice the minimum for that common ratio to survive. This is a test of a universal ratio once both amounts have been independently obtained. Defining the minimum by multiplying the denominator by a known constant would remove that test.

### What can the seed use?

The timing example below is an earlier control. Norman’s clarification requires following the spacetime that accompanies the seed while it is away. In the restricted comparison where support acts only during presence and none is saved for later, a necessary condition for retention is
$$
 S_{\min}\le\int_C b\,dA,\qquad
 \alpha_{\rm FSC}\le\frac{\int_C b\,dA}{\int_C dA}.
$$
Equality requires that the available contact share just meets the minimum. Only for equal mean supply rates during presence and absence does the right side also equal the fraction of time present. If the parent can store support or transmit it across topologies, the budget must include those transfers.

An illustrative test uses equal durations of one parent time unit and an independently stipulated requirement of two support units. These numbers are arbitrary checks of the accounting.

| Supply while present | Supply while away | Minimum / total | Present time share | Direct budget sufficient |
|---:|---:|---:|---:|---|
| 5 | 1 | 2/6 | 1/2 | Yes |
| 1 | 5 | 2/6 | 1/2 | No |

Thus even when the ratio and period agree, supply timing can affect whether the required amount is accessible. Passing the budget is necessary in this particular comparison. It does not prove a stable return. The definition alone fixes neither a pulse frequency nor a spacing of energy levels.

## Hindsight from the saved collision

The [saved record](../artifacts/systems/forward_contact.json) contains two moments of the continuous central skin clock rate $l=d\tau/dt$ in each test window. Write $m_1=\langle l\rangle$ and $m_2=\langle l^2\rangle$. If this were the binary seed indicator, $l^2=l$ would give $m_2=m_1$. In the old $h=0.1$ window $m_1=0.01561151$ and $m_2=0.000437652$. They differ substantially.

Even if only the two integrals were known, Cauchy applied to $l\,1_{l>0}$ would bound the fraction $p$ of the interval with positive clock rate,
$$
 p\ge m_1^2/m_2=0.556879\ldots .
$$
The bound is sharp for unrestricted rate histories by taking height $m_2/m_1$ on that fraction of the interval and zero elsewhere. The known smooth strip actually has $p=1$ up to a single instant of zero rate. Its positive-area controls have positive rate throughout. As the limiting window shrinks, $l\sim3\pi t^2/2$ gives $m_1^2/m_2\to5/9$. None of these numbers measures the seed's presence or determines the coupling. The old history contains no departure or return map.

## Conservation at both steps

The [forward balance](BHSM_FORWARD_CONTACT.md#a-check-on-any-proposed-switch) still applies at each change. Track what the seed carries, what the surrounding differential retains and what crosses to the other field. In particular the earlier BHSM account locates charge and angular momentum in the differential. Multiplying an observable charge by the presence flag would introduce a jump at every step. A physical account has to supply the corresponding current or show where that charge remains. Apply the same test to energy and both angular momenta. Only the excess after crediting what returns, what remains in the parent and what is otherwise transferred can be assigned to outgoing radiation.

The [joint return test](BHSM_CARRIED_SUPPORT.md) distinguishes a stable pulse, an interrupted attempt and an observation with insufficient evidence. Its next step is to derive the motion of the associated support and measure it consistently across a full return.
