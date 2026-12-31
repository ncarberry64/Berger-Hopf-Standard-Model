# Which end of a transition does the enclosure see?

[Overview](BHSM_DIFFERENTIAL.md) · [Spin](differential_spin.md) · [Gauss test](differential_charge.md) · [Calculation](../src/bhsm/systems/differential_link.py) · [Tests](../tests/test_systems_differential_link.py)

The persistent pattern has two distinct readings. The actual signed local density is neutral. A transition connecting two separated regions can transform like a charged spinor at one end. The second statement identifies what would have to be isolated, without assuming that isolation occurs.

## Keep both ends in the calculation

Let $u$ be the added spinor and $v$ the removed one. The signed density is $\Delta=uu^\dagger-vv^\dagger$. The transition is the rank-one operator $X=uv^\dagger$, unique up to an overall phase given the two projectors. It is useful precisely because it retains the two ends. For a trial enclosure let $a,b$ be the inclusion indicators of the added and removed endpoint. Compare the internal action on the part inside, holding the other end fixed. With the adopted electron sign and spin generator,

$$
 X\longmapsto e^{i(b-a)\alpha}U(\theta)^a X(U^\dagger(\theta))^b,\qquad
 \mathcal J_k X=a\,S_k X/2-b\,X S_k/2 .
$$

This is an internal symmetry probe. It is not a literal discontinuous rotation of the background. A gauge-invariant separated charge needs an accompanying electric field.

At $2\pi$, the rotation character is $(-1)^{a+b}=(-1)^{b-a}$. When only one end is included, $\sum_k\|\mathcal J_k X\|^2=3/4$ in unit Hilbert–Schmidt norm. Its axial expectation is about $-0.499275$ for either choice, yet the charges are opposite. When both are included the transition has even rotation parity and charge zero. The sign under rotation and the sign of electric charge answer different questions. This equality uses the supplied electron representation. It supplies no general spin–charge rule for every BHSM field.

## How much of the transition spans the cut?

Use the same folded unit probability $P$ on both ends of the kernel, with $p_c=\int_0^cP$. The squared operator norm here means the **Hilbert–Schmidt** norm squared. Projecting the ket inside and the bra outside gives $p_c(1-p_c)$ by factorization. Reversing the two gives the same value. At $c=\pi/8$ the inner weight is 0.673201 and each crossing weight is 0.220001. Requiring the second end beyond $\pi/4$ reduces each weight to 0.026830. The two orientations carry opposite local charge characters.

These are exact statements about the projected kernel, with numerical integrals for the given profile. The norm weights are not counts of particles or measured probabilities. A signed difference of one-body projectors does not specify the physical joint state of the environment. Localizing a charged end must also respect the energy and momentum constraints.

## A conditional cost if both ends are resolved physically

As a separate test, suppose configurations are resolved into ordered endpoints with the factorized norm weights and Gauss law holds in each configuration. At a cut the required unit flux is the difference of the inclusion indicators. Its mean vanishes and its **mean square** is $2p_c(1-p_c)$. For $N=(64\pi^2/3)R$, the folded [angularly averaged electric energy](depth_local.md) therefore requires at least

$$
 \int_0^{\pi/2}\frac{2p_x(1-p_x)}{2\zeta N\Lambda\cos^3 x}\,dx
 \simeq 0.00112218\quad \text{in }rH.
$$

Integrating over the cuts in either order gives the same bound. A separate endpoint-pair sum checks the normalization. The 24 and 40 mode values differ by about $10^{-9}$. This lower bound is 2.78 times the larger saved disturbance **if that is the only available energy**. The trial assumes definite conditional fluxes. It is distinct from the energy of the mean charge, from the [single signed source split](differential_charge.md), and from the cost of a unit plateau across a prescribed collar. These costs cannot be added.

The full system would have to create and maintain the separation, give the correct sign to a local state, supply its radial field and return the opposite charge to the environment. The existing common probability produces no such separation dynamically. Correlated endpoints or angular localization would change the energy test.
