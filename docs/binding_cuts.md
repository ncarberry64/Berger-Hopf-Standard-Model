# How much charge can one optical region retain?

[Binding study](BHSM_BINDING.md) · [Optical contact](binding_contact.md) · [Calculation](../src/bhsm/systems/binding_cuts.py) · [Tests](../tests/test_systems_binding_cuts.py)

A single round cap or a single solid Hopf tube cannot isolate 90% of one charge under the optical assumptions below. Even an arbitrarily concentrated return is subject to this obstruction. The region **between two linked tubes** has two bounding surfaces and falls outside this one-cut result.

## One flux and one volume

Use the unit optical three-sphere with probability measure, $\beta\Delta N=1-g$, $N>0$, $\int N^3=1$ and nonnegative return density $g$ of integral one. The child has uniform optical source in this comparison. Fix an instant satisfying the volume condition. The charge contrast inside a cut is the integrated excess of child over return, with the electron charge sign removed.

Let $y$ be the fractional optical volume inside nested copies of the chosen shape. For a cap of radius $\theta$, $y=(\theta-\sin\theta\cos\theta)/\pi$. The Hopf tube uses $y$ equal to one squared complex coordinate. For each family the level sets have constant $K=|\nabla y|^2$,
$$
 K_{\rm cap}=4\sin^4\theta/\pi^2,\qquad K_{\rm tube}=4y(1-y).
$$
Averaging over the shape-preserving isometries leaves every cut integral unchanged. Write $U=\beta\overline N$ for the scaled average and $G(y)=\int_0^y\overline g(s)\,ds$. Integration of the Laplacian and Jensen's inequality give
$$
 K U'=Q=y-G,\qquad Q'\le1,\qquad \int_0^1 U^3\,dy\le\beta^3.
$$
The argument covers arbitrary placement of the return, including angular variation. A negative reading is covered by the complementary cap or tube.

## An explicit ceiling

Suppose $Q(a)=q>0$. Then $\ell=a-q\ge0$ and $Q(y)\ge y-\ell$ on $[\ell,a]$. Consequently
$$
 U(\ell+x)\ge\int_0^x \frac{z}{K(\ell+z)}\,dz,\qquad 0\le x\le q .
$$
Replacing $K$ by its maximum gives $q^7\le7(2\beta K_{\max})^3$.

Keep the variation across the surface by using $K\le K_{\max}[1-4(y-1/2)^2]$ for both shapes. For a cap it suffices to show $\cos\theta\sqrt{1+\sin^2\theta}\ge1-2y$ on the first half. The difference vanishes at both ends and its derivative is $\sin^2\theta(4/\pi-2\sin\theta/\sqrt{1+\sin^2\theta})$, changing sign once from positive to negative.

Take independent $X,V$ on $(0,q)$ and $(0,1)$ with densities $7x^6/q^7$ and $2v$. Then
$$
 \beta^3\ge\frac{q^7}{56}\mathbb E_X
    \left[\left(\mathbb E_V\frac1{K(\ell+XV)}\right)^3\right]
 \ge\frac{q^7}{56K_{\max}^3(1-7q^2/36)^3}.
$$
The last step applies Jensen to the cube and the reciprocal, using $\mathrm{Var}(XV)=7q^2/144$. With the saved $\beta\simeq0.140839$ this gives ceilings 0.509524 for a cap and 0.731876 for a tube, rounded up. Neither depends on locating a numerical optimum.

## A sharp envelope at a specified cut

Write $h=\int_\ell^a (s-\ell)/K(s)\,ds$. Choose $r\in(a,1]$ such that $\int_a^r(r-s)/K(s)\,ds=h$ if possible. Otherwise set $r=1$. Define the lower envelope
$$
 L(y)=
 \begin{cases}
 0 & y<\ell,\\
 \displaystyle\int_\ell^y(s-\ell)/K(s)\,ds & \ell\le y\le a,\\
 \displaystyle h+\int_a^y(s-r)/K(s)\,ds & a<y\le r,\\
 0 & y>r .
 \end{cases}
$$

The part up to the cut follows from the flux bound. If $r<1$, $U-L$ is nonnegative at $a,r$ and $(K(U-L)')'\le0$ between them. It is concave in the coordinate $\int dy/K$ and stays nonnegative. For $r=1$ the bound follows instead from $Q(y)\ge y-1$. Thus the necessary volume cost is $\int L^3\le\beta^3$.

This lower cost is an infimum. Put return density one outside $[\ell,r]$, zero inside except for a layer of total return $r-\ell$ immediately **outside** $a$. In the thin-layer limit the flux drops from $q$ to $a-r$ there. The lapse can approach $L/\beta$ from above. Ordinary thin layers approximate the atom, and smooth approximations may be taken while preserving the return on each side of the cut. If there is strict volume slack, add a positive constant to reach unit mean cube. At equality a strictly positive lapse cannot reach this envelope since $L(\ell)=0$. These are geometric admissibility statements. The material work, flow speeds and curvature needed for very narrow layers have yet to be supplied.

For a fixed $q$ the code searches over $q\le a<1$ and solves for the volume threshold. Primitives of $(y-d)/K(y)$ are $-(\theta-\pi d)\cot\theta/2$ for the cap and $-[d\log y+(1-d)\log(1-y)]/4$ for the tube. Comparing 64 and 128 quadrature points gives the same displayed charge thresholds.

| Shape | Estimated supremum of contrast | Cut volume $a$ | $\ell$ | $r$ |
|---|---:|---:|---:|---:|
| Round cap | 0.453752 | 0.671942 | 0.218190 | 0.993462 |
| Solid Hopf tube | 0.637915 | 0.773138 | 0.135223 | 1.000000 |

The bounded scalar search is numerical. No global optimality or interval certification is claimed for the table. The analytic ceilings already exclude a single cut of either family as the required enclosing surface in this model.
