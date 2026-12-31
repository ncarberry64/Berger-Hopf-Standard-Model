# Can the initial flow supply the equilibrium pressure?

[Evolving parent](BHSM_EVOLVING_FLOW.md) · [Resting solutions](equilibrium_junction.md) · [Calculation](../src/bhsm/systems/formation_inventory.py) · [Tests](../tests/test_systems_formation_inventory.py)

**Even after allowing for the energy of the seed, the two saved launch controls cannot supply the pressure pattern of either loaded equilibrium by closed elastic transport at the same ray energy.** This test allows the parent to evolve and exchange both angular momenta with the flow. It uses two finite positive completions of the initial disturbance. The stored histories alone do not determine the entire distribution.

## Follow the moving paths

At the two endpoints use canonical optical momentum magnitude $P$ on the same reference sphere and normalized phase measure $d\mu=dy\,d\Omega_v/(4\pi)$ after angular position averaging. Retain all positions and directions when the state is asymmetric. The conformal parent scale can vary. In local proper variables the position volume gains $S^3$ while the intensity raised to the three-quarter power gains $S^{-3}$. Thus a change in $S$ alone leaves their product unchanged.

Apply the [optical transport inequality](preparation_orbits.md#work-bound-for-just-the-inherited-orbit-pattern) without the restriction to one cyclic angle. A homogeneous Hamiltonian transports canonical volume $P^2dP\,d\mu$ and occupation. If $P'/P=\alpha$ then $d\mu'=\alpha^{-3}d\mu$ and the optical energy intensity $I=\int P^3 f\,dP$ becomes $\alpha^4 I$. The integral of $I^{3/4}$ is unchanged, including the work of a moving elastic reflector. A reciprocal split with probabilities independent of $P$ mixes the two incident occupations with equal crossing measure in the face frame. Concavity makes the integral nondecreasing. This requires complete paths, with no absorption, injection, loss or conversion into a separate sector.

The [finite launch controls](formation_contact.md#an-endpoint-bound-beyond-the-retained-linear-sky) have $I_0=C+ bY-dX$, where $C=144\pi^2$, $b=30$, and $d=30$ for the rigid launch or $80/3$ for the matched release. For the saved diamond measure $\langle X^2\rangle=\langle Y^2\rangle=1/6$ and $\langle XY\rangle=0$. Odd powers of $bY-dX$ average to zero. The negative even terms in the binomial expansion of $(I_0/C)^{3/4}$ have coefficients bounded in magnitude by $3/32$. With $r=\max(b,d)/C$ this yields

$$
 \left\langle(I/C)^{3/4}\right\rangle
 \ge \left\langle(I_0/C)^{3/4}\right\rangle
 \ge L=1-\frac{3}{32}\frac{b^2+d^2}{6C^2(1-r^2)}.
$$

For both controls $L>0.999986$. By concavity the final mean ray energy $E=\langle I\rangle$ must obey $\gamma E\ge\gamma C L^{4/3}>1.49997$. The [smooth comparison](circulation_streams.md#what-the-flow-costs) has $\gamma E=1.48628$. Its earlier use of $C$ as the reference for the combined system does not establish $C$ as a real initial ray reservoir. Therefore the energy comparison alone could be asking the rays to supply energy already assigned to the charged pair.

## Is the problem just the initial energy allocation?

Let $v$ be the component along $\phi$ on the inner side and $\psi$ on the outer side. Use the global pressure fraction $p=\langle v^2 I\rangle/E$. In either half the reference measure makes $|v|$ uniform on $[0,1]$. For every $0<t<1$, Hölder's inequality on $(I(1-tv^2)/E)^{3/4}(1-tv^2)^{-3/4}$ gives

$$
 \left\langle(I/E)^{3/4}\right\rangle
 \le B(t,p)=(1-tp)^{3/4}
 \left[\int_0^1(1-tv^2)^{-3}\,dv\right]^{1/4}.
$$

The integral equals $1/[4(1-t)^2]+3/[8(1-t)]+3\operatorname{atanh}(\sqrt t)/(8\sqrt t)$. Choose $t$ by $\int_0^1(v^2-p)(1-tv^2)^{-4}dv=0$. This gives the sharp bound for this one moment because an intensity proportional to $(1-tv^2)^{-4}$ attains equality. We do not assign this maximizing population to the parent. The other required stresses can only restrict the possible populations further.

Read the [saved coefficients](../artifacts/systems/joint_equilibrium.json) for all six positive trials. Only their even one-variable terms contribute to these two moments. Integrate the larger angular coordinate separately above and below $X^2=1/2$ on the inner side and use exchange symmetry for the outer side. Orders 32 and 48 and alternative completions agree within $10^{-12}$.

| Setting | $\gamma E$ | $p$ | $t$ | Upper bound $B$ | Necessary $E/C$ from either original launch |
|---:|---:|---:|---:|---:|---:|
| 4 | 1.397972 | 0.465982 | 0.291306 | 0.983002 | at least 1.02310 |
| 16 | 1.463200 | 0.362642 | 0.077353 | 0.999116 | at least 1.00116 |

Combining the inequalities requires $E/C\ge(L/B)^{4/3}$. For the original controls, the rays would have to **gain** at least 2.31% or 0.116% in optical energy to reach these directional fractions. This is a necessary work condition. Adding that energy would also change the equilibrium stress.

To separate the directional test from the seed's energy allocation, suppose the excitation is already funded and start the rays at the **final** mean $E$, keeping $b,d$ unchanged. The corresponding lower bounds on the normalized three-quarter moment exceed 0.999983 in both cases, above both ceilings. Rescaling the entire launch to the final mean also fails since that preserves its normalized moment. These comparisons alter only the initial ray budget and supply no replacement gravitational solution.

There is also a common pressure ceiling that avoids a separate optimization for every candidate. Write $A(t)=\int_0^1(1-tv^2)^{-3}dv$. For either equal-energy control, take the weaker bound $L_*=0.999983$ just obtained. From $L_*^4\le(1-tp)^3A(t)$ at $t=0.01$,

$$
 p\le\frac{1-(L_*^4/A(0.01))^{1/3}}{0.01}
 \simeq0.33738183 < 0.3374 .
$$

This ceiling of 33.74% applies whenever the endpoint meets those energy and measure assumptions. The pressure component is chosen in advance on each half. Its fraction measures integrated directional pressure divided by integrated ray energy, with an isotropic reference of one third.

The restriction applies to **any** population supplying those two endpoint moments under the stated transport assumptions. It is independent of how many turns are followed. A different initial population, a genuine volume or shape change outside the conformal endpoint comparison, an exchange of ray population with the seed or parent, or a different evolving target requires a new balance.

## A separate directional test for the smooth case

The smooth equilibrium has no special longitudinal direction selected by a contact. Use its known momentum distribution instead. Let $c(y)$ be the covariant first angular momentum density of the charged pair and field, in the original unweighted optical units. Local balance requires path moments $-c(y)$ in the first direction and $+c(1-y)$ in the second. For $g=(1-y)Y-yX$ this gives $\langle I g\rangle=2M$, where $M=\int_0^1 y c(y)\,dy$.

At fixed $y$, the label $g$ is the projection of a uniform unit vector onto a vector of squared length $b_y=y^3+(1-y)^3$. The angular mean of $(1-tg)^{-3}$ is $(1-t^2 b_y)^{-2}$. Since $0\le b_y\le 1$ and its spatial mean is $1/2$, the chord between its endpoints bounds the full mean from above. Taking $t=0.01$ as a numerical witness gives

$$
 \left\langle(I/E)^{3/4}\right\rangle
 \le (1-2tM/E)^{3/4}
 \left[\frac{1+(1-t^2)^{-2}}{2}\right]^{1/4}.
$$

For the archived smooth $E=1408.22356096$, **if $M\ge4$** the right side is at most 0.99998240. At that same energy the two finite launches have lower bounds of 0.99998581 and 0.99998730. This is an exact test conditional on the integral.

Estimate $M$ from the [56 saved momentum samples](../artifacts/systems/circulation.json) on the [original grid](../src/bhsm/systems/circulation_streams.py). Fits at degrees 8, 12 and 24 reproduce total momentum 5 to within $10^{-7}$ and give $M=4.64211486$, suggesting a ceiling of 0.99997555. A separate cubic spline check using the rounded coordinates agrees on $M$ to within $10^{-5}$. These are interpolation checks. They do not certify a bound on the unsampled profile. The [charged release calculation](formation_phase.md) also integrates the unrounded momentum on the stationary model's full quadrature grid, giving $M=4.64211486088$. This supports the condition for the finite model.
