# How much of the flow can change along one history?

[Reciprocal flow](BHSM_RECIPROCAL_FLOW.md) · [Orbit coordinates](timing_orbits.md) · [Earlier inventory test](formation_inventory.md) · [Matched population](../src/bhsm/systems/contact_population.py)

**Conditional result.** On the smooth collisionless comparison, a given complete transport history has at most one stationary directional intensity of the tested type at the specified stress. The individual rays need not return in phase. Knowing the resting stress and the conserved three-quarter moment alone still leaves distinct possible preparations.

## A control the scalar inventory cannot distinguish

Use the [saved optical convention](electron_sky.md). Write $P$ for canonical momentum magnitude, $X=p_\phi/P,\ Y=p_\psi/P,\ p=X+Y,\ q=X-Y$. The average on the orbit square uses independent uniform $p,q$ on $[-1,1]$. The passing intensity $I$ is an optical model variable. Keep fixed the two charged occupations, electromagnetic fields, metric and every local stress component.

Use the lowest degree invisible odd correction depending only on $q$,

$$
 I_d=I+d P_3(q),\qquad P_3(q)=(5q^3-3q)/2.
$$

At each position $q$ is a unit-axis projection on the sky, so this degree-three harmonic changes no zeroth, first or second moment. Reversing all velocities reverses the correction. All velocity-even readings **linear in the intensity** agree, including the fourth moment in the instantaneous shear response. The third moment changes by $\langle P_3(q)(I_d-I)\rangle=d/7$. Reflection $p\mapsto-p$ is preserved.

Set $A(d)=\langle I_d^{3/4}\rangle$. The saved Chebyshev bounds give $I>259$ on the square. On the bracket $0\le d\le0.9(\text{bath}-\text{bound})$, $A''(d)=-3\langle I_d^{-5/4}P_3^2\rangle/16<0$. The secant $(A(d)-A(0))/d$ with its derivative limit at zero starts positive and ends negative numerically. Strict concavity gives at most one positive match. At 64 and 128 Gauss points per variable the nonzero root is $d\simeq75.17875545$. The lower bound on the corrected intensity exceeds 184. Both normalized inventories are about 0.9998254315. Positivity follows from the coefficient bound. The root and signs are floating-point results. No growth rate, particle mass measurement or feedback target enters this construction.

## What a reversible history preserves

Assume a **finite smooth invertible canonical evolution** $F$ of the entire punctured cotangent bundle of the reference three-sphere. Its possibly time-dependent Hamiltonian is homogeneous of degree one in covector, as in the [optical calculation](coupled_rays.md). It acts on complete rays with no splitting or transfer into another sector. Both endpoints use the same canonical reference. Write $\lambda$ for the tautological one-form. By Euler's identity, $\lambda(X_H)=H$, so $\mathcal L_{X_H}\lambda=d(\lambda(X_H)-H)=0$. Hence $F^*\lambda=\lambda$.

Write $P'=\alpha P$ with $\alpha>0$ independent of $P$. The invariant occupation gives $I'\circ F=\alpha^4 I$ by changing variables in $\int P^3 f\,dP$. Consequently the auxiliary Hamiltonians

$$
 K=P I^{-1/4},\qquad K'\circ F=K
$$

have conjugate flows. This construction assumes strictly positive brightness. Its flow parameter is a mathematical device, with no identification as proper time or a clock inside the core. It retains more information than the phase volume or the inventory.

## Why the stationary endpoints are rigid

Take one endpoint to have positive polynomial $I(p,q)$, even in $p$, with genuine dependence on both variables. Let the other intensity be a smooth function of $p,q$. The saved and control profiles meet these conditions. Their stress fixes $\langle qI\rangle\simeq-10$, $\langle pI\rangle=0$ and $\langle P_2(p)I\rangle\simeq-9.99472$.

On the open diamond $|X|+|Y|<1$ the [three angles](timing_orbits.md) are $(\tau,\alpha_1,\alpha_2)$ with actions $J=(P,PX,PY)$, so $\lambda=J\cdot d\theta$. Write $W=I^{-1/4}$. The three frequencies of $K$ are
$$
 \left(W-pW_p-qW_q,\ W_p+W_q,\ W_p-W_q\right).
$$
A resonance identical in the actions with integer coefficients $(k,l,m)$ would imply
$$
 4kI+(kp-l-m)I_p+(kq-l+m)I_q=0.
$$
The highest homogeneous degree $D$ has coefficient $(4+D)k$, forcing $k=0$. The remaining two derivatives have opposite parity in $p$ and neither vanishes identically. Thus $l=m=0$. Each nontrivial resonance occupies a polynomial zero set. Off their countable union the auxiliary flow is dense on its three-torus.

The final actions pulled back by $F$ are constant along each initial auxiliary orbit. Density and continuity make them constant on each of those tori, then on every regular torus. A diffeomorphism cannot send an embedded three-torus into a lower-dimensional limiting fiber. Its restriction onto a regular target torus is open and compact, hence onto. On the connected interior the induced map $M$ of the cycle lattice is constant. Integrating $F^*\lambda=\lambda$ around all cycles gives $J=M^T J'$. The linear action map preserves the closed cone by continuity and surjectivity.

There is a half-period identification. In units of $2\pi$ the angle lattice is $\mathbb Z^3+\mathbb Z(1,1,1)/2$ because adding $\pi$ to all three angles leaves the point and its tangent unchanged. The dual lattice consists of integer triples with even sum. The primitive extremal rays of the action cone are $(1,\pm1,0)$ and $(1,0,\pm1)$. The lattice automorphism permutes them and preserves the relation that opposite pairs have equal sums. It follows that $P'=P$ and $(X',Y')$ is a signed permutation. On $(p,q)$ this is also a signed permutation.

At the required stress the first moment vector $(0,-10)$ fixes $q$, leaving only the optional sign of $p$. The intensity is even in $p$. Thus **the entire endpoint intensity must agree**. In particular the matched control above and the original cannot be connected by such a history, even through nonsymmetric intermediate geometry. Two reversible histories from a common full initial preparation could be composed by inverting the first. They therefore cannot reach the two different target profiles either.

A return preserving the actions after the optional discrete symmetry can still send $\theta$ to $\theta+\delta(J)$. Symplecticity requires a symmetric derivative of $\delta$ and homogeneity permits dependence on the ratios. For example, a degree-one generating Hamiltonian $P X^2$ gives an action-dependent translation of angles. This illustrates permissible phase differences. It supplies no new physical Hamiltonian or proof of a self-consistent orbit.

## Scope of the result

A disturbance can leave the stationary family. Its angular harmonics can grow while the transport invariants remain exact. This argument neither chooses the initial state nor forces a return. It does not apply without further proof to weak or infinite-time limits, noninvertible mixing, discontinuous reflection, production, absorption, or a law in which local contact changes the occupation. The [earlier inventory bounds](moving_momentum.md) have their own, partly broader hypotheses. None of these optical invariants is postulated for Aether itself.
