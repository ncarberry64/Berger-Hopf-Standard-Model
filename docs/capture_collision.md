# Capture, collision and loss of the spacetime envelope

[Study](BHSM_CAPTURE.md) · [Established surface action](../theory/bhsm_covariant_bubble_interface_mechanics.md) · [Calculation](../src/bhsm/systems/capture_collision.py) · [Tests](../tests/test_systems_capture.py)

## Start with the right fine-structure constant

Norman's identification of the fine-structure constant with the hook has an existing mathematical starting point. The [BHSM interface action](../artifacts/action_extension/BHSM_COVARIANT_BUBBLE_INTERFACE_MECHANICS.json) assigns each regular worldvolume the density

$$
 S_\Sigma=-\int\gamma\,d\mu_h,\qquad
 \gamma=\alpha_{\rm FSC}\ell^{-m}.
$$

Here $\ell$ is the environmental length, $m$ the dimension of the worldvolume and $\alpha_{\rm FSC}$ the [symbolic constitutive reference](../theory/bhsm_fsc_encapsulation_constitutive_adjudication.md). There is no selected numerical value. The normal traction contains $\gamma K$ with oriented curvature $K$ and the interface has inertia from that same term. The [optical electromagnetic readout](capture_work.md) has its own normalization. Equating the two parameters requires a map of the physical field and its source onto the same interface.

The area law applies on the regular spacetime side. No length, pressure, clock or rest frame has been put inside the pure-energy seed. Loss of spacetime around the seed means losing the supporting contact in Norman's account. The local degeneration tested below is a possible way to reach the edge of regular interface evolution. It does not establish the loss of spacetime itself.

## Foresight from a contact that can hold

On the regular side let $B$ denote the constrained bulk stiffness, $J$ the surface Jacobi operator and $D$ the event drive in the [existing formation rule](../theory/bhsm_covariant_bubble_interface_mechanics.md). Where $K_0=B+\gamma J$ is positive, contact first becomes possible in this test at an oriented simple crossing of

$$
 \rho=\lambda_{\max}(K_0^{-1/2} D K_0^{-1/2})=1 .
$$

For a directed load $D=d\,ff^\dagger$, the threshold is $d_c=1/\langle f,K_0^{-1}f\rangle$. The affected shape is proportional to $K_0^{-1}f$. This follows by maximizing the squared overlap with $f$ at fixed restoring work. Equal total loading in two directions can therefore have different effects. At fixed bulk response and drive direction,

$$
 \frac{d\log d_c}{d\log\alpha_{\rm FSC}}
 =\frac{\gamma\langle w,Jw\rangle}{\langle w,K_0w\rangle},
 \qquad w=K_0^{-1}f .
$$

The sign depends on the shape, since curvature can make $J$ indefinite. If drive and resistance both scale with the same factor and there is no other term, that factor cancels from $\rho$. The coupling can set the work scale without specifying which path gets caught. The crossing still requires a regular carrier and compatible post-contact data.

For a held configuration test the **new** constrained stiffness, including the current and the parent's response. In a positive normal mode $I\ddot a+k a=f(t)$ initially at rest, the energy remaining after an isolated force is $|\int f(t)e^{i\sqrt{k/I}t}dt|^2/(2I)$. Direct integration gives this result. Both the direction projected onto the mode and the timing matter. Vanishing stiffness at formation, survival in this later environment and breakage under collision are three distinct conditions. No value of a seed fracture energy follows from the first crossing.

## Two collisions with the same energy and momentum

Use a flat local comparison with no net bulk traction. Extrude a two-dimensional spatial section curve uniformly along a straight transverse coordinate of width $W$ in three spatial dimensions. The resulting spatial surface has worldvolume dimension three. Work per width, ignoring edges. The area action reduces to the curve action times $W$. In orthogonal temporal gauge write

$$
 X(t,s)=[a(s-t)+b(s+t)]/2,\quad |a'|=|b'|=1 .
$$

The remaining straight coordinate is implicit. Primes are derivatives of the two curves with respect to their own length labels. Then $X_t\cdot X_s=0$, $|X_t|^2+|X_s|^2=1$, $\sqrt{-\det h}=|X_s|^2$. The area equation reduces to $X_{tt}=X_{ss}$ while the determinant stays nonzero. The conserved energy and momentum elements are $\gamma W\,ds$ and $\gamma W X_t\,ds$. This is an exact solution on the regular part of this comparison. It does not require spherical symmetry.

Let $L$ set the pulse length. In units of $L$ choose

$$
 g(r)=\tfrac\pi2(1-r^2)_+^3,\quad
 F(r)=g(r)-\arcsin[\sin(g(r-3))/2]-\arcsin[\sin(g(r+3))/2].
$$

Take $a'$ at angle $F((s-t)/L)$ and $b'$ at angle $\pm F((s+t)/L)$ to the original axis. The smaller shoulders make $\int\sin F=0$. The pulses have disjoint support at $t=-5L$. Relative to a straight strip spanning the same projected distance the total energy of either launch is

$$
 E_{\rm in}=\gamma WL\int(1-\cos F)\,dr
 =0.964614007885\,\alpha_{\rm FSC} WL/\ell^3 .
$$

The two longitudinal impulses cancel, and each transverse impulse is zero. Thus changing the direction of one bend preserves the incoming energy and total linear momentum. The profiles are explicit controls selected to resolve the first possible loss of regularity. They are not measured electron impacts.

If the two tangent angles are $A,B$, the area element is $\cos^2((A-B)/2)$. Matching bends have $|A-B|\le2\pi/3$, giving a lower bound of $1/4$ through the encounter. Opposing bends attain $|A-B|=\pi$ for the first time at $s=t=0$. The tangent vanishes and the local normal speed reaches one. For this particular family a smaller peak angle below $\pi/2$ cannot give the degeneracy. The dependence on $L$ precludes a universal nonzero energy threshold based only on this zero-thickness geometry.

## How much of the concentration is available?

At that first event take $|s|\le hL$ with $0<h\le1$ and use units $\gamma WL$. For opposing bends define

$$
 E_h=2h,\quad |P_h|=\int_{-h}^h\sin F\,dr,\quad
 S_h=\int_{-h}^h\cos F\,dr,\quad M_h=\sqrt{E_h^2-|P_h|^2}.
$$

$S_h$ is the energy of a static strip with the instantaneous arclength. $M_h$ is the instantaneous invariant of this open patch's integrated four-momentum on the indicated slice. Boundary tractions can change it later. The comparison $M_h-S_h$ removes the patch's common motion. For matching bends at the center time the velocity vanishes and the arclength per label is one.

| Opposing bends at $h=0.1$ | In units of $\gamma WL$ |
|---|---:|
| Patch energy | 0.20000000 |
| Momentum magnitude | 0.19995622 |
| Static energy for its arclength | 0.00312230 |
| Invariant energy | 0.00418443 |
| Invariant excess over that static strip | 0.00106213 |

The energy per arclength increases by a factor of **64.06** in this particular window. Nearly all its energy in the original frame moves with the patch. The invariant excess is a comparison scale, not a measured transfer to a seed. At small $h$, $F=\pi/2-3\pi r^2/2+O(r^4)$ gives $S_h\sim\pi h^3$ and $M_h\sim3\pi h^3/\sqrt5$. The density grows while the integrated energy of the shrinking patch tends to zero. A finite conversion needs the history of contact over a region, an additional source or an identified stored energy. A singular point alone supplies none.

## De-encapsulation is a later forward event

Norman describes geometry and direction determining how much energy reaches the seed. In a breaking collision the enveloping relation fails. Losing that spacetime support lets the seed return to its electromagnetic field. Keep distinct outcomes in the calculation. The closed organization may be lost, fragments may remain and acquire new envelopes, or an excitation may return to its own field intact. Loss of attachment does not require destruction of every underlying pattern. The energy released as a wave will depend on which objects remain.

The [moving-interface balance](BHSM_AETHER_MOVING_INTERFACE_TRANSFER_V15_12.md) requires the normal energy flux relative to the moving surface. For a control volume around contact integrate $-\int_{\partial U(t)}(J_E\cdot n-v_b e)\,dS$ forward in time, including interface work once. To test a branch require, in one time normalization,

$$
 E_{\rm initial}+E_{\rm incident}
 =E_{\rm EM,out}+E_{\rm returned\ pattern}+E_{\rm fragments}
   +E_{\rm surviving\ envelope}+\Delta E_{\rm wider\ parent}.
$$

Use nonoverlapping terms. If the returned pattern is counted in the electromagnetic field, omit its separate entry. Include momentum, angular momentum and charge across the same boundary. A neutral radiation-only return requires zero total charge including the compensations. Any nonzero remaining charge requires a carrier. The event is later than formation and has its own outgoing data.

The first pinch ends this regular solution's justified physical interpretation. Continuing the curve formula, erasing a charged state, or allocating its energy to photons by hand would each impose a new rule. The missing input is how the seed couples to the contact over a finite region and which pattern, fragments and radiation the field equations transmit when regularity fails.
