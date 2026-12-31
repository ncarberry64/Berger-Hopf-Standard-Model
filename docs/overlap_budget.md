# A charged release and the cost of two circulation regions

[Result](BHSM_SIXTH_BALANCE.md) · [Initial spinors](loop_charge_cycle.md) · [Cubic directions](formation_gravity.md) · [Stationary comparison](electron_profile.md) · [Code](../src/bhsm/systems/overlap_budget.py) · [Data](../artifacts/systems/overlap_budget.json)

The parallel first-return study at `a296d94a` asks whether the early charged release, gravitational formation wave and later occupied comparison can share initial data. We use their common sources from the moving-support checkout. The fixed quadratic test of regional energy, momentum and pressure follows the disjoint-region argument of that study's *electron_budget.md*. The cap readings are recomputed here. Neither the earlier meridian at trip 1431 nor a stationary growth rate is inserted into this release.

## Put the charges and passing flow on a common initial slice

Use a unit round hypersphere at release, zero extrinsic curvature, local normal clocks, zero shift, the same $\gamma=\lambda/3$ and $\ell=3/2+\gamma\delta_0$ as the smooth occupied solution. The initial proper volume in units $2\pi^2R^3$ is one. All energy densities use $2\pi^2R^4$ as multiplier. The scalar and vector Einstein constraints require total normal density $C=(3-\ell)/\gamma$ and zero momentum density. Pressures determine subsequent acceleration. This slice need not stay round or static.

Take the two [overlap trials](../artifacts/systems/loop_charge.json). In the positive mass leg write $x=\sqrt y$, $z=\sqrt{1-y}$, $f=2772[y(1-y)]^5$, $U=\sqrt f\,z$, $D=\sqrt f\,b x$ with $|b|=1$, $c=\Re b=(1-E_c)/12$. The lower row's explicit $i$ is stripped off. In the same leg the initial [Dirac operator](../src/bhsm/systems/formation_magnetic.py) gives

$$
 H(U,D)/\sqrt f=(6.5z+b(-12z+6y/z),\ (-6-5.5b)x)
$$

The mass term enters the initially empty orthogonal leg. For the temporal derivative in the [symmetric stress](circulation_stress.md) insert the actual Hamiltonian action. Reflect and exchange the angles for the vacancy. The pair energy is $E_cf$, radial momentum vanishes, and the two angular densities are $j(y),-j(1-y)$ with

$$
 j(y)=f[-1+(26-14c)y-26(1-c)y^2],\qquad
 \mathbf m=(0,j(y)/x,-j(1-y)/z).
$$

The integrals are $+5,-5$. Zero charge density allows zero initial Maxwell data on this slice. The current can be nonzero. Both overlap trials give equatorial energy close to 35.19 compared with 2.44217 for the saved pair and field. Leaving the occupied neutral distribution unchanged misses the round-slice energy requirement. A uniform sky also leaves the two angular momenta uncompensated. The cubic formation input has zero moments through stress at release, so adding it to either choice cannot repair these differences.

The simplest trial with a monopole and dipole only is

$$
 I(y,v)=C-E_cf-3\mathbf m\cdot v .
$$

Because $\langle v_i v_j\rangle=\delta_{ij}/3$, the initial scalar and vector constraints now hold pointwise. This is a chosen angular closure. The exact higher moments during formation remain unknown. With $|j/f|\le15$ by the quadratic extrema, $f/\sqrt y\le2772/512$ and the reflected bound, $I>1040$ everywhere. Tests independently differentiate the two spinors and integrate the full sky.

## Two different responses on that slice

For a real symmetric trace-free cubic $H(X)=T(X,X,X)$ with $\langle H^2\rangle=1/8$ on the unit sphere, include the saved angular perturbation $\epsilon f_0/\gamma$, where $f_0=-5DH-25H(v)$ and $D$ generates the reference great circle. The motions at $\epsilon$ and $-\epsilon$ have equal initial charge, fields, geometry, stress, energy and rotation. Along the circle $-Df_0=-15H(X)-45T(X,v,v)$. Thus, per unit $\epsilon/\gamma$, the stress derivative differs from the zero-input trial by

$$
 \langle vv^T(-Df_0)\rangle=-(\nabla\nabla H)^{\rm TF}.
$$

At a freely falling initial normal frame with unit lapse and zero extrinsic curvature this first difference uses the common initial geometry. The corresponding matter and Maxwell data and their first derivatives agree. The [direction checks](../tests/test_systems_overlap_budget.py) use both signs by linearity and all four stored shapes. A choice of directions can act on the geometry even with all initial stress readings fixed. No later frequency from the radiation-only example has been assumed.

There is a further restriction on exciting the three weak disturbances. In the axially symmetric comparison the overlap is invariant in observables under both rotations. The twin and equal-power Hopf cubics preserve a simultaneous turn of $2\pi/3$ on the two circles. A unique evolution respecting that symmetry can generate only $m+n$ divisible by three in such observables. A first azimuthal disturbance with $(m,n)=(1,0)$ would require symmetry breaking. The stored reference cubic with one azimuthal variation avoids this selection rule. That fact alone cannot determine its overlap with a growing mode.

## How much inventory must pass through formation?

Write $N=\int I^{3/4}dV\,d\Omega/(4\pi)$ over complete normal slices. Homogeneous null transport preserves $N$. Equivalently, the level volume of the associated momentum distribution is preserved by the canonical flow. Locally the intensity scales as the fourth power of a Doppler factor and solid angle as its inverse square. In another frame use the associated current $I^{3/4} k\,d\Omega$ with the null vector $k$ normalized by the observer, contracted with the same slice normal. Mixing that increases this inventory only tightens the test. Gain, loss or exchange of the optical population requires a new balance law.

For the unmodified trial integrate $(C-E_cf-3|\mathbf m|u)^{3/4}$ over $dy\,du/2$. Independently put $d=(E_c(1-f)-3|\mathbf m|u)/(C-E_c)$. Then $|d|<0.27$ by the same bounds and $\langle d\rangle=0$. Expand $(1+d)^{3/4}$ through degree four. The omitted absolute tail in the mean is bounded by $|\binom{3/4}{5}|\langle d^4\rangle\,0.27/0.73$. Even powers of $u$ integrate to $1/(j+1)$ for degree $j$. The remaining moments are polynomials in $y$. The 64 and 96 point checks agree within $10^{-10}$ for the direct integral.

For the cubic change, joint antipodal parity makes the first inventory derivative vanish. The tensor norm is 2 so $|f_0|\le80$. The averages of $(DH)^2,H(v)^2,H(v)DH$ over unit positions and their tangent skies are respectively $5/8,1/8,-1/8$. They follow from $\Delta H=-15H$ and conditioning on $v$ so $\langle XX^T|v\rangle=(1-vv^T)/3$. Hence $\langle f_0^2\rangle=62.5$. At $|\epsilon|\le0.0005$ the largest allowed inventory loss by Taylor's theorem is

$$
 \frac{3}{32}\left(1040-80|\epsilon|/\gamma\right)^{-5/4}
          62.5(\epsilon/\gamma)^2\le0.000233236.
$$

This is a sufficient small-input comparison. It gives no preferred physical amplitude.

## A necessary condition on the occupied region and its partner

At the largest proper gradient of passing energy, $y\ge0.900052642116$, measure normal energy, directed momentum along the negative first angle and pressure along that angle. The three integrated values are $(e,m,p)=(139.00442936,2.79892020,44.77449165)$. Multiplying a stored optical stress by $S^{-4}$ and including proper volume $S^3dy$ leaves $dy/S$. The reflected region uses the positive second direction. Its readings are identical. The remainder is free to rearrange. Identical inequalities hold for averages over simultaneous whole slices with common positive time weights and disjoint regions.

Choose $g=1-0.016u+0.033u^2>0$, $A=\langle g^{-3}\rangle$ and $D=e-A^{1/3}(e-0.016m+0.033p)$. Hölder's inequality on the region bounds its inventory by $(e-D)^{3/4}V_C^{1/4}$. The code uses a degree-12 expansion of $g^{-3}$ with absolute remainder at most $105(0.049)^{13}/(1-16(0.049)/14)$. Applying Hölder once more over the two regions and unconstrained exterior gives

$$
 N_{\rm initial}\le (E-2D)^{3/4}V^{1/4},\qquad 2D\le E-N_{\rm initial}^{4/3}/V^{1/3}.
$$

At the saved passing energy $E=1408.22356096$ and volume $V\simeq1$ the two regions require at least **0.09389730** together. The table gives upper bounds on the right-hand side and the extra passing energy needed if volume and regional readings stay fixed.

| Overlap | Maximum allowance | With cubic uncertainty | Minimum extra energy with that uncertainty |
|---|---:|---:|---:|
| Energy matched | 0.09073262 | 0.09263762 | 0.00125969 |
| Zero current | 0.09126192 | 0.09316691 | 0.00073039 |

One cap alone costs 0.04694865 and passes this necessary test on the unmodified trials. Both caps together fail. The margins are small. These are numerical evaluations on the stored comparison with an analytic tail bound, without continuum or full floating-point interval certification.

At fixed energy and identical readings the lower fractional changes in volume with the cubic uncertainty are $2.68\times10^{-6}$ and $1.56\times10^{-6}$. Such one-variable changes are diagnostic. Under a **common conformal dilation** by $a$ of the same collisionless target, intensity scales as $a^{-4}$, $V$ as $a^3$ and all of $E,e,m,p,D$ as $a^{-1}$. The inventory ceiling stays fixed. Test the actual evolving relative structure and exchange of energy with the geometry before inferring a route to the occupied state.

## Does a stronger change of direction remove the obstruction?

The conclusion depends on which part of the profile is required to agree. As a sensitivity check double the width in the stationary latitude label of each region. The new lower cut is $2(0.900052642116)-1=0.800105284232$. This choice tests an extended part of the same profile. It does not define a new interface. Keep the witness unchanged. Use the two wider regions **in place of** the earlier pair, since the old and new regions overlap.

The unperturbed positive sky obeys $1040<I<1767$. For $q=|\epsilon|/\gamma$ the two-sided Taylor bound on the inventory lost to the angular perturbation is

$$
 \frac{3(62.5)q^2}{32(1767+80q)^{5/4}}
 \ \le\ N(0)-N(\epsilon)\ \le\
 \frac{3(62.5)q^2}{32(1040-80q)^{5/4}} .
$$

At $|\epsilon|=0.001$ that loss lies between 0.00043565 and 0.00097901. Include the signed uncertainty of the unperturbed degree-four expansion above. The availability interval is 0.094265–0.098729 for the energy-matched trial and 0.094794–0.099259 for zero current, rounded outward. The original two-cap witness now passes for both trials. The two wider regions need **0.10561689**. Their necessary condition fails even under the most favorable allowance, by at least 0.00635. Since the loss upper bound increases on this interval, the wider test excludes the whole range $|\epsilon|\le0.001$ at the specified target. Passing the narrower inequality never establishes reachability. A future history should record the evolving regional pressures as well as the apparent local recovery.
