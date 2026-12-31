# What brings the seed back?

[Whole system](BHSM_SYSTEM.md) · [The two steps](BHSM_SUPPORT_PULSE.md) · [Geometry and gaps](BHSM_SPIKES.md) · [Checks](../artifacts/systems/carried_support.json) · [Continue](BHSM_CONTINUE.md#continue-with-joint-return)

**Follow-up.** Norman now emphasizes existing or new daughters and identifies a black hole horizon as a de-encapsulation event. The [impact study](seed_collision.md) follows enclosure loss and energy separately. The [particle map](BHSM_SEED_PATTERNS.md) asks which patterns could carry the result.

## Norman P. Carberry’s clarification

**The seed’s geometry carries the spacetime it envelops at that moment.** Norman P. Carberry describes the spacetime as already present between the features of the seed. When the geometry moves toward its own field, it takes that local portion along. In an ordinary pulse both are pushed back together. The surrounding flow continues and the wider skin stays connected.

In de-encapsulation an interaction strips the seed of the spacetime held between parts of its geometry. The seed then fails to return to the gravity topology in that oscillation. The surrounding spacetime remains. The proposal does not require the seed’s whole geometry to be destroyed.

This refines what “away” means in the [support cycle](BHSM_SUPPORT_PULSE.md). The seed can be absent from the gravity topology and still linked to the spacetime in its gaps. A gap is an accessible space between features of the [pure-energy geometry](BHSM_LOCAL_GEOMETRY.md), such as a passage through a loop. There is no new spacetime interior inside the energy itself. Both steps occur in forward order on the parent clock.

| Observation | Ordinary pulse | De-encapsulation |
|---|---|---|
| Seed leaves the gravity topology | First step | First step if departure occurs |
| Spacetime in the gaps | Travels with the seed | Stripped away |
| Wider spacetime | Continues flowing | Continues flowing |
| Original seed pushed back with that portion | Second step | Return fails |

The last row is Norman’s proposed physical consequence. The following calculations test how to distinguish these histories. They do not yet derive the force behind the reversal.

## What is carried at the moment of passage?

Two descriptions of envelopment appear in BHSM. On the larger scale spacetime organizes around the seed. Locally the geometry of the seed itself encloses some of that spacetime. The local envelopment accounts for transport in Norman’s proposal. It requires no separate binding force or minimum prior residence time.

On the accessible side, let $P(t)$ denote the spacetime present at a particular moment and $G(t)$ the region then enveloped between the seed’s features. The portion carried at that instant is

$$
 C(t)=P(t)\cap G(t).
$$

This expresses the proposed rule given the geometry. It does not assign a spacetime interior to pure energy. For a moving envelope, evaluate the intersection at the passage in question. The previous calculation at `26392fc9` used the labels common to an entire history to classify the return. That comparison answers a different question about continuous residence.

For example, suppose three sample elements were inside earlier. At departure all three have been replaced by others already inside. The departure carries the three present then. If the envelope is empty, it carries none. Both cases have zero old labels in common. If the observation is missing, the amount is unknown. No later observation changes what was enclosed at departure.

The [calculation](../src/bhsm/systems/carried_support.py) uses `enclosed_at` for this intersection and records the amounts at departure and return separately. Counts are illustrative. They give no physical unit of spacetime support. The history comparison still helps test whether the same portion made the round trip. A change of labels alone cannot establish stripping.

## Hindsight on a gap with zero net current

Use the [saved two-obstacle flow](spike_flow.md) and its [circulating solution](spike_period.md). The earlier work distinguished the passing and bypassing flows. We now integrate the positive and negative parts separately inside the same gap. For $k=\pi/2$, $A=\sin^2(ka)$, $B=\sin^2(kb)$ and $s=\sin^2(ky)$, the normal current in $|y|<a$ is
$$
 j_x=(C-s)/\sqrt{(A-s)(B-s)} .
$$
Use the old values $a=1/4$, $b=5/8$ and the saved $C$ in each case. Substituting $s=A\sin^2(kt)$ on the positive half removes the endpoint root. Split at $s=C$ if it lies inside. The results in the old current units are

| Control | Forward through gap | Backward magnitude | Net through gap | Net around |
|---|---:|---:|---:|---:|
| Passive | 0.862394 | 0 | 0.862394 | 1.137606 |
| Balanced gap | 0.061774 | 0.061774 | 0 | 2 |

A zero reading can conceal exchange in both directions. The amount passing through a gap also does not tell us which part stays with the geometry. The old throughflow percentage is neither a retained fraction nor the fine-structure constant.

## A separate test of continuous residence

For a transported quantity with density $Q$ and current $J$ on a regular region, the [moving boundary flux](BHSM_AETHER_MOVING_INTERFACE_TRANSFER_V15_12.md) is $J\cdot n-V_n Q$. Motion shared with the boundary cancels. For a source-free collection of marked paths initially in the gap, integrate only their **first exits** through the moving mouths to count loss of continuous residence. An unrelated inflow can keep the gap full while none of the original portion remains. Applying a conservation equation to physical spacetime support would require a density and current derived for that purpose.

A simple comparison makes this measurable. Translate an interval of length $L$ along one accessible path. Let $v(t)$ be the speed of the interval and $u(t)$ the uniform speed of the passing material. With both speeds in the same coordinates, define
$$
 d(t)=\int_0^t(u-v)\,dt',\qquad d(0)=0 .
$$
An initial label $x$ remains inside exactly when $0\le x+d(t)\le L$ for the entire excursion. Thus the allowed initial labels range from $-\min d$ to $L-\max d$, if that interval is nonempty. Under uniform initial weighting the fraction continuously inside is
$$
 f_{\rm retained}=\max\left(0,1-\frac{\max d-\min d}{L}\right).
$$
In the control both the interval and the material finish where they started. For a unit length and two unit durations the interval speeds are $2,-2$ and the material speeds are $2-r,-2+r$. For $r=0,1/4,1$ the retained fractions are **100%, 75%, 0%**. All three have zero final relative displacement. The outside flow has never been removed.

The interval and speeds are illustrative. The result measures residence over a specified history. It sets no condition for being carried at a given moment and supplies no microscopic stripping threshold.

## Checking an attempted pulse without assuming it succeeds

The [previous accounting](../src/bhsm/systems/support_pulse.py) assumes a completed cycle when computing the available support. The [attempted pulse check](../src/bhsm/systems/carried_support.py) reads observations of the same seed without appending an arrival. At each step it records what the geometry envelops then. The separate `common_label_count` records overlap across the sampled history.

* A departure and an observed return of the seed give two steps. Check what is enveloped at each step and whether the same portion came back.
* Observed stripping followed by continued absence gives one step for the original seed. Another seed arriving does not complete its pulse.
* An observation ending while the seed is away leaves its fate open. Missing observations of the links cannot establish stripping.
* An independently established complete stripping followed by the same seed returning in the same oscillation would challenge the proposal. A later new capture needs its own history.

For resolved sets of associated labels $L_i$ at each stage, the common set $\cap_i L_i$ records continuous association only if all changes are resolved. With sparse samples it gives an upper bound. Under a common finite measure of total size $S$, if only the individual sizes $s_i$ are known, the intersection lies between $\max(0,\sum s_i-(n-1)S)$ and $\min_i s_i$. The lower bound follows by taking the union of complements. In the old six-unit illustrative budget, three units leaving and three coming back could mean anywhere from zero to three units shared. These are accounting controls. A partial overlap alone does not decide the fate of a seed.

The [proposed support ratio](BHSM_SUPPORT_PULSE.md) still uses the minimum required over a complete cycle and all support available to that geometry. The local portion that goes along is a separate observable. Its two passages should not count as two independent supplies just because it crossed twice. A failed attempt supplies no completed-cycle duration or denominator by itself.

## What the existing return calculation can decide

The [earlier reconstruction](BHSM_AETHER_FULL_SOBOLEV_HYBRID_ACTUALIZATION_V15_57.md) gives the same output $z_*$ for every input in one selected event class with fixed incidence and boundary identities. If intact and stripped histories were both assigned to that very class, its constant return map would give them identical outcomes. It cannot distinguish those histories within that class. That result concerns a particular reconstruction domain. Its application to a physical seed remains open.

**Next physical test.** Specify the seed geometry at passage and determine the region it envelops. Compare a normal reversal with a collision that strips the local portion away. Track the surrounding flow and account for charge, energy and angular momentum through both histories. Establishing the physical reversal and how much energy becomes radiation remains open.

[Local motion calculation](../src/bhsm/systems/gap_retention.py) · [Independent checks](../tests/test_systems_carried_support.py)
