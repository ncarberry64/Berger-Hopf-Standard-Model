# The skin stays connected and settles

[Whole system](BHSM_SYSTEM.md) · [Earlier collision](BHSM_RELEASE.md) · [Calculation](../src/bhsm/systems/connected_skin.py) · [Record](../artifacts/systems/connected_skin.json) · [Reproduce](BHSM_CONTINUE.md#continue-with-collision-and-return)

**Norman P. Carberry’s clarification.** The [skin is spacetime on the hypersphere](BHSM_FLOW_RECALL.md). The seed has no skin of its own. Like the surface of water, the skin always stays connected. It settles after collisions and disturbances. A seed can lose its attachment while the surface continues through the event. The seed’s own geometry may also change. A disruption of the contact does not require a tear, a hole or a pair of new boundaries in the parent.

At checkpoint `e22c77dc` the regular area law permitted a comparison with two free edges. That calculation is retained as a control outside BHSM. For BHSM use the connected history (`through`). The question is now what happens to the **seed** as the same surface settles around it or moves on without it.

**Follow-up.** The [forward contact calculation](BHSM_FORWARD_CONTACT.md) keeps the skin connected and asks how moving spacetime interacts with the seed during compression and recovery.

## What settles in the saved collision?

Keep the [saved opposing bends](release_front.md) with no new source or return from infinity. In the local strip let $s$ label the skin, $t$ be time and $F$ the incoming tangent angle. Length and time are expressed in units of $L$ and energy in $\gamma WL$. Write $(U,V)(r)=\int_0^r(\cos F,\sin F)\,dr$. The same two characteristics give

$$
 X(s,t)=\tfrac12\big(U(s-t)+U(s+t),\ V(s-t)-V(s+t)\big).
$$

The first coordinate increases strictly with the label. Its derivative is the mean of two nonnegative cosines and vanishes only at $s=t=0$. The skin remains one graph with no gap or self-intersection. On the full label line the wave equation fixes the continuation from its incoming data in the absence of an extra source. The difference of two such solutions has zero initial data and conserved zero wave energy. This uniqueness concerns the strip, with its domain fixed by Norman's premise.

The old tangent profile has compact support in $[-4,4]$. Its two smaller shoulders cancel the central transverse displacement. The saved total disturbance energy is $D=0.964614007885$. Therefore, for $|r|\ge4$,

$$
 U(r)=r-\operatorname{sgn}(r)D/2,\qquad V(r)=0 .
$$

For $t\ge4+|s|$ the two constant shifts cancel. **The skin returns exactly to $X=(s,0)$ with zero velocity** throughout any fixed interval $|s|\le R$ by $t=4+R$. The original measuring window has half-width $d=U(0.1)$. Strict monotonicity of the first coordinate ensures the same result for the physical window $|X_1|\le d$ by $4+d=4.00156115$. Energy inside it returns from 0.2 at maximum compression to the ambient 0.00312230. These times come from the chosen pulse support.

The center follows $X_2(0,t)=-V(t)$. It is flat locally and still during $1<t<2$ but remains displaced by $-0.551703$. The later shoulders bring it back. A snapshot of a quiet patch can mistake that pause for full recovery. On a skin with continuing background flow the relevant comparison is with the ambient motion.

## Does the skin have to reach zero area?

No. The stored limiting profile has zero local length factor at a single instant, even though it stays connected. At the center this factor is $\cos F(t)\sim 3\pi t^2/2$. That limiting example alone would be insufficient to demonstrate regularity through the collision.

As a stricter check choose $0<\delta<1$ and set
$$
 \sin F_\delta=\sqrt{1-\delta^2}\sin F,\qquad
 \cos F_\delta=\sqrt{\delta^2+(1-\delta^2)\cos^2 F}.
$$
The displacement integral still vanishes. The projected derivative is at least $\delta$ everywhere and the proper area factor $|X_s|^2$ is at least $\delta^2$. For equal energy use $F_\delta(r/a)$ with $a=D/\int(1-\cos F_\delta)\,dr$. This preserves the two balanced packets and zero total momentum. The same proof now gives settling by $4a+R$.

| Minimum length factor | Width multiplier | Center settled by |
|---:|---:|---:|
| 0.2 | 1.109088 | 4.43635 |
| 0.05 | 1.012944 | 4.05178 |
| 0.01 | 1.001166 | 4.00466 |
| 0.001 | 1.000037 | 4.00015 |

These controls approach the saved impact continuously. No microscopic thickness or preferred minimum was inferred.

## Where the disturbance goes

Subtract the energy of a flat skin spanning the same projected length. With $f=1-\cos F$, the resulting density and its outward signed flux in label coordinates obey

$$
 e=1-\partial_s X_1=\tfrac12[f(s-t)+f(s+t)],\qquad
 j=\partial_t X_1=\tfrac12[f(s-t)-f(s+t)],\qquad
 \partial_t e+\partial_s j=0 .
$$

Each traveling packet carries $D/2=0.48230700$. The disturbance leaves the region while its total energy is conserved. The disappearance of the local excess of 0.19687770 therefore needs no electromagnetic conversion in this control. Energy released from a seed would require a corresponding change in this balance or in other participating degrees of freedom.

For the [bounded-current test](release_front.md), the central conducting length factor is even in time. On either side of impact the bound over an adjacent interval of length $h$ is $I_0U(h)$. The old 1.56% ratio applies to $h=0.1$ relative to the matching bends. The path recovers to full local length after the waves pass. The charge that actually crosses depends on the signed current. There is no permanent division of the surface into separately sealed halves.

## What remains to derive

The strip exhibits **local** settling. On the finite parent, a disturbance can [return](directional_flow_return.md). The earlier [closed optical pulse](release_packet.md) recurs exactly. Settling after such returns requires a physical account of how energy spreads into the parent and other fields, including any energy that comes back into the local region. Norman's general settling principle remains a requirement beyond the strip.

Compare two outcomes on this same continuous skin. In one the seed remains engaged and the differential forms around it again. In the other the contact fails and its energy can return to the electromagnetic field. Track the charged occupation, current, work, angular momentum and any surviving pattern through recovery. A settled patch by itself cannot tell the two outcomes apart.
