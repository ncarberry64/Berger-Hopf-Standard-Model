# How wide must a local weak response be?

[Seed minimum](BHSM_SEED_MINIMUM.md) · [Five-component pulse](seed_motion.md) · [Frame construction](../src/bhsm/systems/seed_frames.py) · [Tests](../tests/test_systems_seed_minimum.py)

## Assumptions of the minimum

At each internal point $g\in SU(2)$ give the response $d$ complex components. Keep each archived $(k_i,q_i)$ as a **single fixed propagation column**, with arbitrary left magnetic combinations
$$
 x_i(g)=D^{k_i/2}(g)|q_i/2\rangle,\qquad f_i(g)=A_i x_i(g),\qquad
 A_i:\mathbb C^{k_i+1}\to\mathbb C^d .
$$
Normalize each $f_i$ in Haar mean. Write $U,D,N,E$ for the ordered three-column frames. A local probability-preserving exchange with no loss on these columns satisfies
$$
 W_Q(g)D(g)=U(g)M_Q,\qquad W_L(g)E(g)=N(g)M_L .
$$
$M_Q,M_L$ are fixed three-by-three unitaries with **all entries nonzero**. The [pulse](seed_motion.md) supplies one possible pair at small positive parameter. The equations work for any such pair. Weak exchange is repeated unchanged for all three colors. In the stronger problem both sectors use precisely the same $W(g)$ on the same identified space. Equal gauge coupling alone would not impose that identification.

The minimum is 19 for separate maps and 30 for an identical map. These results concern local, lossless exchange in the specified basis. Allowing nonlocal transfer, leakage, sparse mixing, or mass eigenstates combining several $(k,q)$ can change the result. The neutral slots are candidate propagation directions. In a degenerate neutral sector a dense mixing basis can be conventional.

## What norm preservation forces

Write $G_X=X^\dagger X$. Then $G_D=M_Q^\dagger G_U M_Q$ and $G_E=M_L^\dagger G_N M_L$. Under a right fiber rotation the entry $ij$ has Fourier weight $q_j-q_i$. The weights in the stored order are

| U | D | N | E |
|---|---|---|---|
| 0, 6, 8 | 0, 0, 4 | 0, 3, 1 | 0, 1, 3 |

For quarks the two sets of nonzero differences are disjoint. Thus $G_U$ is diagonal and $G_D$ isolates its final column. The last column of $M_Q$ must be an eigenvector of the diagonal $G_U$. All its entries are nonzero, forcing $G_U$ scalar. Its constant slot has norm one, so $G_U=G_D=I$ pointwise. For leptons each signed nonzero frequency appears in just one matrix entry on either side. Conjugating that matrix unit by a dense unitary gives a full matrix, impossible at that frequency. Both Grams are diagonal and hence the same identity by the eigenvector argument.

A common $W$ imposes the further equality $U^\dagger N=M_Q(D^\dagger E)M_L^\dagger$. At each frequency $D^\dagger E$ has support in at most one column, while $U^\dagger N$ lacks at least one column. Right multiplication by $M_L^\dagger$ would spread a nonzero column over every column. The left factor is invertible. Both cross Grams must vanish. In this construction a common response has to keep the two sectors distinct internally.

This also gives a direct test of a proposed pressure interaction. For **any** scalar multiplier $w(g)$, $\int X^\dagger wX\,dg=I\int w\,dg$. In this lossless class, one scalar acting on all components cannot split the three family responses. The pulse's projected scalar modes belong to a separate overlap calculation. Applying that multiplier blindly to these vector frames would lose its mixing effect.

## Turn pointwise orthogonality into a dimension bound

Products $x_i^\dagger A_i^\dagger A_j x_j$ decompose into total spin $L$ from $|k_i-k_j|/2$ to $(k_i+k_j)/2$ in unit steps. In each spin block the right column introduces the factor
$$
 \left\langle k_i/2,-q_i/2\,,\ k_j/2,q_j/2\ \middle|\ L,(q_j-q_i)/2\right\rangle
$$
up to a nonzero convention factor. This follows by coupling the conjugated and ordinary representations and using orthogonality of the matrix elements. See the [Wigner product formula](https://en.wikipedia.org/wiki/Wigner_D-matrix#Kronecker_product_of_Wigner_D-matrices,_Clebsch%E2%80%93Gordan_series) and [NIST angular momentum identities](https://dlmf.nist.gov/34.3). The left block coefficients are recoverable wherever that factor is nonzero. Thus an identically zero product with no missing spins forces $A_i^\dagger A_j=0$. A unit self-product similarly forces $A_i^\dagger A_i=I$ by subtracting the identity.

The exact coefficient check finds no missing spins among the pairs of U columns. Their coefficient ranges require $1+7+11=19$ orthogonal dimensions. Conversely allocate a disjoint Wigner block of size $k+1$ per column in each sector. This takes 19, 17, 9 and 17 for U, D, N and E. With separate maps each side can be padded to 19. Complete each frame by the other columns of its Wigner matrices. In this basis use the given $M$ on the three selected coordinates and the identity on the rest. This proves attainability.

### Why a single common map costs more

For the shared problem combine the lower D and E frames. The only missing spins on all unordered pairs are $L=1,3,5$ for D1 with itself and $L=1$ for D1 with D2. The E columns take 17 dimensions. D0 and D2 add 1 and 9. The D1 coefficient range is orthogonal to E and D0. Its projection onto the D2 range is a rank-one **angular tensor** $B_v$ connecting spins 3 and 4. Here rank one means transformation as a vector, not matrix rank. Write the remaining part as $C$ with $h$ extra complex rows.

In a real tesseral basis the spin-3 orbit of right weight zero is real. The visible even spins span all real symmetric forms, so
$$
 \operatorname{Re}(C^\dagger C)=I-\operatorname{Re}(B_v^\dagger B_v).
$$
For a real axis $z$, the squared coefficients coupling $(3,m)$ with $(1,0)$ to $(4,m)$ are $(16-m^2)/28$. Rotate this identity and split $v=a+ib$ into real vectors. Diagonalizing $aa^T+bb^T$ gives eigenvalues $\alpha\ge\beta\ge0,0$. With rotation generators $J_x,J_y$ in spin 3,
$$
 \operatorname{Re}(B_v^\dagger B_v)=
 [16(\alpha+\beta)I-\alpha J_x^2-\beta J_y^2]/28 .
$$
For $\alpha>\beta$ the weighted sum of squares splits by magnetic parity into two symmetric tridiagonal blocks, with all neighboring entries nonzero from $(\alpha-\beta)(J_+^2+J_-^2)/4$. An eigenvector in either block is fixed by its first component via the recurrence. Each eigenvalue therefore has multiplicity at most two across both. For $\alpha=\beta>0$ the same bound follows from the $m^2$ spectrum. If $v=0$ the remainder is the full identity. The real Gram of $C$ therefore has rank at least five. Each complex row contributes at most two, hence $h\ge3$. The lower frame needs at least $17+1+9+3=30$.

### Construct all 30

Take D0 constant and D2 the spin-4 column with right weight 2. Let $x_m=D^3_{m0}(g)$. Place $\sqrt{1-m^2/16}\,x_m$ in the spin-4 rows indexed by $m=-3,\ldots,3$. This is the axial vector coupling above, orthogonal to D2 since spin one cannot carry right weight two. Add three complex rows $\sqrt{2}(m/4)x_m$ for $m=1,2,3$. Since $|x_m|=|x_{-m}|$, the missing squared norm is restored exactly. Together with E in its own 17 rows the six lower columns now fit. The ordinary disjoint U and N blocks use 28, padded to 30.

To extend smoothly, first undo the spin-4 rotation. D2 becomes the weight-2 unit vector. The spin-4 part of the new D1 vector $y$ has weights only $-1,0,1$ by vector covariance. The weight-3 unit vector $e$ is orthogonal to both columns. The unitary $I-(e-y)(e-y)^\dagger$ swaps $e$ and $y$ and fixes D2. Restore the rotation and complete the other blocks normally. With upper and lower unitary completions $F_+,F_-$ the common exchange is
$$
 W=F_+\,\operatorname{diag}(M_Q,M_L,I_{24})\,F_-^\dagger .
$$
The [tests](../tests/test_systems_seed_minimum.py) check both directions, including at the poles of the angular chart. The unused columns supply a mathematical completion only. Their physical exclusion, a kinetic term selecting these frames, and a parent mechanism generating the mixing remain open.
