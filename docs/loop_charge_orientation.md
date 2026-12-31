# Reading a charge sign before measuring electric flux

[Overview](BHSM_LOOP_CHARGE.md) · [Original circulation](circulation_moving.md) · [Source and stress](circulation_stress.md) · [Calculation](../src/bhsm/systems/loop_charge.py) · [Tests](../tests/test_systems_loop_charge.py)

## Recover the signed state from the angular balance

Stay on the optical comparison. Assume one addition and one vacancy of the same species. Let $W=(w_1,w_2)$ be **any** orthonormal basis for their combined space, given without the occupation signs. Let $D$ be the unknown Hermitian two by two matrix with eigenvalues $+1,-1$. Thus $WW^\dagger$ is the unsigned projector and $\Delta=WDW^\dagger$ is the signed change. Relative to the supplied electron generator the local four-current is

$$
 j_{\rm el}^\mu(x)=-e\,\operatorname{tr}\!\left(\alpha^\mu W(x)D W(x)^\dagger\right),
 \qquad \alpha^\mu=(I,T\boldsymbol\sigma),\quad e>0 .
$$

Use the [stationary frame](circulation_moving.md). Work in the smooth Coulomb representative on the optical three-sphere. This fixes the spatial gauge up to a constant phase. Under another gauge transport the rotation generator by the same unitary, including its derivative term. A bare phase derivative in an arbitrary gauge could change the answer. A change of spin frame requires the corresponding spin lift.

For the second angle let $R_2=-i\partial_{\phi_2}+\sigma_3/2$ and $B=W^\dagger R_2 W$ with the spatial integral understood. The spin term gives the same eigenvalue $s+1/2$ for upper power $s$ and lower power $s+1$. Let $P$ denote the remaining angular momentum around this circle. The stationary background has $P=+5$ from the [counterflow](circulation_streams.md). For a symmetric potential the mechanical connection term cancels the Maxwell angular term by Gauss, as in the [radial energy and momentum account](selection_radial.md). Equivalently the residual canonical field term pairs electric displacement with the Lie derivative of the potential, which vanishes for a second-angle invariant potential. Any independently rotating field, metric or material must be included in $P$. In a closed comparison with zero total angular momentum,

$$
 \operatorname{tr}(BD)=-P,\qquad
 d=\sqrt{2\operatorname{tr}(B^2)-(\operatorname{tr}B)^2}.
$$

The eigenvalue gap of $B$ is $d$. Since $D$ has trace zero and $\operatorname{tr}(D^2)=2$, Cauchy–Schwarz on the traceless part gives $|P|\le d$. At **nonzero equality** only one solution is possible,

$$
 D=\frac{\operatorname{tr}(B)I-2B}{P}.
$$

Changing basis by $W\mapsto WU$ conjugates both matrices and preserves $\Delta$. Reversing the angle changes both $B$ and $P$ in sign. A common shift of the two rotation readings cancels. The formula requires phase information on the whole loop, beyond a local measurement of density or pressure.

| In child and return order | Second rotation eigenvalues | Parent | Recovered occupations | Electric weights in units of $e$ |
|---|---|---:|---|---|
| Circulating pair | $1/2,\ 11/2$ | $5$ | $+1,-1$ | $-1,+1$ |
| Conjugate at the same sites | $-1/2,\ -11/2$ | $5$ | $-1,+1$ | $+1,-1$ |

This also works with the first rotation on the stationary pair, where $P=-5$. For the [coherent first-angle mixture](selection_escape.md) and the [fourfold sidebands](selection_modes.md), the second labels stay fixed. In fact any first-angle mixing preserves them while the second symmetry is exact. This avoids relying on the sign of the first Fourier power. A shift by eight could take a power of one to minus seven without changing the second label. The [coupled angular test](selection_joint.md) has zero change of the second angular number at the checked order. Its growing mode remains a problem.

If $|P|>d$ there is no solution with this inventory. If $0\le |P|<d$ there is a circle of possibilities. For $B=\operatorname{diag}(1/2,11/2)$ and $P=4$, both $D=0.8\sigma_3\pm0.6\sigma_1$ work and give different local interference. For $d=P=0$ the balance fixes nothing. In particular the saved value $P=5$ was [inferred from the pair](selection_escape.md). This inversion identifies the required relation. It supplies no independent angular reservoir.

## What travels around the loop

The Hopf tangent $K=\partial_{\phi_1}+\partial_{\phi_2}$ has unit optical length. Write $\alpha_K=T\sigma_3$ and $L_K=-iK+\sigma_3$. The upper row has phase power $n$, the lower $n+2$, giving the same lifted eigenvalue $\ell=n+1$ in both rows. In a stationary state $H\psi=E\psi$ put $J=\langle\psi,\alpha_K\psi\rangle$ for the unsigned number passage along the loop, integrated over the normalized state. This is distinct from electric current and from the energy of the neutral parent rays.

The [existing Hamiltonian](circulation_moving.md) obeys the coefficient identity

$$
 \{H,\alpha_K\}=2L_K+\sigma_3+2V\alpha_K-2A(K),\qquad
 EJ=\ell+\tfrac12\langle\sigma_3\rangle+\langle V\alpha_K-A(K)\rangle .
$$

The mass matrix anticommutes with $\alpha_K$. With the scalar zero mode fixed, if $|\ell|>1/2+\|V\|_\infty+\|A\|_\infty$ then $\operatorname{sgn}(\ell J)=\operatorname{sgn} E$. On the selected branch $|\ell|=6$ and the [finite bounds](loop_charge_cycle.md) leave a wide margin. The earlier unit-scale stationary fixed point also suffices using the bound on the full potential matrix $V-\alpha\cdot A$, whose pointwise norm is $|V|+|A|$. Its two levels have opposite energy signs. Requiring a positive contribution to energy from each signed leg gives the same assignment as the angular balance, since $|E|>\|V\|_\infty$. Both readings use the specified reference and energy origin. Equivalently compare covariant phase advance $\langle i\partial_\tau-V\rangle$ with the future direction of the parent clock.

On the original pair the two passages have opposite signs while both lifted phases are positive. For the conjugates the passage of each wave at its original site is unchanged and its phase reverses. Reversing our choice of tangent flips both factors of $\ell J$. There is no absolute clockwise definition of charge. In the radial histories the reflected partner has the opposite integrated passage. Thus the archived projected current in added-number units equals $2J$ on the original branch. The analytical bounds derive its sign without that reading.

An [independent mass rotation](selection_twist.md) through $\pi$ reverses $J$ while keeping both densities and the angular labels. It mixes energy signs and changes the energy. The instantaneous product is a diagnostic in the specified regime. It cannot reassign charge in an arbitrary disturbed state. In particular the [new neutral launch](loop_charge_cycle.md) starts with $J=0$. The angular comparison still works there.

## Reverse the pattern at the same point

Use the antiunitary $C=(Y_{\rm mass}\otimes Y_{\rm spin})\,{\rm complex\ conjugation}$ from the [antipodal test](parent_antipode.md), this time **without moving the observation point**. It sends $T,M,\sigma_i$ to their negatives and leaves $\alpha_i=T\sigma_i$ unchanged. Complex conjugation reverses $i$. Consequently

$$
 C H[A,V]C^{-1}=-H[-A,-V],\qquad
 (u,v,A,V)\longmapsto(Cv,Cu,-A,-V)
$$

takes solutions to solutions at the same forward time. Here the columns are displayed in addition and vacancy order. The conjugation acts on the angular phases too. The reflected partner used in the old radial reduction is a different operation. In the unsigned basis $CW$, the rotation matrix becomes $-B^*$ (entrywise conjugation) and the solution is $-D^*$. A conjugation-compatible reference, spatial domains, reversed electromagnetic initial data and no fixed external charge bias are essential.

Unsigned velocity and density at each site are preserved. The signed electric four-current and both fields change sign. The mechanical derivative $-ie_i+\sigma(e_i)/2-A(e_i)$ and the temporal operator $i\partial_\tau-V$ reverse under conjugation with the reversed potentials. Thus the individual symmetric matter tensor changes sign before exchanging the occupations. The exchange cancels that sign, including for the scalar mass source. The Maxwell stress, Poynting flux and force density stay fixed. The **same** stationary neutral distribution and geometry therefore support either sign to the accuracy of the earlier calculation. Swapping occupations alone would reverse the matter energy.

A function of the unaltered neutral rays, unsigned velocities and geometry alone would give identical answers on this pair. It cannot determine a nonzero opposite charge. The additional phase relation is essential within this model. The [boundary grading](../theory/derived_boundary_charge_operator.md) already has a neutral and a negative colorless grade. Reversing that grade alone would give no positive partner. The [ordered transition](differential_link.md) and a compatible reference supply the required distinction.

## What is conserved

On a prescribed solution both columns evolve by the same Hermitian generator. Their signed operator obeys $i\dot\Delta=[H,\Delta]$ and preserves its eigenvalues. For the continuum currents, if $F^\mu$ denotes the signed number current and $U$ an enclosure moving at normal speed $v_b$, then

$$
 \frac{d(Q_U/e)}{d\tau}=\int_{\partial U}(F^i n_i-v_b F^0)\,dS .
$$

The exterior has the opposite change. The global trace stays zero. A shift in the charge of a region need not be a change of occupation sign. Projecting the equations can break pointwise continuity, so the [new calculation](../src/bhsm/systems/loop_launch.py) checks the cut current separately. If $\Delta$ is initially zero it stays zero under this equation. Equal local densities with different phase patterns are a different preparation.
