# Forward time and the seed’s contact with spacetime

[Whole system](BHSM_SYSTEM.md) · [Connected skin](BHSM_CONNECTED_SKIN.md) · [Pressure and time](BHSM_RELAXATION.md) · [Calculation](../src/bhsm/systems/forward_contact.py) · [Results](../artifacts/systems/forward_contact.json) · [Resume](BHSM_CONTINUE.md#continue-with-forward-contact)

**Updated interpretation.** Norman’s [definition of the support ratio](BHSM_SUPPORT_PULSE.md) specifies that the seed leaves the gravity topology and comes back. Both changes are steps. The earlier clock calculation below describes the skin during an impact.

## Norman P. Carberry’s clarification

In BHSM, spacetime is continually moving forward. Wherever the geometry allows spacetime to interact with an electromagnetic seed on the gravity topology, the seed can be **held** or **forced down**. Norman specifies no intermediate attachment state and identifies the interaction with the fine-structure constant. The same skin remains connected and settles after disturbances.

This gives two outcomes for the seed. Pressure, current, the shape of the skin and how much energy has been transferred can vary continuously during the encounter. A seed remaining in place can still be interacting with moving spacetime. A later loss of attachment happens later in forward time. The direction of spatial transport can reverse. Time continues to advance.

In the [joint pulse](BHSM_CARRIED_SUPPORT.md) the seed leaves the gravity topology carrying the spacetime its geometry envelops at departure. Losing that link through stripping prevents the return. These equations place no clock inside the pure-energy seed.

## The clock on the skin

Reuse the connected strip at `369adbc6`, in units with signal speed one. In the stored orthogonal coordinates the induced metric on the regular skin is
$$
 d\sigma^2=l^2(-dt^2+ds^2)+dz^2,\qquad
 l=|X_s|=\sqrt{1-|X_t|^2}.
$$
Along a fixed skin label $d\tau=l\,dt$ in forward time. In the stored opposing collision at the center $l(t)=\cos F(t)$, where $F$ is the original even tangent angle. Thus $\tau(t)-\tau(0)=U(t)$ with $U$ the saved primitive of $\cos F$. This function is strictly increasing. At the isolated limiting pinch its derivative vanishes and the chart degenerates. The statement across that point is an integral limit. Every [positive-area control](BHSM_CONNECTED_SKIN.md#does-the-skin-have-to-reach-zero-area) has $d\tau/dt\ge\delta>0$ throughout.

This is a calculation for a particular skin observer. A moving contact can meet different labels. For a timelike path on the same regular sheet, $d\tau/dt=\sqrt{l^2(1-\dot s^2)-\dot z^2}$. Establishing which skin elements actually engage the seed requires its contact geometry.

For a central interval $[-h,h]$ compare the proper time and the proper area accumulated per label and per transverse width,
$$
 \Delta\tau=2U(h),\qquad A=\int_{-h}^{h} l^2\,dt.
$$

| Half interval $h$ | $\Delta\tau/(2h)$ | $A/(2h)$ |
|---:|---:|---:|
| 0.1 | 0.01561151 | 0.000437652 |
| 0.05 | 0.00392107 | 0.000027659 |

Near the limiting pinch $l(t)\sim3\pi t^2/2$, giving $\Delta\tau\sim\pi h^3$ and $A\sim9\pi^2 h^5/10$. The earlier [bounded charge transport](release_front.md) used $\int l I\,dt=\int I\,d\tau$ at the center. This explains why the old 1.56% bound is also a clock ratio for this observer. It changes with the interval. It provides no numerical determination of the fine-structure constant or capture probability.

## What changes between the incoming and outgoing measurements?

In the same fixed projected region the [relative flux calculation](release_front.md) gives the following results in the original strip units.

| Measurement | Approaching impact at $t=-0.1$ | Recovering at $t=+0.1$ |
|---|---:|---:|
| Central length factor | 0.04663730 | 0.04663730 |
| Central transverse velocity | −0.99891189 | −0.99891189 |
| Energy in the region | 0.06480714 | 0.06480714 |
| Transverse momentum | −0.06472216 | −0.06472216 |
| Net power into the region | **+1.16373828** | **−1.16373828** |

With the original label half-width $q(t)$ the window energy is $2q(t)$ and its rate is $2\dot q(t)$. The four equal quantities are even in time. Their smooth scalar combinations cannot make a simple sign-changing crossing at $t=0$. A rule depending only on these four readings would give the same result at the paired times. A rule that distinguishes the two phases needs additional information such as directed flow, contact orientation or the state carried forward from earlier contact. The measured power is transport through a window. It does not measure work done on a seed.

## How the fine-structure constant enters

The [authorized interface action](../theory/bhsm_owner_authorized_encapsulation_interface_action.md) assigns physical work to the interaction. The [regular surface term](capture_collision.md) supplies $\gamma=\alpha_{\rm FSC}/\ell^3$ at environmental scale $\ell$. Its contribution to the action over the central interval per unit label and width is $-\gamma A$ in consistent length units. The separate [coupling analysis](../theory/bhsm_fsc_encapsulation_constitutive_adjudication.md) keeps $\alpha_{\rm FSC}$ symbolic. A common overall multiplier cancels from an unforced equation. Likewise, if two competing contributions are both multiplied by the same positive number, their ordering is unchanged.

Norman’s two-outcome statement specifies the alternatives. A calculation of which one occurs must show how contact with moving spacetime distinguishes them. The [formation test](capture_collision.md#foresight-from-a-contact-that-can-hold) concerns onset of a local instability. It does not by itself specify whether an already engaged seed stays caught or is forced down. The interaction must also tell us what happens at exact balance without introducing a third persistent state.

## A check on any proposed switch

Follow one finite region around the encounter. Count the seed, the skin, electromagnetic energy and the rest of the local environment exactly once. If their total four-momentum is $P$ and the net incoming flux including boundary motion is $J$, then
$$
 P(t_*+\epsilon)-P(t_*-\epsilon)=\int_{t_*-\epsilon}^{t_*+\epsilon}J(t)\,dt .
$$
For bounded flux the right side tends to zero. An attachment label can change discretely while total energy and momentum remain continuous. Any finite jump in one contribution must be balanced by another contribution or an identified impulse. Apply the same accounting to signed charge and both angular momenta. A binary fate for the seed therefore permits energy to leave over a finite interval. It cannot supply an instantaneous radiation yield by itself.

The next test must compute the local interaction, the change in the seed’s state and the current from the same contact. For a return to the electromagnetic field the [previous work and angular balances](release_source.md) remain available. They are checks on the output, with no outgoing wave prescribed as a condition for attachment.
