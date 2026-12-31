# Why the touching flow settles around a fixed source

[Study](BHSM_SELF_ORGANIZATION.md) · [Moving material](preparation_skin.md) · [Angular and pressure equations](preparation_dynamics.md) · [Implementation](../src/bhsm/systems/organize_flow.py) · [Tests](../tests/test_systems_self_organization.py)

**Result.** A nonzero persistent distribution of angular momentum generates a nonuniform response even when the only imposed incident angular moment is rigid rotation. The part of the optical flow that encounters the moving material settles if that distribution is held fixed. The other part can retain free waves. When the source itself changes, every bounded motion still obeys a mean response law. Exact recurrence imposes additional restrictions on the timing of its changes.

The calculation uses the existing finite angular equations with continuous flight age. It assumes one meridian, partial reflection $0<\epsilon<1$, material inertia $0<I\le1/48$ for the convergence proof and any finite angular degree $J$. Static material support and the optical chart are external assumptions. The bulk tensor equations remain separate from angular transport to this order, coupled through the same charged state. The argument concerns the optical model within BHSM.

## Remove the selected column

Use the [charged Hamiltonian](opposing_motion.md) and [material equations](preparation_dynamics.md). The earlier benchmark chose a circulating column $X_*$ for the diagnostic and used $P(X)-P(X_*)$ as the tensor load. Here $P(X)$ itself acts. This chooses zero additional directional support stress. It leaves the isotropic background and the response coefficients as before. No previous eigenvector, optimizing displacement, fitted incoming sky, angular cancellation criterion or change to the ray law is used.

Let $X$ denote the instantaneous charged pair and Maxwell data, $B=J(X)/\sqrt{2Z}$ their angular source, $L$ the conserved first angular inventory including the layer and $\nu=1/6$. The starting second population has rigid orbit means with inventory $-L$. Set $c_0=C^Te_0$, where $C$ gives the angular profiles $K_j(y)$ in the layer basis $e_l(y)$, $A_{jj}=3/[j(j+2)]$. All shifts are in scaled units. Set
$$
 B_0=\frac{I c_0 L}{I+\nu},\quad
 T_1=\mathbf 1/3+IC^TC-\frac{I^2 c_0 c_0^T}{I+\nu},\quad
 T_2=\mathbf 1/3-\operatorname{diag}\frac{j+1}{(2j+1)(2j+3)},\quad
 L_i=(A^{-1}+T_i)^{-1}.
$$
The projection $d$ below is the earlier three-component readout with zeros appended. It plays no role in solving the equations.

## A mean response with no assumption of capture

Use angle brackets for the bulk average over cut labels and age $a\in[0,T]$, $T=2\pi$. A bar on $k$ denotes the age mean on a path. Use $[\,]$ for the time average over an arbitrary window of length $H$. The normalized angular fields and transport are
$$
 w_1=A(\langle kh_1\rangle+B+IC^Tv),\qquad
 w_2=A(\langle kh_2\rangle-B),\qquad
 \partial_t h_i=-\partial_a(h_i+k^Tw_i).
$$
For any solution with bounded sky norms and bounded nonrigid displacements,
$$
 [w_1]=L_1([B]+B_0)+O(H^{-1}),\qquad
 [w_2]=-L_2[B]+O(H^{-1}).
$$

To see this, let $Q_i(a)=\int_0^a(h_i(s,t_1)-h_i(s,t_0))ds$, at each label. The integrated transport law makes $[h_i+k^Tw_i]$ an age constant minus $Q_i/H$. In the first direction the departure value of $h_1+k^Tw_1$ equals $q=1-2\epsilon$ times the arrival plus $(1-q)u e^T\dot x$. Thus the age constant is $u e^T[\dot x]-qQ_1(T)/((1-q)H)$. In the second direction the preserved orbit mean gives
$$
 [h_2]=\bar h_2-(k-\bar k)^T[w_2]+(\bar Q_2-Q_2)/H .
$$
Cauchy–Schwarz bounds each primitive by the two endpoint norms times $T$ in label norm. Only the rigid component $s$ of $[\dot x]$ can survive at leading order. Then $[v]=s e_0-C[w_1]+O(H^{-1})$ and $L=(I+\nu)s-I c_0^T[w_1]+O(H^{-1})$. Substitute, using $\langle ku\rangle=0$, $\langle kk^T\rangle=\mathbf 1/3$ and the [second orbit Gram](opposing_motion.md). This proves both formulas. They compare averages over the same window even if $[B]$ has no limit.

The part of the combined response left after accounting for uniform material rotation is $(L_1-L_2)[B]$ up to the endpoint term. **This map has no null direction.** Indeed $T_1-T_2$ is strictly positive from the diagonal orbit Gram and the nonnegative layer contribution. Inversion of the two positive matrices gives $L_2-L_1>0$. Thus a persistent nonzero mean source produces a spatial differential opposed to it in the inner product. A single projection could miss it. A source with zero mean can still produce oscillations. Neither the sign of the charge nor its existence is prescribed by this relation.

## What the environment can restore

At fixed $X$, minimization of the positive environmental energy at fixed inventories gives the exact shifts $w_1^*=L_1(B+B_0)$ and $w_2^*=-L_2B$. The asterisk here denotes an instantaneous response for **every** $X$. It does not select any $X$. The [angular and tensor squares](preparation_dynamics.md) give the minimized total
$$
 H_{\min}(X)=H_0(X)+\tfrac12 L^2(\nu^{-1}+(I+\nu)^{-1})
 +\tfrac12\big[(B+B_0)^TL_1(B+B_0)+B^TL_2B-\gamma P(X)^TD_t^{-1}P(X)\big].
$$
Here $D_t=\Omega^2-K_f^TG K_f>0$ uses the mobile strain modes, with diagonal orbit means zero and full shear, and the physical strain is $-\gamma D_t^{-1}P$. The raw tensor term is linear in strain at fixed $X$.

Write $V=H_{\rm live}-H_{\min}(X)$, excluding cumulative mixing from live energy. It is a positive quadratic distance in the surrounding variables modulo rigid position. For $D=d^T(w_1+w_2)/\sqrt Z$,
$$
 |D-D^*|^2\le 2V\chi,\qquad
 \chi=d^T(2A-L_1-L_2)d/Z.
$$
The compliance follows from the [previous separate angular squares](preparation_dynamics.md#convert-available-angular-work-into-a-limit-on-steering). Reverse the sign of the second minimizing perturbation to measure the sum. The two perturbations have independent costs. Equality is attainable at fixed $X$ by the dual direction. Thus $D^{*2}/(2\chi)$ is the sharp added cost to erase that signal relative to the minimum.

For a held source $\dot V=-\mathcal L\le0$, with $\mathcal L$ the two cut losses. This gives stability in energy and sign protection below that cost, including free transparent waves. For changing $X$, differentiation of the constrained minimum with its minimizing surroundings held at their instantaneous values yields
$$
 \dot V=-\mathcal L+(w_1-w_2-w_1^*+w_2^*)^T\dot B
                    +(d_t-d_t^*)^T\dot P .
$$
Here $d_t$ denotes physical strain. The two exchange terms can have either sign. The code tests the inequality at every output point and checks the reduced expression against direct angular preparation at launch. There is no deduction of attraction for a freely evolving charged column from this energy.

## What a repeating flow must do

Let $g(t)=h_1(T,t)-u e^Tv(t)$ be the incident mismatch. With $U=u e^T$ on the face, integration along a characteristic gives
$$
 g(t)-qg(t-T)=U(v(t-T)-v(t))-Y(t),\qquad
 Y(t)=\int_0^T \partial_a k(a)^T w_1(t-T+a)\,da .
$$
The angular loss rate is $2\epsilon(1-\epsilon)\|g(t)\|_\nu^2/T$. The face measure in this norm is the normalized crossing measure $d\nu$ of the [flight equation](recirc_loop.md). Projecting off all columns of $U$ eliminates the material term, including every retained bending mode. The numerical check integrates $Y$ independently by Simpson quadrature and compares this identity at successive end-of-return left limits after the first flight.

For clarity, after dividing by $u$ the symbols are the polynomials $K_j$ along $2y(a)-1=b+c\cos(2a)+s\sin(2a)$. The three coefficients vary over an open set. Indeed $y=(1+b+c)/2$, the other transverse direction cosine is $s/(2\sqrt{y(1-y)})$, and $u^2/y=b+(1-y)(1-s^2/(4y(1-y)))$ in the regular interior. The age Fourier columns of degrees $j$ and harmonics $m=-j,\dots,j$ are independent. Their degree $j$ parts have distinct angular weights in $c+is$ at fixed $j$ and nonzero leading powers $b^{j-|m|}$. Descend in degree. Include the rigid constant once. The columns of $U$ span the rigid column and $k_j(0)$, each with independent zero-frequency content. The integral $Y$ uses only nonconstant harmonics. Therefore its coefficient vector $y_F$ obeys
$$
 \lambda_J\|y_F\|^2\le \|(1-\Pi_U)Y\|_\nu^2
 \le (1+|q|)\big(\|g(t)\|_\nu^2+|q|\|g(t-T)\|_\nu^2\big)
$$
for some $\lambda_J>0$. The implementation computes the smallest eigenvalue of the projected face Gram on these real sine and cosine columns.

Any exactly repeating full state with no new work has zero integrated loss, hence $g=0$. The same holds on a constant-energy limiting orbit. The independence just proved forces $v(t)=v(t-T)$ and
$$
 \int_{t-T}^t e^{2im\tau} w_{1,j}(\tau)\,d\tau=0,\qquad 1\le m\le j .
$$
Differentiating the $m=1$ identity gives $w_1(t)=w_1(t-T)$. Every degree $j$ has zero temporal harmonics $2,4,\ldots,2j$ on such an orbit. This necessary condition also applies to a moving charged source. It permits other oscillations. It does not demand a constant scalar signal or a particular waveform.

## Settling of the touching direction for fixed source

Here hold $B$ fixed. The [earlier rigid support proof](recirc_loop.md) needs a new step because flexing velocities can feed the angular field. Work at fixed total inventory modulo rigid position. The first angular energy above its minimum is a contraction norm squared up to normalization. Characteristics and the finite moment and layer equations give a linear evolution by successive flights. For compatible differentiable data, contraction of time differences bounds time derivatives, and the transport equation bounds the age derivative. The invariant cut-label span just described is finite. Orthogonal label components contract independently by $q$ per flight. Compactness on the age interval and bounded material coordinates give precompactness on the retained span. Consequently every limiting orbit has zero loss. Smooth compatible data are dense by correcting endpoints on arbitrarily short age intervals and correcting the inventory by the rigid velocity with a matching trace adjustment. Contraction extends convergence to the energy completion.

On a zero-loss orbit $w_1,v$ are periodic by the flight identity. The other nonrigid coordinates follow from $\dot v_l=-\Lambda_l^2x_l$ and the sky follows from the departure condition and transport. For temporal frequency $n\in\mathbb N$, set $w=w_{1,n}$, $p=k^Tw$. Age mode $m$ satisfies $(n+m)h_m=-m p_m$. At resonance $p_{-n}=0$. Pairing the opposite modes as in the [rigid calculation](recirc_loop.md) bounds $\operatorname{Re}\langle\bar p h\rangle$ by $\sum_j j|w_j|^2/3$. In detail, positive coefficients $m^2/(n^2-m^2)$ for $0<m<n$ are at most $m/2$. The tail $|m|\ge2b$ uses only $j\ge b$ and is bounded by their total bulk norm. Sum over $b\ge1$.

From $\dot x=v+Cw$, the free material response on this orbit is
$$
 v_l=\frac{\Lambda_l^2}{n^2-\Lambda_l^2}(Cw)_l,\qquad \Lambda_l^2=4l(l+3/2),\qquad v_0=0.
$$
For $l\ge1$, $(2l+1)^2<\Lambda_l^2<(2l+2)^2$. Every positive multiplier is less than $2l$. Thus a nonzero harmonic requires
$$
 \sum_j j(j+2)|w_j|^2/3
 \le \sum_j j|w_j|^2/3+2I\sum_{l\ge1}l|(Cw)_l|^2 .
$$

**Uniform estimate for flexing.** Write $Q(y)=\sum_j K_j(y)w_j$. Jacobi orthogonality and integration by parts give
$$
 E=\int_0^1 y^2(1-y)|Q'|^2dy=\sum_j j(j+2)|w_j|^2,\qquad
 \int_0^1 y|Q|^2dy=\sum_j|w_j|^2\le E/3 .
$$
For any extension $f(y,t)$ of $Q$ vanishing for large $t$, the layer eigenbasis gives
$$
 \sum_l l|(Cw)_l|^2\le
 \frac32\int_{t>0}\int_0^1\sqrt y\big(|f_t|^2+y(1-y)|f_y|^2\big)dy\,dt .
$$
Complete one square per eigenmode to get the stronger weight $\sqrt{l(l+3/2)}$. Choose $a_0=5/2$, $r=t/a_0$, $s=y+(1-y)r^2$, $f=(1-r^2)^{3/2}Q(s)$ for $0\le r\le1$ and zero thereafter. At fixed $s$, $0\le r\le\sqrt s$. The spatial integrand after substitution, apart from $a_0$, is bounded by $(1-s)(s-r^2)^{3/2}|Q'(s)|^2$. The temporal one apart from $1/a_0$ is
$$
 r^2\sqrt{(s-r^2)/(1-r^2)}\,|-3Q+2(1-s)Q'|^2 .
$$
Bound the square by twice each square, using $(s-r^2)/(1-r^2)\le s$ and $1-s\le\sqrt{1-r^2}$. Integration in $r$ gives bounds $3\pi s^2(1-s)|Q'|^2/16$ and $6s^2|Q|^2+8\pi s^2(1-s)|Q'|^2/16$ respectively. The resulting trace constant is
$$
 c=\tfrac32\left(a_0\,3\pi/16+(8\pi/16+2)/a_0\right)<4.352 .
$$
The necessary harmonic inequality would give $(2/9-2Ic)E\le0$. The coefficient exceeds 0.0409 at $I=1/48$ and increases for smaller positive inertia. Hence $w=0$. There is no remaining oscillatory material mode at an integer frequency and the cut fixes the translating sky. The stationary mean law now fixes the only possible limit, proving convergence of the first angular field, its sky and the layer relative motion. This supplies no rate, no infinite-dimensional limit as $J$ increases and no decay theorem for the transparent sector.
