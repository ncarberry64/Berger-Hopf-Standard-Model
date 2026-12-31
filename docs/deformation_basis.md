# Smooth harmonics for the mean, double and mixed deformations

[Parent deformation](BHSM_DEFORMATION.md) · [First angular basis](coupled_geometry.md) · [Calculation](../src/bhsm/systems/deformation_basis.py) · [Tests](../tests/test_systems_deformation_basis.py)

A product of two first harmonics can force a mean change, a double or a pattern involving both angles. The low degrees are different for these sectors. For example a shift with angular numbers $(1,1)$ includes a single Killing vector with curl $+2$. The sector $(2,0)$ has no such vector.

## Build from a smooth frame

Use the increasing-$y$ orthonormal frame $(r,\phi,\psi)$ with $x=\sqrt y$, $z=\sqrt{1-y}$ and $\partial_r=2xz\partial_y$. Put
$$
 E_0=(0,x,z),\qquad E_+=e^{i(\phi+\psi)}(i,-z,x)/\sqrt 2,\qquad E_-=\bar E_+.
$$
These are the complex orthonormal combinations of the three positive-curl Killing fields. They are smooth on the sphere even where the polar frame itself degenerates. Under the non-conjugated product $E_\pm\cdot E_\pm=0$ and $E_+\cdot E_-=1$. Take the weight-$p$ vectors $U_{1,p}=E_p$ with $p=-1,0,1$. The five weight tensors are
$$
 U_{2,\pm2}=E_\pm E_\pm,\quad
 U_{2,\pm1}=(E_\pm E_0+E_0E_\pm)/\sqrt 2,\quad
 U_{2,0}=(2E_0E_0-E_+E_--E_-E_+)/\sqrt 6
$$
where juxtaposition means an outer product. The tensor frame is trace free and orthonormal under Hermitian contraction.

Write $Y^d_{a,b}$ for the [normalized Jacobi harmonic](selection_modes.md) of degree $d$ with angular numbers $a,b$. Its polynomial index is $(d-|a|-|b|)/2$. For rank $s=1,2$ use the sum
$$
 \sum_{p=-s}^s
 (-1)^{(|n|+|p|-|n-p|)/2}
 \sqrt{\frac{\binom d{(d+m+n)/2-p}\binom{2s}{s+p}}
 {\binom{d+2s}{(d+m+n)/2+s}}}\,
 Y^d_{m-p,n-p}U_{s,p}.
$$
Omit inadmissible Jacobi indices. Every product has the same Fourier phase. The factors $i$ in the radial components are retained, including the sign of a component with two radial indices. Reflection in $\psi$ gives the opposite curl family by first using $(m,-n)$ and then reversing each $\psi$ index.

## Check the coupling and the cutoff

The real frame $K_1=\sqrt2\operatorname{Re}E_+$, $K_2=\sqrt2\operatorname{Im}E_+$, $K_3=E_0$ satisfies $\nabla_i K_{aj}=\epsilon_{ijk}K_{ak}$. Its generator $J_a=-iK_a/2$ on scalar coefficients has $J^2=d(d+2)/4$. The spin generator $S_a$ is $i$ times cross product on each frame index, summed over indices. Curl on a pure frame tensor contributes $s+1$. Curl on its scalar coefficient contributes $2J\cdot S/s$ after symmetrizing. The largest combined spin $d/2+s$ therefore gives curl $d+s+1$. Divergence has rank $s-1$ and cannot carry this largest spin at fixed $d$. For rank two this also eliminates the antisymmetric part of the curl.

The maximal spin weights follow by repeated lowering of the highest weight. Distributing the lowering operations between the two factors gives the binomial coefficient ratio above. In the stated Jacobi convention the sign depends on crossing the second angular exponent through zero. Equivalently the ratio of successive signs from $p$ to $p+1$ is $(-1)^{(|p+1|-|p|+|n-p|-|n-p-1|)/2}$. Direct covariant differentiation in the tests checks this choice against curl and divergence without using the spin decomposition.

For positive curl the two angular weights give $d\ge\max(|m-n|,|m+n|-2s)$ in steps of two. At degree $\ell=d+s$ each curl sign has $(\ell+1)^2-s^2$ weights summing over angles. This also follows by counting the two weight ranges of lengths $d+1$ and $d+2s+1$. For scalar count $N$ put $D=|m|+|n|+2N-2$. Keep scalar degrees through $D$, vector degrees through $D+1$ and tensor degrees through $D$. The largest flight frequency of a vector or tensor contracted with the reference velocity is at most $d$ since each Killing contraction is constant along a reference geodesic.

The implementation returns scalar $-\Delta$ eigenvalues, signed vector and tensor curls and tensor stiffness $\kappa=(\ell+1)^2-1$. It includes the following counts for the five forced sectors.

| Sector | Vector rows | Tensor rows | Signed Killing curls |
|---|---:|---:|---|
| $(0,0)$ | $2N$ | $2N-2$ | $+2,-2$ |
| $(2,0),(0,2)$ | $2N$ | $2N-2$ | none |
| $(1,1)$ | $2N+1$ | $2N-1$ | $+2$ |
| $(1,-1)$ | $2N+1$ | $2N-1$ | $-2$ |

The tests also compare the full $(1,0)$ span to the earlier shift and shear families, check endpoint values, compare interior component derivatives to finite differences and verify orthonormality in $dy$ with normalized angular averages.
