# Rotation and transport of separated charged packets

[Localization study](BHSM_LOCALIZATION.md) · [Earlier rotation test](differential_spin.md) · [Signed currents](differential_charge.md) · [Calculation](../src/bhsm/systems/localization_spin.py) · [Checks](../tests/test_systems_localization_spin.py)

**A region containing just the added column can carry its half-spin and charge. Its inherited current immediately moves that region.** The two column velocities nearly agree, although the measured charges are opposite. Their common flow is largely invisible when the columns occupy the same place. A calculation of the separated state therefore needs both currents individually.

## Choose a location and test a physical rotation

Keep the folded depth probability $P\,dx$ from the [40-mode reference](renewal_profile.md) and the normalized charged columns $u$ (added) and $v$ (removed) of `cd54cfdf`. Write a unit quaternion $g=t+\mathbf n$ with $t=\cos\theta$ and $\mathbf n$ imaginary. Choose real amplitudes

$$
 A_{\eta,c}(g)=\frac{(\eta t-c)_+^2}{\sqrt{N_c}},\qquad
 N_c=\int_c^1(y-c)^4\,d\gamma(y),\qquad
 d\gamma(y)=\frac2\pi\sqrt{1-y^2}\,dy .
$$

This is normalized Haar measure after averaging directions. Use $(\eta,c)=(+1,1/2)$ for $u$ and $(-1,0)$ for $v$. Their signed charge contributions are $-P A_+^2$ and $+P A_-^2$ in the adopted units. The open collar $0<t<1/2$ separates them. The supports, shapes and antipodal centers are trial data. Forming them from the saved pair would require transporting charge.

A physical rotation fixing the two centers acts by $g\mapsto a g a^{-1}$ and rotates the spinor by $I\otimes a$ for $a\in SU(2)$. The scalar amplitude is invariant under conjugation. Consequently each column with its envelope has rotation Casimir $3/4$ and a minus sign after one full turn. This statement concerns the action on states. A fixed strained geometry need only have axial symmetry, and fixed fields can reduce symmetry further. The full rotation generally rotates the background too. In the co-rotating calculation the orbital generator of conjugation annihilates both scalar envelopes at launch. Its spin generator acts uniformly on each column.

The earlier axial readings, approximately $-0.499275$ for each leg including the removal sign, now occur in disjoint angular regions. A full turn still acts evenly on the pair. These statements use the charged spin representation already supplied. They neither derive the odd sign from flow alone nor establish a separately conserved local spin including the waves.

### Check the angular spectrum against the depth condition

Use the [positive curl convention](hopf_zero.md), $E_i(g)=e_i g$ for imaginary unit basis $e_i$, $J_i=-i E_i/2$, and $D_3=3/2+2\sigma\cdot J$ on the unit spherical orbit. The normalized scalar character $\chi_n=U_n(t)$ is invariant under conjugation. It correlates the active $j=n/2$ with its dual spectator. The total point-fixing spin remains $1/2$ even when the active spin is integer. The earlier fractions for an independently diluted spectator do not apply to this preparation.

For any constant spin column times $\chi_n$, the mean of $J_i$ vanishes by integration by parts. Resolving mean $D_3=3/2$ between the two [separated eigenvalues](depth_domain.md) gives weights $(n+2)/(2n+2)$ at $n+3/2$ and $n/(2n+2)$ at $-n-1/2$. Only the first is present at $n=0$. Let $p_n=|\langle \chi_n,A\rangle|^2$. The first characters are $1,2t,4t^2-1$.

| Angular norm fraction | Added | Removed |
|---|---:|---:|
| $p_0$ | 0.094417 | 0.250000 |
| $p_1$ | 0.264021 | 0.461124 |
| $p_2$ | 0.318308 | 0.250000 |
| All orders below the first complete block $n=3$ | 0.676746 | 0.961124 |
| Orders and branches failing the separated $H^1_0$ power test | 0.464541 | 0.794457 |

The last row is $p_0+p_1+p_2/3$ using $|\lambda|>2.18614066+1/2$ from the [changed carrier](differential_spin.md). These fractions test a specific interpretation with individual regular separated modes and nonzero leading powers at the ends. They do not exclude initial data with independently chosen depth profiles or cancellations of leading coefficients. The projected packet alone cannot establish the full depth domain.

## Follow the current at launch

Use time $\tau$ in proper-time units of $r$. For either underlying column $\xi$, put

$$
 Q_i=Z\otimes\sigma_i,\quad v_i=\xi^\dagger Q_i\xi,\quad
 l_i=\frac{1}{\zeta\cos x\,h_i},\quad
 \alpha_i=\int P l_i\,dx,\quad \beta_i=\int P l_i^2\,dx,\qquad
 b_i=\alpha_i v_i .
$$

Here $\zeta=R/r$ and $h_i$ are the saved principal strains. The hole reverses the signs of both charge and electric current, preserving their ratio. At launch, in the invariant frame with no independent transport current, depth-integrated continuity gives

$$
 \partial_\tau A^2=-\sum_i b_i E_i A^2,\qquad
 E_i t=-n_i,\qquad E_i\mathbf n=t e_i+e_i\times\mathbf n.
$$

This identity uses zero net flux through the depth ends. It also follows from the projected angular Dirac Hamiltonian with derivative term $-i\sum_i\alpha_i Q_i E_i$. Hermitian multiplication terms cancel from the initial probability derivative. A scalar potential or a local phase change preserving the spinor ray leaves this current unchanged.

Define $m=\mathbb E[\eta t]$ with respect to $A^2$. Then $\partial_\tau\langle\mathbf n\rangle=\eta m b$. The instantaneous motion is the one generated by left multiplication $g\mapsto\exp(\tau\sum b_i e_i)g$. A rotation by conjugation fixes the two centers.

| Reading | Added | Removed |
|---|---:|---:|
| $m$ | 0.886200 | 0.776070 |
| $b_1$ | +0.054153 | −0.054153 |
| $b_2$ | 0 | 0 |
| $b_3$ | −0.986594 | −0.986594 |
| Centroid speed $m\lVert b\rVert$ | 0.875636 | 0.766819 |

The angular distance of the normalized four-dimensional centroids initially decreases from $\pi$ at right derivative $-\|b_+-b_-\|=-0.10830649$. This measures angular separation on the unit orbit. It supplies no later trajectory or escape time.

### How quickly does a constant column become inadequate?

Let $G=\int(E_i A)^2\,dg$ for any axis. Isotropy gives

$$
 G=\frac4{3N_c}\int_c^1(1-y^2)(y-c)^2\,d\gamma(y),\qquad
 \int(E_i A)(E_j A)\,dg=G\delta_{ij},\qquad \int A E_i A\,dg=0 .
$$

The angular derivative generates $-\sum_i\alpha_i(E_i A)Q_i\xi$ in the time derivative. Its component parallel to $\xi$ translates the envelope. The rest is orthogonal to every angularly constant change of column times $A$. Because $Q_i^2=I$, the squared rate of this new spinor variation is $G\sum_i\alpha_i^2(1-v_i^2)$. Keeping the inverse lengths at each depth and then integrating replaces $\alpha_i^2$ by $\beta_i$. The parallel term then has a separate residual of squared norm $G\sum_i v_i^2(\beta_i-\alpha_i^2)$ after subtracting the best common invariant translation.

| Norm per unit $\tau$ | Added | Removed |
|---|---:|---:|
| Orthogonal spinor change in the projection | 2.527607 | 1.642816 |
| Orthogonal spinor change keeping the depth variation | 2.552096 | 1.658733 |
| Parallel residual from depth shear | 0.248423 | 0.161463 |

A product $A(\tau,g)\xi(\tau)$ has derivative $\dot A\,\xi+A\,\dot\xi$. The new orthogonal term has zero inner product with both summands, even for a complex scalar envelope. Its positive norm rules out maintaining this product through launch, including when the region is allowed to translate or rotate. A moving solution could still keep its density localized by developing a spatially varying spinor.

These are wavefunction derivatives at launch. The orthogonal component can redistribute polarization without changing the central rotation sign. The estimates retain angularly uniform vector couplings and allow a scalar potential. A spatially varying matrix coupling could contribute to the same component. The resolved column is a test of the angular term before averaging over depth.

## Work backward from fixed support

Suppose the disjoint densities have to stay fixed in these coordinates. Test continuity against $\phi=d\cdot\mathbf n$, $d=b/\|b\|$, separately on each support using a smooth cutoff transitioning in the empty collar. The inherited centroid derivative has magnitude $M=m\|b\|$. A static solution must cancel it. Allow any normalized local spin density matrix $\rho'$ in the same four-component representation while holding the probability measure $P A^2\,dx\,dg$ fixed. Set

$$
 O=\sum_i l_i(E_i\phi)Q_i,\quad \Pi=\xi\xi^\dagger,\quad
 B=\mathbb E[\|O\|^2],\quad L=1-\mathbb E[\operatorname{Tr}(\rho'\Pi)] .
$$

The Clifford relations and $E_i\phi=t d_i+(\mathbf n\times d)_i$ give, for $m_2=\mathbb E[t^2]$,

$$
 O^2=\|O\|^2 I,\qquad
 B=\sum_i\beta_i\left(d_i^2 m_2+(1-d_i^2)\frac{1-m_2}{3}\right).
$$

In the held projection replace $l_i$ by $\alpha_i$ and $\beta_i$ by $\alpha_i^2$. Stationarity requires $\mathbb E[\operatorname{Tr}(\rho' O)]=0$. The trace distance from a pure state is at most the square root of its infidelity, by the two-state formula and convexity. Cauchy therefore gives $M\le 2\sqrt{LB}$.

A sharper bound follows by testing $\Pi-zO$. On the span of $\xi,O\xi$ its upper eigenvalue is $(1+\sqrt{1-4z\,\xi^\dagger O\xi+4z^2\|O\|^2})/2$. This also bounds the complementary eigenvalues $\pm z\|O\|$ and holds by continuity at degeneracy. Average the upper bound, apply concavity of the square root and take $z=\eta M/(2B)$. Then

$$
 1-L=\mathbb E[\operatorname{Tr}(\rho'(\Pi-zO))]
 \le \frac{1+\sqrt{1-M^2/B}}2 .
$$

| Necessary mean fidelity loss $L$ | Added | Removed |
|---|---:|---:|
| Cauchy, projected | 0.209877 | 0.170298 |
| Spectral, projected | 0.299692 | 0.217685 |
| Cauchy, depth dependent | 0.205773 | 0.166981 |
| Spectral, depth dependent | 0.289698 | 0.211871 |

Even allowing the spinor to vary through depth, a fixed packet needs substantial rearrangement in this current model. The bound is an average loss of overlap with the original column. It measures neither lost electric charge nor a fractional change of spin. A moving localized state, a new supporting current or a changed density would require a different test. Meeting the bound alone gives no stationary solution or stability proof.
