# What work and pressure come with the return current?

[Study](BHSM_MIXED_FLOW.md) · [Saved section test](spike_contact.md) · [Inverse field](redistribution_current.md) · [Calculation](../src/bhsm/systems/mixed_stress.py) · [Tests](../tests/test_systems_mixed_stress.py)

**Opposite charges moving in opposite directions can carry current even when their momenta cancel. Their pressures add.** For one positive-mass interpretation of the previously constructed counterstreams, the returning field supplies less than one fortieth of the kinetic energy they would need starting from rest. The result identifies a required reaction in this example. It does not assign a mass or a classical transport law to the intrinsic electric twist of the excitation.

## Conditions and units

Reuse the angular conformal frame, unit three-sphere with normalized spatial mean, and first fast reversal of the [saved inverse family](redistribution_current.md). The field returns and the winding stays defined throughout this family. The task here is to supply its extra electric current $J$ after subtracting the four charged legs. The density and flux of each carrier are measured in absolute units of the same charge. Count only additional carriers in the following inventory.

Consider a **conditional massive carrier test**. Suppose the extra charge is carried by future timelike populations with positive kinetic stress. In an orthonormal frame let $n_i$ be the absolute charge density per normalized comoving volume, $s_i=\pm1$ its sign, $u_i$ the velocity and $\Gamma_i=(1-|u_i|^2)^{-1/2}$. Each component can be a narrow velocity bin. The conformal rest energy per absolute charge is $\mu_i=m_i R/|q_i|$, where $R$ is the angular radius. For numerical inequalities take $\mu_i\ge\mu_*=0.00044$ at the measurement. This uses the lower edge of the earlier [mass scale comparison](redistribution_current.md#bound-the-whole-occupied-pair-on-the-whole-sphere) as a test value. No equality of the new carriers and the saved particles is assumed. The numerical cost scales with the chosen floor.

This calculation does not apply a positive kinetic tensor to the signed reference deficits, a polarization current, the geometry itself or a quantum stress with indefinite subtraction. The transfer to a microscopic carrier model would have to be established separately.

## Pressure from the same populations

The timelike momentum per absolute charge is $\mu_i\Gamma_i(1,u_i)$. Its flux gives the following conformal quantities, using the number per slice rather than a rest-frame number density.
$$
 J=\sum_i s_i n_i u_i,\quad
 K=\sum_i n_i\mu_i(\Gamma_i-1),\quad
 P=\sum_i n_i\mu_i\Gamma_i u_i,\quad
 T=\sum_i n_i\mu_i\Gamma_i\,u_i\otimes u_i .
$$
Here $K$ is kinetic energy above rest, $P$ is momentum and $T$ is spatial kinetic stress. Equivalently varying the mass-shell energy with the spatial metric at fixed canonical data gives the same kinetic stress. For the [symmetric split](spike_contact.md#a-constructive-test-with-two-opposite-charge-streams), $n_\pm=(M\pm\sigma)/2$ with extra signed density $\sigma$ and $u_\pm=\pm J/(M\pm\sigma)$. With equal masses $\mu$,
$$
 P=\frac{\mu}2(\Gamma_+-\Gamma_-)J,\qquad
 T=\frac\mu2\left[\frac{\Gamma_+}{M+\sigma}+\frac{\Gamma_-}{M-\sigma}\right]J\otimes J .
$$
At $\sigma=0$ this gives zero momentum with nonzero stress for $J\ne0$. The stress is measured on the angular slice. It gives neither a normal pressure across the higher-dimensional parent nor the total traction after all other fields are included.

At the **end** of the cycle the stress has a further constraint. For this cold split even unequal masses give the same principal axis $e=J/|J|$ up to sign. The [saved twist and current bounds](spike_knot.md#test-the-local-direction-before-averaging) give, where $p=|\nabla t|\ge1/8$,
$$
 e\cdot\operatorname{curl}e
 =\frac{J\cdot\operatorname{curl}J}{|J|^2}
 <\frac{-7}{(4+8\cdot0.00402)^2}<-0.43 .
$$
Changing $e$ to $-e$ leaves this scalar unchanged. If the kinetic term alone supplied positive normal pressure and zero tangential traction on an open spatial contact patch in this region, the normal would have to align with $e$. The pullback of its one-form $e^\flat$ to that patch would vanish. Its exterior derivative would then also vanish on the tangent plane, contradicting the displayed twist. A compensating shear, non-collinear velocity spread or other material and field stress would be needed. This is a test of a smooth patch within the angular slice. Other embeddings, histories and stress tensors require their own balance.

## Cost at the first fast quarter

Write $\tau_*=1/(4n)\le1/48$ with $n\ge12$, $\nu=\nabla t/|\nabla t|$ off the two poles, and $N=\langle\sum_i n_i\rangle$. The [inventory calculation](spike_contact.md#a-constructive-test-with-two-opposite-charge-streams) integrated the absolute **mean normal** current at every latitude. Thus even the projected magnitude satisfies
$$
 85.30 < \langle |J\cdot\nu|\rangle
 \le \langle\sum_i n_i|u_i\cdot\nu|\rangle .
$$
Let $x=85.30/N$ and $\Gamma(x)=(1-x^2)^{-1/2}$. The functions $\Gamma(x)-1$ and $x^2\Gamma(x)$ are convex and increasing for $0\le x<1$. Replacing each speed by its absolute normal component only lowers the costs. Jensen's inequality with the absolute charge measure gives
$$
 \langle K\rangle>\mu_*N[\Gamma(x)-1],\qquad
 \langle T_{\nu\nu}\rangle>\mu_*N x^2\Gamma(x).
$$
Both right sides decrease as $N$ increases, since a convex cost vanishing at zero has nondecreasing cost per unit speed. The saved longitudinal example at $n=12$ used $N<89.38$. For any realization with $N\le89.38$ the charge-weighted absolute normal speed therefore exceeds 0.95435, the mean kinetic energy exceeds **0.09234** and the mean normal kinetic stress exceeds **0.11992**. Different current distributions at the same inventory cannot lower these bounds. The kinematic stock is an example, not an inventory cap built into BHSM.

## Work the field can actually supply

In the [saved conformal normalization](redistribution_current.md#settle-the-pressure-current-and-charge-accounts), the work up to $\tau_*$ on these extra carriers is
$$
 W_E=\int_0^{\tau_*}\langle J\cdot D\rangle d\tau
 =U_\gamma(0)-U_\gamma(\tau_*)-\int_0^{\tau_*}\langle j_{\rm legs}\cdot D\rangle d\tau.
$$
The initial field energy is $d^2/(48\pi^2)$ with $d\le1$, and the final energy is nonnegative. The prescribed transverse amplitude has magnitude at most $1/2$. From $|g|\le1$, $|h|\le4/3$ and the cosine factors of the field, $|D|\le(7/3)/(24\pi^2)$. The same leg estimate gives $|j_{\rm legs}|\le4\tau+0.00402$. Hence
$$
 W_E\le\frac{1}{48\pi^2}+
 \frac{7\,\tau_*(4\tau_*+0.00402)}{72\pi^2}<0.00213 .
$$

Use a closed inventory with no particle creation, nondecreasing conformal rest masses along the paths and the saved spatially homogeneous angular dilation. Fixed physical masses satisfy this restriction during the first quarter. Differentiating $\sqrt{|\mathbf p|^2+\mu_i^2}-\mu_i$ along a trajectory gives electric power, other force work and the term $\mu_i'(\Gamma_i^{-1}-1)\le0$. Here $\mathbf p$ is mechanical conformal momentum per absolute charge on the unit comparison sphere. Parallel transport preserves its norm and the magnetic force is perpendicular to velocity. Consequently for $N\le89.38$,
$$
 \langle K(0)\rangle+W_{\rm other}>0.09234-0.00213=0.09021.
$$
Initial opposite motion can supply an energy reserve even when bulk momentum is zero. A decreasing mass, inflow across an extra boundary, or a responding spatial metric can also change the account. Each would require its own dynamics and opposite reaction. For a cold start with only electric work and the stated assumptions, $\Gamma(x)-1\ge x^2/2$ further requires $N>\mu_*85.30^2/(2\cdot0.00213)>751.5$. This is only necessary.

For the **purely longitudinal field** even unlimited initially resting, pressureless carriers accelerated solely by its Lorentz force face a direction obstruction. The magnetic field vanishes and $D$ is parallel to $\nabla t$. The integral curves of the normalized gradient are great-circle meridians. A carrier launched from rest stays in a meridian, so every current is parallel to $\nabla t$ away from the poles. Such a scalar weighted gradient has zero local twist. It cannot reproduce the saved extra current at the endpoint. Inherited motion, intrinsic orientation and non-electric forces can change the conclusion.

These are tests of a specific proposed carrier reading. The winding-preserving trajectory supplied its extra current by construction. None of these bounds establishes that the intrinsic excitation must follow that trajectory or that BHSM has to create a large number of particles.
