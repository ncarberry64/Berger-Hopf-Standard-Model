# Both circulation regions on a changing surface

[Initial overlap and invariant](overlap_budget.md) · [Mean rotation equations](sixth_balance.md) · [Calculation](../src/bhsm/systems/joint_allowance.py) · [Numerical results](../artifacts/systems/joint_allowance.json)

**Can free timing supply both regions?** For the two prepared overlaps, even the *averages* of the saved narrow regions require a change elsewhere. At fixed mean passing energy relative to the moving parent, the original cap readings cannot coexist with the saved passing rotation. A separate test reaches the same exclusion if the two directions of pressure and flow are resolved in just two bins per region, with no rotation requirement. The calculations leave a different distribution of support or a transfer from the other fields open. Neither identifies which profile the contact must maintain.

## Which histories enter

Take the [round, initially balanced trials](overlap_budget.md) and their optional normalized cubic perturbation through $|\epsilon|=0.001$. The surface is continuous. Use complete simultaneous slices, normal observers, proper volume $V$ in the inherited units, and $a=V^{1/3}$. Write $E=a\int I$ for the *passing* energy including this factor. Integrals use proper volume and normalized sky $d\Omega/(4\pi)$. Apply the same factor to regional energy, momentum and pressure. Measure the actual fields on each slice before averaging with any common nonnegative normalized time weights, for example in volume-averaged normal proper time. Thus $\bar E$ means the average of the product. A uniform conformal dilation cancels. Relative deformation, changes in passing energy and motion of the two disjoint regions are allowed.

The initial optical inventory $N_0=\int I_0^{3/4}$ survives homogeneous collisionless propagation even on a changing metric. The bounds also work if this inventory increases. Loss or conversion would need a different law. For any positive angular function $G(x,v)$ with $\langle G^{-3}\rangle_\Omega\le1$ at each point, Hölder gives

$$
N_0^{4/3}\le a\int G I,\qquad
\overline{a\int (1-G)I}\le\bar E-N_0^{4/3}=A.
$$

This applies separately on every slice before averaging. The labels of individual rays need never repeat. The inequality permits any exchange between regions and their exterior on this surface. No exterior supply has been introduced.

### A tighter launch estimate

In the [initial spinor formula](overlap_budget.md), the absolute value of the concave quadratic $j/f$ is at most 7 up to $y=3/4$ by its endpoints and vertex, then at most 15. The corresponding maxima of $f/\sqrt y$ occur at $9/19$ and $3/4$. Together with the reflected bound this gives $1260<I_0<1540$ for the unperturbed monopole and dipole. Reuse the degree-four inventory enclosure and the cubic variance $62.5$. At $q=|\epsilon|/\gamma$ the signed perturbation lowers the inventory by an amount between

$$
\frac{3(62.5)q^2}{32(1540+80q)^{5/4}}
\quad\text{and}\quad
\frac{3(62.5)q^2}{32(1260-80q)^{5/4}} .
$$

The upper loss is increasing through the chosen endpoint. At the reference $\bar E=1408.22356096$ the allowance at $|\epsilon|=0.001$ is in the following intervals, rounded outwards. The upper ends also cover all smaller absolute inputs.

| Preparation | Minimum at endpoint | Maximum through endpoint |
|---|---:|---:|
| Matched energy | 0.09490093 | 0.09691722 |
| Zero current | 0.09543022 | 0.09744651 |

## Keep the old readings and account for rotation

In the upper region take $u$ to be the component along the negative first angle, and in the lower region along the positive second angle, using the local orthonormal frame. On the saved target the cuts are $y\ge 0.900052642116$ and its reflection. Denote the **sums** over the two regions of the scaled moments of $1,u,u^2$ by $e,m,p$. Their reference values are $278.008858715,5.597840401,89.548983294$. Individual values and phases can vary independently. Use the previous positive test

$$
g=c(1-0.016u+0.033u^2),\qquad
c=\langle(1-0.016u+0.033u^2)^{-3}\rangle^{1/3},
\qquad D=e-c(e-0.016m+0.033p).
$$

The calculation uses an upper bound on $c$. The reference $D=0.09389730$ alone fits both endpoint allowances.

Use the same two axial labels as the parent comparison. With $K=\partial_\psi-\partial_\phi$, let $J=\int I\,K\cdot v$ be the ordinary passing rotation difference, $L=\sup_\Sigma|K|/a$ its largest dimensionless lever arm and $k=K/(aL)$. Norms use the instantaneous spatial metric. On the saved state $J=5-(-5)=10$ and $L$ is unity to the displayed precision. The integral of $aI\,k\cdot v$ equals $J/L$. The axial vector need not be Killing. In particular the active rotation can exchange momentum with matter and geometry. This calculation bounds the required mean of the ratio and never assumes conservation of each optical rotation.

Use $G=g+\eta-t k\cdot v$ in the caps and $G=1+\eta_0-t k\cdot v$ elsewhere. With $\eta_0=2t^2/3$ the exterior angular integral is bounded by $(1+\eta_0)/((1+\eta_0)^2-t^2)^2\le1$. Within the caps put $b=\min g$, $\alpha\le\langle g^{-4}\rangle$ and $\beta\ge|\langle u g^{-4}\rangle|$. The angular integrals use degree 12 with absolute remainder bounded by $560(0.049)^{13}/[(1-17(0.049)/14)c^4]$. Fix $t=3(J_* - e_*\beta/\alpha)/(4 E_*)$ from the leading quadratic cost of a dipole on the reference state, then use

$$
\eta=\frac{t\beta+2(b-t)^{-5}t^2(1/3+0.04^2)}{\alpha}.
$$

Indeed $0<\eta<0.04t$ and $b>t$. The degree-one Taylor contribution to $\langle G^{-3}\rangle$ is at most $3(t\beta-\eta\alpha)$, since the transverse components average to zero. The remainder is bounded by $6(b-t)^{-5}(\eta^2+t^2/3)$. This works for every relative direction of the axial vector and the moving cap frame. The exact inequality with $t=0.002333804523$ is

$$
\bar D+t\,\overline{J/L}-\eta\bar e-\eta_0(\bar E-\bar e)\le A .
$$

The cost at the reference means is **0.09892777**. The last column gives the extra scaled passing energy needed if all regional readings and the rotation ratio stay at their reference means. Such energy would have to come from the same system.

| Preparation | Maximum mean $J/L$ at saved energy | Minimum extra scaled passing energy at reference rotation |
|---|---:|---:|
| Matched energy | 9.13851 | 0.00201055 |
| Zero current | 9.36530 | 0.00148126 |

## Let the regions change size

An independent test drops the rotation condition. Let $F$ be the proper volume fraction of the union of both regions on a slice. Apply Hölder separately in the union with $g$ and in the unrestricted complement with 1, then once more over time. This gives

$$
N_0 \le (\bar e-\bar D)^{3/4}\bar F^{1/4}
        +(\bar E-\bar e)^{3/4}(1-\bar F)^{1/4}.
$$

At the reference means the permitted intervals for $\bar F$ lie within $[0.19571904,0.19901623]$ and $[0.19558093,0.19915541]$ respectively. The saved share is $0.19989472$. If that share is kept, the required minimum increases of $\bar E$ are 0.00405639 and 0.00352668. Do not add these to the independent rotation deficits.

**A positive control for the earlier test.** On a unit round slice take equal-width end regions of total share $F=(e-D)/(E-D)=0.19736461$. Inside them use

$$
I=\frac{e}{F}\left[1+\frac{3m}{e}u+
 \frac{15}{2}\left(\frac pe-\frac13\right)P_2(u)\right].
$$

Here $P_j$ is the Legendre polynomial of degree $j$. Outside use $(E-e)(1+dP_3(u))/(1-F)$ in any local angular direction. For $0\le d\le1/8$ the skies are positive and all the old regional readings and total energy are exact by angular orthogonality. The two endpoint inventories 229.86982315 and 229.83116586 bracket both launch enclosures at $|\epsilon|=0.001$. Continuity permits exact inventory agreement. The actual rotation difference is **5.45738** from the round lever arms. A sky can pass the former moment and inventory test while missing much of the required rotation. This example supplies neither the other field constraints nor a path from the release.

## Resolve both directions and leave the whole rotation free

Partition each reference cap into equal widths in $y$, from 1 up to 64 bins per cap. Use disjoint bins each time. The moving comparison requires only their mean projections. Bins can move and change proper size. In each local frame take the two directed tangents above and the radial axis, exchanging the first two roles under reflection. Denote the scaled energy, momentum and pressure tensor of the reference bin by $e_i^*,m_i^*,P_i^*$. Define

$$
l_i=\frac{3m_i^*}{4e_i^*},\qquad
Q_i=\frac{15}{8}\left(\frac{P_i^*}{e_i^*}-\frac{\mathbf1}{3}\right),\qquad
h_i=l_i\cdot v+v^TQ_iv,\qquad c_i=\langle(1-h_i)^{-3}\rangle^{1/3}.
$$

These coefficients come from the first variation of $(1-h)^{-4}$ at isotropy using the second and fourth moments of the unit sky. Only the witness uses that choice. The intensity can be arbitrarily nonlinear. Use $G=c_i(1-h_i)$ in each bin, 1 outside. Positivity follows from $r_i=|l_i|+\|Q_i\|_F<0.053$. A 13 by 25 angular rule integrates the Taylor polynomial through degree 12 in $h_i$ exactly in real arithmetic. Add $105r_i^{13}/(1-16r_i/14)$ for the tail before taking the cube root. The necessary inequality on actual scaled quantities is

$$
\sum_i c_i(l_i\cdot\bar m_i+Q_i:\bar P_i)-\sum_i(c_i-1)\bar e_i\le A .
$$

| Bins in each cap | Narrow cost | Double-width cost |
|---:|---:|---:|
| 1 | 0.09597420 | 0.11990230 |
| 2 | 0.09781472 | 0.12898116 |
| 8 | 0.09843802 | 0.13218165 |
| 32 | 0.09848104 | 0.13240131 |
| 64 | 0.09848336 | 0.13241299 |
| 64, currents only | 0.04392102 | 0.05868253 |

The wider pair replaces the narrow pair. With the same mean bin energies the most permissive launch allows at most **99.461%** of the first sum's reference value in the narrow pair, **86.497%** in the wider pair. These are bounds on one weighted projection. No pointwise weakening of each component follows. Directed currents alone pass the corresponding test. A circulation with different stress remains open.

We reconstruct both halves independently from the saved smooth solution. In the normal frame the intensity scales as $S^{-4}$ and proper volume as $S^3dy$ with conformal factor $S$. Integrate in $\arcsin\sqrt y$ to remove the endpoint square root. Changing 32 to 64 integration nodes per bin changes individual entries by less than $10^{-10}$. These are analytic inequalities evaluated on a numerical reference, without a continuum or machine interval certificate. They require no equilibrium ansatz for the moving histories and do not establish that the comparison state or any alternative is dynamically sustainable.

## Reproduce

From the checkout with the inherited scientific Python environment run

~~~powershell
$env:PYTHONPATH="src;."
$env:OMP_NUM_THREADS="1"
$env:OPENBLAS_NUM_THREADS="1"
$env:MKL_NUM_THREADS="1"
python -B scripts/bhsm_joint_allowance.py --check
python -B -m pytest --noconftest -q -p no:cacheprovider tests/test_systems_joint_allowance.py tests/test_systems_overlap_budget.py
~~~

The [driver](../scripts/bhsm_joint_allowance.py) verifies the original launch artifact. Its write option requires two identical serializations. The [tests](../tests/test_systems_joint_allowance.py) also check oblique rotations, the positive comparison, a separate tensor integral and the common dilation cancellation.
