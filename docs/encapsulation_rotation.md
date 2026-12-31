# What survives a common rotation?

[Overview](BHSM_ENCAPSULATION.md) · [Angular calculation](encapsulation_contact.md) · [Calculation](../src/bhsm/systems/encapsulation_rotation.py) · [Checks](../tests/test_systems_encapsulation_rotation.py)

**A single angular calculation can count the surface pulling on a field that has been held fixed in the wrong place.** To separate this from a true change of shape, use the fact that a common rotation of a surface and its entire field in a uniform parent costs zero energy. The comparison below includes the static field of the original surface as well as the field due to its displacement.

This is an independent static limit. Use the [scalar action](selection_joint.md#gravitational-equations-and-constraints) about a unit radiation sphere and the [same surface area law](identity_pressure.md#derive-the-moving-normal-force). The bath has uniform phase occupation as a function of conserved energy. A static lapse $1+h$ then gives optical intensity proportional to $(1+h)^{-4}$, hence density response $-6h$ in the convention $\gamma I=3/2$. Both sides match. This compares neighboring stationary states. It does not assert that echoes prepare this occupation or that the charged parent's stationary streams are uniform.

## Account for the undisplaced surface

Work to first order in the relative strength $w$ of the gravitating surface after dividing its normal equation by its local tension. For a normalized scalar harmonic of degree $\ell\ge2$, put $k=\ell(\ell+2)$. At zero frequency the spatial scale and lapse block and the surface source direction are

$$
 M=\begin{pmatrix}-6(k-2)&-2k\\-2k&-6\end{pmatrix},
 \qquad b=\binom{3}{1}.
$$

The source is the variation of $S^3F$ in the surface action. Eliminating both fields gives the kernel eigenvalue

$$
 R_\ell=-b^TM^{-1}b=\frac{2}{k-3}-\frac{1}{2(k-6)} .
$$

The homogeneous part is held fixed. Degree one is degenerate and omitted in the whole calculation. Both omissions preserve rotational symmetry. Use normalized volume on the three-sphere and area divided by that same volume on the tube, so the central tube has area one.

For a surface $\Sigma$ let $a_\Sigma$ be its area measure. To second order in $w$ the static functional is
$w\,{\rm Area}(\Sigma)+w^2\langle a_\Sigma,R a_\Sigma\rangle/2$.
At the central tube the area density has zero first derivative. The first variation of the source tested against a scalar $H$ is therefore $\int q\,\partial_x H$ on the tube. Varying both factors of the source once gives a positive sum $B_{mn}$ of squared radial derivatives weighted by $R_\ell$ for the $(m,n)$ displacement.

There is also a term in which one factor varies **twice**. Write $V=R a_{\Sigma_0}$. It depends only on latitude and is symmetric across the central tube. For a displacement normalized to unit mean square, the second term is $V(0)K_{mn}+V''(0)$, where zero now denotes distance from the tube and $K_{mn}=2(m^2+n^2)-4$. The area coefficient cancels upon division by $w[1+wV(0)]$. Use a smooth rotationally invariant kernel first so these derivatives are defined.

An infinitesimal rotation mixing the complex coordinates has normal component proportional to $\cos(\phi-\psi)$, with a second rotation giving $\cos(\phi+\psi)$. There is no first variation of the total energy by symmetry. Thus the rotation costs zero at second order. Since $K_{11}=0$, this fixes $V''(0)=-B_{11}$ for **every common smoothing**. In the first angular direction the normalized stiffness becomes

$$
 K_{10}^{\rm eff}=-2+w\,(B_{10}-B_{11})+O(w^2).
$$

The order statement holds at fixed smoothing. Only the displayed first derivative is taken into the thin limit. The discarded terms need not be uniform in the smoothing scale. With just the displaced source the first radial profile gives $B_{10}=1.38889$, and 32 profiles give $31.10296$. Counting that sum alone would give an arbitrarily strong apparent restoration.

## Evaluate the finite difference directly

Let $t=\cos\theta$ be the dot product in four ambient coordinates. For normalized volume the zonal kernel of degree $\ell$ is $(\ell+1)\sin((\ell+1)\theta)/\sin\theta$. Summing the inverse of $k-a$ over these kernels gives
$\pi\sin(p(\pi-\theta))/(2\sin\theta\sin(\pi p))$ with $p=\sqrt{1+a}$. This identity follows by expanding the numerator in a sine series on $(0,\pi)$. Remove $4t/(4-p^2)$ before taking the finite limit $p\to2$. Up to a constant the combination for $R$ is

$$
 R(t)=\frac{(\pi-\theta)\cos(2\theta)
 -\pi\sin(\sqrt7(\pi-\theta))/(4\sin(\sqrt7\pi))}{\sin\theta}
 -\frac76 t .
$$

For angle differences $\alpha,\beta$ on the central tube write $t=(\cos\alpha+\cos\beta)/2$ and $d=(\cos\beta-\cos\alpha)/2$. Moving each endpoint in its own normal gives the mixed derivative $tR'(t)+d^2R''(t)$. Project onto the first bend and subtract the rotation. The required coefficient is the torus mean of

$$
 [\cos\alpha-\cos\alpha\cos\beta]\,[tR'(t)+d^2R''(t)] .
$$

The first bracket vanishes quadratically at coincidence. The mixed derivative grows at most as inverse distance cubed, so the product is integrable in two dimensions. The same limit follows by softening the short-distance singularity in the zonal kernel at a common angular radius, with the softened derivatives bounded by the corresponding inverse powers of distance. We integrate the two triangles in $[0,\pi]^2$ using $(\alpha,\beta)=(\pi r,\pi r v)$ and its exchange.

**The numerical result is $B_{10}-B_{11}=0.35564818$.** Orders 40 and 80 agree within $2\times10^{-12}$. A separate harmonic sum with weights $\exp[-k/N^2]$ gives the following check.

| $N$ | Bend alone | Rotation alone | Difference |
|---:|---:|---:|---:|
| 64 | 26.1935 | 25.8508 | 0.342705 |
| 128 | 53.2870 | 52.9379 | 0.349106 |
| 256 | 107.4556 | 107.1033 | 0.352360 |
| 512 | 215.7833 | 215.4293 | 0.354000 |

Linear extrapolation in $1/N$ from the last two rows gives 0.35563945. This corroborates the integral numerically. The small positive coefficient gives a restoring contribution, while the bare stiffness remains negative at sufficiently weak coupling. No finite coupling threshold is inferred from this expansion.

If the seed fixes an orientation, only the **joint** rotation of seed, contact and environment has this symmetry. A relative bend can have a distinct cost. The uniform coefficient cannot be subtracted from the charged moving equations. The test identifies why the stationary geometry has to include the original contact stress before attributing the apparent gain to an intrinsic binding of the seed.
