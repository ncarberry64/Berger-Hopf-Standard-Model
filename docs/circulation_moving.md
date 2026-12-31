# Let the moving charge make its own field

[Circulation study](BHSM_CIRCULATION.md) · [Previous contact](binding_contact.md) · [Earlier rotating doublet](mixed_induction.md) · [Calculation](../src/bhsm/systems/circulation_moving.py) · [Checks](../tests/test_systems_circulation_moving.py)

**The common Maxwell field can be sourced entirely by the circulating state and its return.** Requiring the field to cancel the entire spatial Dirac operator had forced a large magnetic source while the selected state carried zero spatial current. Drop that rest condition. A pair in different angular sectors has a stationary charge contrast and a persistent current. Its own field is weak. Its separation is mostly in the chosen occupation.

## Which motion is allowed here

Use the unit optical slice, normalized Haar measure, charge-weighted potentials and fixed mass $\mu=mR$ of the [earlier local comparison](hopf_zero.md). The stiffness is $Z=16$, $\lambda=1/(2\pi^2Z)$. The sign convention counts the negative child as one added occupation. For physical charge reverse the charge and current labels together. In $z_1=\sqrt y e^{i\phi_1},z_2=\sqrt{1-y}e^{i\phi_2}$ the normalized measure after the two angles is $dy$. The two axes $y=0,1$ are linked circles. These coordinates describe external paths around the child. They do not define the shape of the pure-energy seed.

Let $K_1 z=(-\bar z_2,\bar z_1)$, $K_2 z=iK_1 z$, $K_3=\partial_{\phi_1}+\partial_{\phi_2}$. Use $T=\sigma_z$, $M=\sigma_x$ on the mass index. The spin matrices $\sigma_i$ act on the other index. The Hamiltonian is
$$
 H=T(3/2-i\sigma_i K_i-\sigma\cdot A)+\mu s M+V ,
 \qquad A=yp(y)d\phi_1+(1-y)p(1-y)d\phi_2 .
$$
First set $s=1$. The [parent calculation](circulation_streams.md) will solve for a small conformal change of the surrounding spacetime. Assume $V(1-y)=-V(y)$. Use the two spin rows
$$
 \psi=\begin{pmatrix}z_1^n u(y)\\i z_1^{n+1}z_2 d(y)\end{pmatrix},\qquad H\psi=E\psi ,
$$
with real two-component mass columns $u,d$ and $n\ge1$. The incident state evolves by $e^{-iE\tau}$. Exchange the complex coordinates and act by $\sigma_y$ on the mass index and $\sigma_3$ on spin to get the subtracted column. The spin rotation compensates the change of invariant frame. Exchange reverses $V$, and the mass rotation reverses $T,M$. Thus the subtracted column has eigenvalue $-E$ and evolves by $e^{iE\tau}$ on the very same fields. The two are orthogonal by their phase labels. This is a signed addition and vacancy in an assumed reference. It does not give an independent physical account of a filled reference.

The two conserved rotation numbers of the pair are $n,-n$, from subtracting $(1/2,n+1/2)$ from $(n+1/2,1/2)$. Choosing the powers imposes these numbers. They are not the observed electron spin or a family assignment. No additional spin was placed in the seed.

## Why the two motions add to the current

Set $U=y^{n/2}u$, $D=y^{(n+1)/2}\sqrt{1-y}\,d$, $f=U^TU+D^TD$, $j_3=U^TTU-D^TTD$, $b=2U^TTD/\sqrt{y(1-y)}$. The added state's coordinate current is tangential,
$$
 j^1=j_3-(1-y)b,\qquad j^2=j_3+yb .
$$
Its radial component vanishes by the relative phase $i$. The vacancy reverses the motion and the occupation sign. Thus
$$
 \rho=f(y)-f(1-y),\qquad J^1=j^1(y)+j^2(1-y),\qquad J^2(y)=J^1(1-y).
$$
The charge integrates to zero. The current is divergence free and its Hopf projection nearly reaches the two-unit causal limit. Nothing is injected from another charged source. With $K=4y(1-y)$ the two Maxwell equations are
$$
 -(KV')'=\lambda\rho,\qquad
 -4[(1-y)(yp)']'=\lambda J^1 .
$$
The second angle equation follows by reflection. In particular $4\langle K_3,A\rangle=\lambda\langle K_3,J\rangle$. The old field required projection $1.5$. Two unit occupations in a stationary configuration can reach at most $\lambda/2=0.00158314$ here. This limit has no force on a separate time-dependent displacement current.

Expand $u,d$ in shifted orthonormal Jacobi polynomials with weights $y^n$ and $y^{n+1}(1-y)$. The free spatial operator pairs upper degree $k$ with lower degree $k-1$. Its diagonal is $(n+3/2,-n-1/2)$ and off-diagonal is $2\sqrt{k(k+n+1)}$, obtained from $2u'$ in the lower equation and its weighted adjoint. Degree zero has only the upper row. The magnetic matrix has diagonal $\pm[yp(y)+(1-y)p(1-y)]$ and off-diagonal $\sqrt{y(1-y)}[p(1-y)-p(y)]$ in $(U,D)$. Subtract it before multiplying by $T$. The scalar and one-form inverses use eigenvalues $4k(k+1)$ and $4(k+1)^2$ in weights $1,y$ respectively. Remove the scalar constant. Recompute the fields from the normalized occupied pair after each eigensolve.

## Existence without the angular cutoff for the fixed optical metric

The following argument concerns $n=5,s=1$ in the indicated symmetry sector. Let $H_0$ omit both potentials. Its unpaired positive normalized state $\chi$ has energy $E_0=\sqrt{6.5^2+\mu^2}$, density $6y^5$ and $L^4$ norm $(36/11)^{1/4}<1.346$. The paired spatial eigenvalues for $k\ge1$ are $n+2k+3/2$ and $-(n+2k+1/2)$. Each mass pair has energies $\pm\sqrt{d^2+\mu^2}$ for spatial value $d$. Both Jacobi rows have scalar harmonic degree $n+2k$ by the separated Laplacian. On the orthogonal complement of $\chi$, the inverse $G=(H_0-E_0)^{-1}$ has norms below $1.00001$ into $L^2$ and $8.001$ into $H^1$ from $L^2$. The largest ratio occurs at $k=1$ on the nearer positive energy. The opposite unpaired mass leg is farther away.

For $v\perp\chi$ set $x=(\chi+v)/\sqrt{1+\|v\|_2^2}$ and use **$\max(\|v\|_2,\|v\|_{H^1}/8.001)$** so $\|G\|\le1.00001$. Write $W(x)=V(x)-T\sigma\cdot A(x)$. The [optical Sobolev estimates](binding_feedback.md) give $\|v\|_4\le1.134\|v\|_{H^1}$. For the scalar and transverse inverse Laplacians the squared $L^2$ to uniform bounds sum to at most
$$
 \sum_{d\ge2}\frac{d^2}{(d^2-1)^2}
 +\frac1{16}+\frac4{81}+\sum_{k\ge2}\frac{(k+1)^2}{k^4}<1.47^2 .
$$
This uses the addition formula in the invariant frame and the smallest nonzero absolute curl at each degree. For a vector take a unit projection at the evaluation point. Its squared evaluation norm has the same bound as a scalar component. The two tails after 10,000 are each below $2/10000$ by comparison with the integral of $2/x^2$.

Pointwise $|\rho|^2+|J|^2\le(f-f^\ast)^2+(f+f^\ast)^2$, where the star denotes reflection. Therefore $\|W(x)\|_\infty\le 2(1.47)\lambda\|x\|_4^2$. The same inequality for the symmetric bilinear polarization follows by applying the real polarization identity after rescaling its arguments to equal norm. For a ball of radius $r=.025$ set $b=1.134(8.001)$, $F=1.346+br$. Then $x$ has $L^4$ norm at most $F$ and Lipschitz constant at most $b+Fr$. The potential bound is $w=2(1.47)(.003167)F^2$, with Lipschitz bound $l=4(1.47)(.003167)F(b+Fr)$.

With $P$ the complementary projection, the eigenvalue shift is $e(v)=\langle\chi,W(x)(\chi+v)\rangle$. The fixed point map
$$
 v\mapsto G[-P W(x)(\chi+v)+e(v)v]
$$
has image radius at most $1.00001 w(1+r)^2<.02421$ and Lipschitz constant at most $1.00001[l(1+r)^2+2w(1+r)]<.328$. This proves local existence and uniqueness for the fixed optical problem in this ball. It proves no attraction in physical time. The free norm on $y<1/2$ is $1/8$, so the occupied fraction there is at most $(1/8+r)^2$. Reflection yields a **net contrast of at least 0.955** across the two halves.

## Read the result both ways

The calculations at upper orders 12 and 20 agree in contrast, current, field projection and total energy within $10^{-9}$. Projection into the larger polynomial space containing the products checks the residual beyond the solve cutoff. The numerical contrast at $n=5$ is 0.968721992. With the electromagnetic interaction turned off it is 0.968750000. The current is 1.999999986 and the field projection is 0.0015831435. The old spatial-zero scale is missed by a factor of about 947.

The scan uses powers one through six. Five is the first exceeding 95% here, an illustration rather than a physical selection rule. The different powers have different angular inventories. The small change from the free contrast is decisive. The chosen motion concentrates the charge, while the self-field slightly broadens it. The electric field here is longitudinal. The calculation has not extracted intrinsic electric twist from the seed or shown that a particular magnetic strength is necessary for an electron.
