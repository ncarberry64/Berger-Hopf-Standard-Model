# Which parts of the shared BHSM response can we determine?

[System picture](BHSM_SYSTEM.md) · [Reproduce the research](BHSM_CONTINUE.md) · [Calculation record](../artifacts/systems/shared_response.json) · [Open physical requirements](../artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json)

**A particle, a patch of matter and a galaxy can each reveal something about their surroundings while leaving much of the surrounding state unknown.** To find out how much, specify a measurement, work backward to the smallest response that determines it, then calculate forward and try to change the answer without changing the inputs. A successful counterexample tells us exactly what another measurement or derivation must resolve.

This develops Norman’s question about how a persistent pattern changes its environment and receives a response. The [common action](../theory/ae4_stratified_dirac_zeta_induced_owner.md) motivates asking whether several effects can be derived together. The following results identify concrete tests of that idea in the existing descriptions. The clocks, states and response coefficients still have to be matched before making a single physical prediction.

[Continue with mass, magnetism, inertia and gravity](BHSM_ENVIRONMENT.md) for the next comparison using the results below.

## What we learned

| Question | Answer from existing inputs | What could still distinguish the possibilities? |
|---|---|---|
| Can a finite interface hide the response of its far boundary? | At the saved negative-axis probe the reconstructed scalar map transmits almost the entire change across the full reference interval. | Compare the returned derivatives in both chiralities. Changing only the second terminal derivative escapes two lower-order tests. |
| Can a geometric change explain the historic charm adjustment? | Even two free common coefficients leave at least one ratio off by a factor of $2^{6/11}$ or more. | Derive the interaction specific to the affected sectors. |
| Can the magnetic signal resolve a mass change that one mass relation misses? | Yes for the isolated local two-loop coefficient. The two responses together distinguish both geometric directions. | A separately changing transverse vertex can mask that effect. Compute the normalized vertex independently. |
| What could we learn about a neutral state that leaves the source? | Two short-time loss coefficients leave the reachable dimension ambiguous. On the saved chain a far-slot appearance coefficient resolves it. | Identify the physical source and detector with those slots, and establish the evolution law. |
| Can motion reveal energy returned to matter? | The same stress tensor links inertia to expansion work. The saved cell's energy exchange follows even with three unknown stress components. | Shear can expose an unmeasured off-diagonal stress. A diagonal probe resolves the example. |
| Can motion predict light bending? | In the restricted spherical model three motion samples fix a shape scale. Three optical samples then constrain a fourth. | Even ideal exterior observations cannot distinguish two explicitly different interiors. The test needs independent geometry and observations. |

## Work backward first

In the [event equations](../src/bhsm/interface/ae4_mixed_event_response.py) the excitation $q$, environment $c$ and constraint multiplier $\lambda$ obey

$$
Pq+Bc+C^\dagger\lambda=-j,\quad B^\dagger q+Lc=0,\quad Cq=d.
$$

When the retarded solve exists the returned term is $-BL^{-1}B^\dagger q$. Retaining all three equations can answer a narrower question even when a complete inverse is unavailable.

Let $Ax=b$ collect the real equations on a common domain and let $W x$ be the requested readings. Split complex equations into real and imaginary parts first. Assume consistency. For weights $w$ the answer $w^T W x$ is fixed exactly when $A^T y=W^T w$ has a solution. Then the answer is $y^T b$. Otherwise some $h$ satisfies $A h=0$ and $w^T W h=1$. A whole line of equally compatible inputs changes that reading. This test concerns the supplied linear equations. Additional constraints can restrict the line.

The [exact calculation](../src/bhsm/systems/observable_response.py) keeps the row operations. For a reduction $G$ satisfying $AGA=A$, the columns of $I-GA$ span the remaining freedom. The left nullspace of $W(I-GA)$ gives **all** determined combinations, including differences of readings that are individually unresolved. A certificate also bounds the effect of equation residuals by $\|y\|_1\epsilon$ when every row error is at most $\epsilon$ in the stated units. Operator uncertainty, state existence and continuum limits require their own estimates.

For two perturbations, the unknowns are $(x,x_u,x_v,x_{uv})$. In the last equation keep $A_{uv}x+A_v x_u+A_u x_v+A x_{uv}$. Apply the same rule to the moving observation. Even a fixed first-order observation can miss a mixed response. Tests compare this unreduced method with the existing forward event solve, including a moving constraint, child return and multiplier. This code is for small exact projections. It selects no physical history or gauge.

## Reuse the saved finite boundary response

The [factorized map](../src/bhsm/interface/ae4_current_c2_factorized_hs_calderon.py) advances a terminal value $L$ by $(c+aL)/(d+bL)$. Here $c=t b$ with $t=-z>0$. Reversing the superpotential exchanges $a$ and $d$. Thus replacing $L$ by $t/L$ and reversing the superpotential sends the output $M$ to $t/M$. The relation survives composition in the same segment order, with zero and infinity exchanged. Since $W_i(H)=\sigma\lambda e^{-x_i}+Hp_i$, reverse both the chirality $\sigma$ and scalar argument $H$.

Write $m=M_\sigma(0,H)$, $D=t/M_{-\sigma}(0,-H)$ and $Y=M_\sigma(L_1,H)$ for one fixed positive reference load $L_1$. The entire finite map follows from these three values because each segment is fractional linear.

$$
h=\frac{Y-m}{L_1(D-Y)},\quad
M=m+(D-m)\frac{hL}{1+hL},\quad
L=\frac{M-m}{h(D-M)}.
$$

These formulas hold through the second derivative in $H$ by ordinary product and quotient rules. The [implementation](../src/bhsm/systems/boundary_response.py) carries all three entries as exact rational numbers on the stored decimal data and preserves the original binary64 reference load. It can return a new response or infer what load and variations an assumed response requires. If two channels are claimed to share the very same terminal jet, invert one and forward it through the other. A mismatch rejects that shared-input hypothesis on this domain.

**Forward check.** On the 1,222-segment fixed geometry at $z=-1$ the 12 saved load, mixed and second-load derivatives omitted from the reconstruction agree to better than $10^{-37}$ relative on the records. Three other spectral probes check only the reciprocal identity, separately at each frequency. Their largest relative discrepancies for value, first derivative and second derivative are about $7.2\times10^{-60}$, $1.8\times10^{-41}$ and $2.71\times10^{-17}$. The precision of a stored decimal string can exceed the agreement between calculations.

**Consequence.** Since $h>0$ and $D>m$, the slope $(D-m)h/(1+hL)^2$ decreases on $[0,L_1]$. The exact reconstructed maps satisfy $|\partial_L M-1|<1.2\times10^{-19}$ there in both chiralities. At fixed lower derivatives this same slope multiplies a change in the second terminal derivative. Therefore an omitted downstream variation cannot generally be justified by attenuation in this finite core. These are algebraic bounds for the archived approximations. They carry no enclosure of the actual moving history.

The [canonical stop](../theory/ae4_current_c2_canonical_stop_domain_bridge.md) already specifies its own Friedrichs endpoint. No free load is added there. The finite reference interval concerns a different boundary question. Neither this interpolation nor the Dirichlet limit identifies the numerical cutoff with the physical stop.

## A joint mass and magnetic test

Use the [retained mode assignments](../artifacts/systems/baseline.json) and the [bare ratios](frozen_predictions.md). Write $-\log r_i=A_i x+B_i y$ with $A_i=k_i(k_i+2)$ and $B_i=(k_i-2j_i)^2$. In the historical model $x=1/(4\pi)$ and $y=x(a^2-1)$. Here we give the common mechanism extra freedom by letting both coefficients vary independently as a diagnostic.

| Ratio | $A_i$ | $B_i$ | Weight on log up/top | Weight on log strange/bottom |
|---|---:|---:|---:|---:|
| Muon/tau | 35 | 1 | 1/64 | 265/384 |
| Electron/tau | 99 | 9 | 9/64 | 219/128 |
| Charm/top | 48 | 36 | 9/16 | −13/32 |
| Up/top | 120 | 64 | 1 | 0 |
| Strange/bottom | 48 | 0 | 0 | 1 |
| Down/bottom | 80 | 16 | 1/4 | 25/24 |

The final columns express any bare log ratio as a combination of two other bare logs. They leave four independent checks without choosing either coefficient. No measured mass enters. The labels denote response weights before physical corrections.

**Sharp historical test.** The contrast $(0,104,438,-261,0,0)$ annihilates both geometry columns. In units of $\log 2$ the historical proposal to halve charm/top alone changes the negative log vector by $(0,0,1,0,0,0)$. The absolute contrast of the discrepancy is 438. By the triangle inequality the maximum absolute discrepancy is at least $438/(104+438+261)=6/11$. The formal shifts $(\Delta x,\Delta y)/\log 2=(-1/132,1/44)$ attain this bound, as verified by the [exact calculation](../src/bhsm/systems/shared_response.py). The best possible largest multiplicative discrepancy in this relaxed class is $2^{6/11}\simeq1.45948$. This uses only the historical change rule. The witness is a mathematical control and does not update a BHSM coefficient. The earlier [charged-only comparison](systems_mass.md) tests a different hypothesis against different inputs.

**Two observations working together.** Set $t=\log(\mu/e)$, $u=\log(\mu/\tau)$ and $R=-t-8u-54/\pi$. Within the common family response,

$$
\delta t=64\delta x+8\delta y,\quad
\delta u=-35\delta x-\delta y,\quad
\delta R=216\delta x=\tfrac92\delta[-\log(s/b)].
$$

A change of shape at fixed $x$ escapes $R$ entirely. For the isolated local muon two-loop coefficient the [charged calculation](lepton_response.md) gives $\delta C_{2\mu}=w_{\mu e}\delta t+w_{\mu\tau}\delta u$ at fixed charge. The determinant for the pair $(R,C_{2\mu})$ is $216(8w_{\mu e}-w_{\mu\tau})>549.79$ at the retained tree ratios. At fixed $R$, an infinitesimal coefficient uncertainty $\epsilon$ allows at most $0.39288\,\epsilon$ uncertainty in $y$ in this restricted test. An independent transverse contribution can exactly conceal that change. The full three-lepton response therefore needs the kinetic and transverse projections on the same normalized states. No magnetic measurement or pole has been inserted.

The [neutral calculation](neutral_response.md) applies the same question to electron capture. On the historical three-slot chain, survival loss through fourth order cannot tell two reachable dimensions from three. A fourth-order appearance coefficient in the far slot separates them and recovers both squared edge strengths, $1/9$ and $1/36$, in the example. The third slot has no assigned detector flavor. A physical propagation law must supply the weak-source map, clock and response.

## From motion of matter to energy exchange

Use one instantaneous rest frame, $c=1$, a homogeneous cell, and the same contents in both accounts. The [boost identity](systems_matter.md) gives $B=E I+\Sigma$ with $E=V\rho$ and integrated spatial stress $\Sigma$. Use this as an instantaneous tensor. Identifying it with a measured boost for a genuinely evolving open system requires controlling simultaneity, surface fluxes and supports.

For uniform symmetric deformation rate $D$, $\dot V=V\,\mathrm{tr}\,D$. With stress work $\Sigma:D$ and net signed inflow $F$ excluding internal release $Q$, the work balance gives

$$
Q+F=\dot E+\Sigma:D=V\dot\rho+B:D.
$$

An instrument returning $n^T B n$ supplies one symmetric row $nn^T$. **The work is determined precisely when $D$ lies in the span of those probe rows** for otherwise unrestricted symmetric stress. Sufficiency follows by linear combination. For necessity the part of $D$ perpendicular to the span is an invisible stress perturbation that changes the work by its squared norm. A constitutive law could restrict these perturbations further.

In the saved cell, $V=2,\rho=3,\dot\rho=0,\dot V=1,F=1$. The three diagonal responses are all 8. With $D=I/6$ they imply $Q=3$ regardless of the three off-diagonal entries. This independently recovers the [saved exchange](../src/bhsm/systems/cycle.py). Now also set $D_{xy}=D_{yx}=1/4$. A change $B_{xy}=B_{yx}$ by 2 changes the required release by 1 without changing any axis reading. The additional unnormalized direction $(1,1,0)$ with reading 20 fixes $B_{xy}=2$ and $Q=4$. These are dimensionless controls. No expansion law or core clock is inferred.

The [motion-to-light calculation](metric_response.md) likewise removes unknown gains and offsets from the restricted spherical exterior. Three synthetic motion readings determine the normalized scale. With the first three optical readings this predicts an interval for a fourth and rejects a changed optical scale in the control. Yet two sources with different mass fractions inside half radius have identical exterior signals. The pressureless exterior approximation cannot receive the cell’s shear term without a new metric calculation.

## What a successor should request

| Release questions | Reuse now | First information still to establish |
|---|---|---|
| 1–3 • History and action | Endpoint rules, boundary transport, coupled first and mixed projections | Physical common state, moving domain and all interacting blocks. The continuation remains paused. |
| 4–10 and 14 • Spectrum, couplings, scale and moments | Projected derivatives, four family checks, mass–magnetic test, neutral moments | Normalized physical poles and current, interaction corrections, weak map, scalar and scale matching. Verify actual coefficients as well as scale identifiers. |
| 11–13 and 15 • Particles, rates and exclusions | Conserved currents, source labels, explicit invisible directions | Bound states, remaining spectrum, all accessible channels and normalized amplitudes. An invisible direction is not an excluded particle. |
| 16–18 • Benchmarks and release | Conditional tests and rejection controls | Independently frozen physical forecasts and genuine comparisons before release. No reserved observations were used. |

Start with one state variation shared by the inverse particle response and electromagnetic current. Compare the two relative pole shifts, the moving charge normalization and the independent transverse contraction. A change that survives only in the transverse part cannot be diagnosed by mass ratios alone. For other sectors the quantity that must be shared is the physical history and action with an explicit map to the relevant source. One numerical response coefficient has no automatic meaning across particles, matter and cosmology.
