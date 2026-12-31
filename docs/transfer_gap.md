# How an opening can retain a pattern between contacts

[Study](BHSM_PATTERN_TRANSFER.md) · [Existing period law](spike_period.md) · [Wave convention](renewal_routes.md) · [Calculation](../src/bhsm/systems/transfer_gap.py) · [Checks](../tests/test_systems_pattern_transfer.py)

## What continuous flow preserves

Take the [two excluded segments](spike_flow.md) at $x=0$, $a\le |y|\le b$ in $|y|<1$. The segments stand for unavailable routes. All energy and motion here belong to the accessible side. Keep the earlier dimensionless Maxwell comparison with $\mathbf E=(j_y,-j_x,0)$ and transverse magnetic component $B$. In the accessible source-free region
$$
 \mathbf j_t=\nabla B,\qquad B_t=\nabla\cdot\mathbf j,\qquad
 \nabla\times\mathbf j=0 .
$$
Hence $\Gamma=\oint\mathbf j\cdot d\ell$ around the upper obstruction is constant for every surrounding curve avoiding contact. Deforming a curve without crossing a source has no effect. In this polarization $\Gamma$ equals the outward electric flux around the obstruction. Reflection gives $-\Gamma$ below. The pair carries zero net charge. Its differential polarization is distinct from the sign of a single particle's charge.

At fixed geometry, any finite-energy wave in the same period class has $\mathbf j=\mathbf j_{\rm stat}+\nabla\chi$ and $B=B_{\rm stat}+\chi_t$. The single-valued $\chi$ solves the Neumann wave equation. Its energy is $\int(|\nabla\chi|^2+\chi_t^2)/2$, and its flux is $-\chi_t\nabla\chi$. The full field has flux $-B\mathbf j$ and the [saved stress](renewal_routes.md). The fixed supports take the opposite momentum. The upright and reflected cuts have opposite transverse forces and zero total torque in this symmetric static comparison.

A passing disturbance changes the local pressure and passage without altering $\Gamma$. A disturbed **period** cannot be repaired by these waves alone. Its repair needs actual transfer or a change of which paths connect. This separates retention from recovery.

### A quantitative transient check

Let $g=\partial_\Gamma\mathbf j_{\rm stat}$ at fixed incident flow. From the saved energy, $\|g\|^2=1/\kappa$, where $\kappa=J/I$ in the [old notation](spike_period.md). On each half strip write $g=\nabla H$. Choose the two primitives to agree across the bypass and have jump $H(0^-)-H(0^+)=1$ in the gap. Integration against the unit passive solution gives $H(+\infty)-H(-\infty)=-q_0/2$ by orthogonality. Choose the additive constant symmetrically. Then $h=H+\mathrm{sgn}(x)q_0/4$ decays. For a smooth localized wave, integrating $h\Delta\chi$ by parts on the two halves yields
$$
 \delta q_{\rm gap}-(q_0/2)\delta q_{\rm total}
 =\frac{d}{dt}\int h\chi_t .
$$
Here both fluxes are measured across $x=0$ in the positive $x$ direction. Boundary terms on the reflecting solid vanish and $g$ is orthogonal to single-valued gradients. Thus the transient contribution to integrated passage depends only on two endpoint readings. Each is bounded by $\|h\|\sqrt{2E_{\rm wave}}$.

For $x>0$ expand the harmonic solution in $r=e^{-\pi(x+iy)}$,
$$
 g_x-i g_y=\frac{2r/J}{\sqrt{1-2r\cos(\pi a)+r^2}\sqrt{1-2r\cos(\pi b)+r^2}}
 =\sum_{n\ge1}g_n r^n .
$$
The two Legendre generating series give the coefficients by convolution. Termwise integration gives $2\sum g_n^2/(n\pi)=1/\kappa$ and $\|h\|^2=\sum g_n^2/(n\pi)^3$. After $N$ terms the omitted second sum is bounded by the remaining first sum divided by $2\pi^2(N+1)^2$. At the saved opening $N=256$ gives $\|h\|\simeq0.16169909$. A uniform transverse velocity pulse has zero overlap. A pulse proportional to $\cos(\pi y)$ on one side has nonzero overlap. The amount of transferred pattern depends on where a pulse meets the geometry.

### What can leave the open region

There is a broader local recovery statement here than a single successful pulse. In this ideal infinite guide the local energy of any finite-energy wave in the unchanged period class tends to zero **in time average** on each bounded region. The argument uses the exact geometry.

Split by reflection in $x$. The two half-strip problems have Neumann walls. At the end $x=0$ the even problem has Neumann data, and the odd problem has Dirichlet data on openings and Neumann data on solid. A square-integrable eigenfunction of $-\Delta$ with eigenvalue $\lambda$ would satisfy both $\int|\nabla u|^2=\lambda\int|u|^2$ and
$$
 \int (|u_x|^2-|u_y|^2)=-\lambda\int |u|^2 .
$$
The second identity follows by testing against $x\bar u_x$ and taking real parts. Use a distant cutoff and excise small circles around changes of end condition. The factor $x$ suppresses the integrable square-root tip defects. Thus $u_x=0$, excluding a nonzero localized eigenfunction. A zero-energy constant has no observable wave energy.

For completeness, restrict first to a compact positive spectral interval for the Neumann or mixed Laplacian $A$. On that band the map to local velocity and gradient is compact. Local square-integrable convergence follows from bounded first derivatives on bounded half rectangles. For the gradients apply integration by parts with a smooth cutoff to the difference of two band-limited states, whose $A$ images stay bounded. Approximate the compact map by finite-rank maps. Each matrix element of $\exp(it\sqrt A)$ is the transform of an atomless finite spectral measure. Averaging its squared modulus over time leaves only the diagonal in the product measure, of measure zero. Energy conservation and approximation by positive spectral bands extend the conclusion to finite wave energy. This proof gives neither a time of settling nor a decay rate. A closed parent can [send energy back](renewal_transfer.md).

## How geometry can set the retained period

Hold the blocked length $\ell=b-a$ fixed, define $k=\pi/2$ and $L=1-\ell$, and follow the two cuts symmetrically. Assume unit steady incident field and a slow passage through equilibrated contact. At the middle the two cuts join. At the opposite limit each joins its nearest wall. There is no independently prescribed period while joined. For the middle contact take the regular joined field with $a=0$, $b=\ell$ from the [saved solution](spike_flow.md). The integral along the two faces of its upper half gives
$$
 \Gamma_{\rm middle}=-2\int_0^\ell
 \frac{\sin(ky)}{\sqrt{\sin^2(k\ell)-\sin^2(ky)}}\,dy
 =-G,\qquad G=\frac2k\operatorname{artanh}(\sin k\ell).
$$
Reflection of the half strip about $y=1/2$ gives $\Gamma_{\rm wall}=+G$. This inheritance assumes regular separation with no concentrated impulsive transfer at the last instant. The exterior remains connected. A different joining history could give a different outgoing period.

At the saved $\ell=3/8$, $G=0.797560707$. The same geometry at $a=1/4$, $b=5/8$ has two possible readings during subsequent passage.

| Last contact | Through | Around | Excess field energy | Force toward increasing $a$ |
|---|---:|---:|---:|---:|
| Middle | 0.389832 | 1.610168 | 0.306205 | +1.676223 |
| Walls | 1.334956 | 0.665044 | 0.306205 | −1.847790 |

The incident energy flow can continue in the same direction through both legs. Time never reverses. The signs in the last column come from actual integrated tip tractions. The return of the whole parent and its charge inventory is a separate question.

## Why the force points to the next contact

Write $A=\sin^2 ka$, $B_s=\sin^2 kb$, $s=\sin 2ka$, $w=\sin 2kb$ and $C=C_0+\Gamma/(2J)$. The [tip coefficients](spike_skin.md) yield the generalized force on the two translating obstructions,
$$
 F=2\pi(D_b-D_a)=\frac{2\pi}{(B_s-A)k}
 \left[\frac{(B_s-C)^2}{w}-\frac{(C-A)^2}{s}\right].
$$
At fixed incident flow, the potential for this force is $\mathcal V=\Gamma q-E$ with $q=q_0+\Gamma/\kappa$ and $E=E_0+\Gamma^2/(2\kappa)$. Indeed $dE=F\,da+\Gamma\,dq$ gives $d\mathcal V=-F\,da+q\,d\Gamma$. The force convention is Maxwell traction on the support. The support reacts oppositely on the field.

For $A<C<B_s$, the zero-force period is
$$
 \Gamma_*(a)=2J\left[\frac{\sqrt{w}A+\sqrt{s}B_s}{\sqrt{s}+\sqrt{w}}-C_0\right].
$$
It increases strictly from $-G$ to $G$. Here are details of the sign check. Set $h=k\ell$, $u=2ka$, $v=\pi-2kb$ and define
$$
 f(t)=\sqrt{\sin t/\sin(h-t)},\quad f_+(t)=\sqrt{\sin t/\sin(h+t)},\quad
 L_0(u)=\frac2k\int_0^h f(t)f_+(u+t)\,dt.
$$
The period integral gives $2J(C_0-A)=L_0(u)$ and $2J(B_s-C_0)=L_0(v)$. Both exceed $L_0(0)=G$ by monotonicity of $f_+$. Thus both inherited periods lie in the indicated range of $C$ whenever the gaps are open.

Put $d=\sin(u+h)$, $P=\sin t\sin(h-t)$ and $D=\sqrt{d^2-\sin^2 t}$. Rationalizing $(\sqrt{s}L_0(v)-\sqrt{w}L_0(u))/(\sqrt{s}+\sqrt{w})$ gives
$$
 \Gamma_*=\frac2k\int_0^h
 \frac{f(t)P(\sqrt{s}-\sqrt{w})}
 {D[\sqrt{dsw+sP}+\sqrt{dsw+wP}]}\,dt .
$$
On the upper half $\xi=u+h-\pi/2>0$, $d=\cos\xi$, $s+w=2\cos h\cos\xi$ and $sw=\cos^2 h-\sin^2\xi$ decrease. The numerator increases since $s-w=2\sin h\sin\xi$ increases. The squared root sum is $2dsw+(s+w)P+2\sqrt{(dsw)^2+dsw(s+w)P+swP^2}$ and decreases. Reflection supplies the lower half. The integrand before $2/k$ is bounded in magnitude by $f(t)f_+(t)$, since $D^2\ge\sin(h-t)\sin(h+t)$ and the root sum is at least $\sqrt P(\sqrt s+\sqrt w)$. The endpoint limits follow by dominated convergence.

Hence $F>0$ for the period inherited from the middle and $F<0$ for that inherited from the walls. The ideal receiving tip can have unbounded load. Nevertheless the work on both traversals is finite. At either join $1/\kappa\to0$, the passive energies agree by reflection and $q_0$ changes between zero and two. The potential differences give total work $4G=3.190243$. This work needs a maintained field and somewhere to go.

## Finite contacts and incomplete transfer

To test sensitivity, end the slow legs at $\delta$ and $L-\delta$. Assume that the parent can exchange charge there through a connection to the opposite cut or to the nearby wall. This is an additional boundary condition. A finite open gap alone does not supply it. At the inner event the imposed potential difference would be zero, at the outer event two. For complete equalization the outgoing periods are therefore $\mp Q$, $Q=\kappa(\delta)q_0(\delta)$. Put $T=-\Gamma_*(\delta)$. Any magnitudes $T<g\le Q$ steer both legs when the departing signs are $-g$ and $+g$.

For that extension of the sign test, $F$ decreases with $\Gamma$ for $0\le C\le1$. The derivative has the opposite sign of $(B_s-C)/w+(C-A)/s$, positive at both endpoints by monotonicity of the tangent. At $q=0$ the gap integral puts $0<C<A$. Since $\partial_a q|_\Gamma=-\partial_\Gamma F>0$ there, the magnitude of the period needed to hold $q=0$ increases with $a$. Hence along the outward leg $g\le Q$ keeps $C$ positive. Reflection handles the return. This proves the sign claim even where the equalized solution has local counterflow.

Let $r$ denote the **fraction of the previous mismatch left** after a nonovershooting contact,
$$
 \Gamma_{\rm out}=\Gamma_{\rm target}+r(\Gamma_{\rm in}-\Gamma_{\rm target}),\quad 0\le r\le1 .
$$
For a repeatable fraction below one the two-event map contracts a period error by $r^2$. Its periodic magnitude is $g=Q(1-r)/(1+r)$. A release from zero has first two magnitudes $Q(1-r)$ and $Q(1-r)^2$. Subsequent magnitudes remain above or equal to the smaller one. If the fraction varies, every input in $[-Q,Q]$ leaves with the desired sign and magnitude above $T$ provided each $r<(1-T/Q)/2$.

| Upper limit on residual fraction | Formula | Example $\delta=1/32$ |
|---|---|---:|
| Repeatable periodic motion | $(Q-T)/(Q+T)$ | 0.77312 |
| Launch from zero with the same fraction each time | $1-\sqrt{T/Q}$ | 0.64229 |
| Any previous period in range and varying fractions | $(1-T/Q)/2$ | 0.43602 |

For the periodic case the high-side source supplies $4g$ per cycle. The integrated mechanical work is $4g(1-q_0(\delta))$. The contacts must export $4gq_0(\delta)$, obtained from the two drops of $(\Gamma-\Gamma_{\rm target})^2/(2\kappa)$ at fixed geometry. At $r=1/2$ those numbers are 1.16364, 0.77453 and 0.38911 respectively. Without transfer, an unchanged period has zero work over an out-and-back path. Without a sink, excess energy remains in the parent.

These bounds concern a slowly loaded, supported comparison. They do not determine $r$, the path speed, the timing of each contact or the actual dimensions of a seed. Contact contraction does not imply attraction of all the other degrees of freedom.
