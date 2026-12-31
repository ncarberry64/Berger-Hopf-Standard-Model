# Which combinations of the 21 levels can repeat without mixing?

[Study](BHSM_LEVEL_EXCHANGE.md) · [Seven initial levels](recurrence_levels.md) · [Angular selection](recurrence_maxwell.md) · [Calculation](../src/bhsm/systems/exchange_support.py) · [Tests](../tests/test_systems_exchange_support.py)

**No mixture of five through eleven occupied levels passes both the angular and shear tests in the free comparison.** In the central thirteen levels the only possibilities are one level or two of opposite sign, with the closest opposite-sign pair excluded. Across the full starting block some widely separated pairs and a few tuned combinations escape. Any other possibility needs at least twelve occupied levels, both signs and at least nine adjacent products acting together.

The calculation uses the winding-five first block, radial order ten, angular degree seven, the two retained shear shapes, inertia $1/48$ and partial reflection. Allow any complex amplitudes in the massless free comparison. Only the matter terms in angular momentum and shear pressure are supplied to the linear optical flow. The [two angular fields](cycle_source.md) and [shear responses](cycle_shear.md) must admit a periodic history with zero mixing. The test does not impose the full Maxwell, charged or diagonal pressure equations. Changes in the column, the other mass block and electromagnetic contributions can change these restrictions.

## What the support counts mean

A support is the set of levels with strictly nonzero amplitude. Use the [unnormalized Jacobi vectors](recurrence_levels.md#work-backward-from-the-permitted-angular-spectrum) $u_k$ for $-10\le k\le10$. Write $c(t)=\sum_k c_k u_k e^{-iE_kt}$ with $E_k=2k-11/2$ for $k<0$ and $2k+13/2$ otherwise. The amplitudes here multiply the unnormalized vectors. For $i<j$ define $x_{ij}=\bar c_j c_i$. Its frequency is $2r$ with $r=j-i+6\mathbf1_{i<0\le j}$.

The enumeration checks all $2^{21}-1$ nonempty supports. For every support of size at most eleven the test decides if **some** amplitudes on exactly that support work.

| Occupied levels | Supports admitting compatible amplitudes |
|---:|---:|
| 1 | 21 |
| 2 | 118 |
| 3 | 90 |
| 4 | 30 |
| 5–11 | 0 |

Of these 259 supports, 239 have no gap at or below 14. Every amplitude choice on them passes the two tests. For example, the transition $(0,8)$ is invisible to the seven angular moments. The remaining 20 supports require cancellation.

* Nineteen require one scalar equation at frequency 14 with at least two nonzero products. Choose each product nonzero so their weighted sum vanishes. At one fixed positive frequency the edges form disjoint paths, since the levels are distinct and energy increases at every step. Starting at each path's first vertex, choose successive amplitudes to realize those products, then normalize the whole column. There are no other restricted gaps on these supports.
* The support $(-9,-4,4,9)$ works precisely when $x_{4,9}=-(1720/33)x_{-9,-4}$. These are the only two restricted edges. Their spatial rows are proportional at frequency 10. A general choice of phases and sizes fails.

Of the supports of size 12–21, **85,303 remain undecided**. They pass necessary counting tests. The calculation does not construct a compatible dense mixture. The central thirteen $-6,\ldots,6$ contain no such candidate. The exceptional cancellations above all need a more distant level. On the central thirteen the allowed opposite-sign pairs are exactly those other than $(-1,0)$.

## Which products must cancel?

At $1\le r\le6$, opposite signs cannot contribute. The [free transition rule](recurrence_maxwell.md#consequence-for-the-angular-flow) makes angular rows $j<r$ vanish. The [zero-loss response](cycle_source.md#from-a-permitted-field-to-the-required-source) fixes all other rows from those, so they too must vanish. Collect rows $r,\ldots,7$ using the earlier exact integrals, stripping the row factor $\sqrt{j+1}$.

At $r=1,2$ append the [shear compatibility equation](cycle_shear.md#which-pressure-is-necessary). For two endpoint-stripped columns $(u,d)$ and $(a,b)$, with $z=1-y$, the appended entries are
$$
 \int_0^1 y^5\left[-5zua+(6z+y)yz\,db-5yz(ub+da)\right]
       \left(5y^2-5y+1+\eta_r\right)dy ,
 \qquad \eta_1=1/504,\quad \eta_2=-1/756 .
$$
This follows from the [shear vertex](../src/bhsm/systems/directional_vertices.py) after removing $2\sqrt{42}$. The scalar Gauss term vanishes on the pure shear shapes. The direct vertex check includes both pressure rows.

| Frequency | Same-sign products | Independent equations | Maximal minors tested | Dependent subsets |
|---:|---:|---:|---:|---:|
| 2 | 19 | 8 | 75,582 | 0 |
| 4 | 17 | 7 | 19,448 | 0 |
| 6 | 15 | 5 | 3,003 | 0 |
| 8 | 13 | 4 | 715 | 0 |
| 10 | 11 | 3 | 165 | 9 |
| 12 | 9 | 2 | 36 | 0 |
| 14 | 7 | 1 | 7 | 0 |

The calculation tests determinants modulo the prime $1,000,003$. A nonzero residue proves independence over the rationals and hence over the complex numbers. It eliminates without division, exchanging rows for a nonzero pivot and replacing each trailing entry by its two-by-two cross product with the pivot. All nine exceptional triples at frequency 10 contain the same proportional pair, checked directly by rational equality. A third product in one of these triples would be forced to zero since it is independent of the shared column. In all other cases any nonempty set of at most the rank many products is excluded. In particular, cancellation at frequency two requires at least nine products. Adjusting one relative phase cannot supply the missing spatial conditions.

## Why the nearest opposite-sign pair is special

At frequency 14 only the same-sign products seven indices apart and $(-1,0)$ can contribute. The same-sign products have only row seven and each coefficient there is nonzero. The opposite-sign pair also drives the active rows one through six. The single remaining equation is the seventh row after subtracting the source generated by those six rows. This coefficient is small for $(-1,0)$, so the test uses exact elimination.

Let $R_{14}$ be the $7\times6$ [field-to-source map](cycle_source.md#from-a-permitted-field-to-the-required-source). Append the mixed angular column and divide each row $j$ and each original column $j$ by $\sqrt{2(j+1)}$. An overall nonzero factor on the mixed column restores its rational integrals. The diagonal contribution is then $j(j+2)/(6(j+1))$. The layer uses the polynomial operator
$$
 L=-4\left[y(1-y)\partial_y^2+(3/2-5y/2)\partial_y\right],
 \qquad V_i=(196-L)^{-1}L P_i^{(0,1)}(2y-1).
$$
This is precisely the relative velocity on the active polynomial, including the zero rigid multiplier. The layer moment uses weight $3\sqrt y/2$.

For the sky write the age latitude as $(1+b+c\cos 2a+s\sin 2a)/2$ in the [cut coordinates](cycle_source.md#an-explicit-fourth-harmonic). Its Laurent coefficients at $0,\pm2$ are $(1+b)/2,(c\mp i s)/4$. Expand the powers through seven using pairs of coefficients for $1,i s$ with $(i s)^2=-4y(1-y)(1-t)\sin^2\varphi$. Retain the translating column at age frequency $-14$ fixed by the layer trace. Odd terms in $s$ integrate to zero. After contraction with the other symbol and inclusion of $u^2=yt$, each variable $y,t,\sin^2\varphi$ has degree at most fifteen. Their independent moments of order $k$ are $1/(2k+1),1/(k+1),\binom{2k}{k}/4^k$. Interpolation at the sixteen integers zero through fifteen integrates these polynomials exactly modulo the same prime. The final elimination pivot is **81,458**, proving a nonzero mixed coefficient. Thus this pair alone fails at frequency 14. At every higher frequency the angular map has full range and the shear equations have no remaining restrictions.

## Why the counts alone miss 45 exclusions

Enumerate the occupied edges at each gap. Retain no edges, more edges than the rank, or the single proportional pair above. Include the mixed edge in the one-row test at frequency 14. This leaves 45 candidates of sizes five through eleven. The products cannot be varied independently. Whenever three consecutive vertices of a step $r$ are occupied,
$$
 x_{i,i+r}\,x_{i+r,i+2r}=|c_{i+r}|^2 x_{i,i+2r}.
$$

For every one of the 45 supports, take the smallest same-sign step $r$. It is one, two or three. Every doubled edge has an occupied midpoint, and the matrix for the first step has nullity one or two. The code verifies these facts while assembling the paths. Let $N$ be the equation matrix for step $2r$ restricted to the actual doubled edges.

**Real product ratios.** For nullity one, the adjacent products equal a common complex scalar times the rational vector of signed maximal minors. For nullity two, take the two such vectors $a,b$ on the first and last rank-plus-one columns, padded by a zero at opposite ends. If their coefficient ratio is real the products are proportional to $a+t b$ with real $t$. The missing projective endpoint and any root giving zero on an occupied edge are excluded. It suffices to check one rational point per open sign interval.

In either case multiply adjacent signs to obtain the doubled signs. The midpoint factors above are positive. The columns of $N$ multiplied by the doubled signs would have to admit a positive dependence. Normalizing the weights would put zero in their convex hull. By elimination of affine dependencies one would need at most $1+\operatorname{rank}N$ columns. Smaller subsets are independent. On every subset of that size the signed minors give coefficients of both signs. This excludes the required dependence.

**Complex product ratios.** For nullity two with nonreal $t$, define the row $q_e=(a_i a_j,a_i b_j+b_i a_j,b_i b_j)$ for the adjacent product indices $i,j$ forming doubled edge $e$. With these rows stacked into $Q$ and $D_{ee}=1/|c_{\rm midpoint}|^2>0$, the matrix $NDQ$ would annihilate $(1,t,t^2)^T$. Its real and imaginary parts are independent, so the real matrix would have rank at most one.

The following certificate proves rank at least two. Use zero-based edge indices ordered by increasing lower level. Let $m$ be the row count of $N$, choose $m-2$ fixed columns $N_F$ and one row $q_h$. For step one take $F=(0,1,2,3,4)$ and $h=6$. For step two take $F=(0,2)$ and $h=1$. These are the only nullity-two cases. Expand
$$
 \det\begin{pmatrix} N_F & NDQ\\ 0 & q_h\end{pmatrix}
 =\sum_{i<j}D_{ii}D_{jj}
    \det[N_F,N_i,N_j]\,\det[q_h;q_i;q_j].
$$
The last determinant stacks three rows. Terms with repeated indices vanish. The other coefficients have one strict sign by rational calculation, so the determinant cannot vanish. Rank one would make it zero. This removes the remaining complex possibilities without fitting amplitudes or evolving a trial state.
