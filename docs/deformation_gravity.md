# Gravitational response to the angular deformation

[Parent deformation](BHSM_DEFORMATION.md) · [Linear shear action](coupled_geometry.md) · [Maxwell variation](deformation_maxwell.md) · [Calculation](../src/bhsm/systems/deformation_gravity.py) · [Tests](../tests/test_systems_deformation_gravity.py)

The linear angular calculation determines a shape and its speed. The same gravitational action also tells us how this motion loads the mean geometry and the additional angular harmonics, and how those changes act on the original motion. The terms below require no restoring coefficient or prescribed change of frequency.

## Keep the dependence on the moving frame

Use the reference three-sphere and the [earlier optical coordinates](coupled_geometry.md#two-shear-families-for-each-axis). Let $s=S+u$, $F=1+h$, $m=\exp Q$, $N=m^{-1}$ in the unit reference orthonormal frame, with trace-free symmetric strain $Q$. All derivatives below are covariant for the reference metric, except for the time derivative. With shift $b$ and line element

$$
 d\ell^2=R^2s^2[-F^2dt^2+m_{ij}(dx^i+b^i dt)(dx^j+b^j dt)],
$$

define the velocity quantities
$$
 d=\dot s-b^i\nabla_i s,\quad
 A_{ij}=\dot m_{ij}-b^k\nabla_k m_{ij}-m_{kj}\nabla_i b^k-m_{ik}\nabla_j b^k,\quad
 T=NA,\qquad D=\nabla_i b^i .
$$

Since $\det m=1$, $\operatorname{tr}T=-2D$. In normalized coordinates the mixed extrinsic curvature, up to a common sign, is $(T+2d\,I/s)/(2sF)$. Taking the difference of the trace of its square and the square of its trace, with measure $Fs^4$, gives

$$
 \mathcal L_K=\frac{1}{F}
 \left[-6d^2+4sdD+s^2\left(\tfrac14\operatorname{tr}T^2-D^2\right)\right].
$$

The divergence terms vanish for the transverse shifts in the main calculation. Keeping them also permits a test with a general shift. A scale perturbation and a tensor perturbation enter the same kinetic expression before taking any variations.

## Reduce curvature to first derivatives

Put $W=Fs^2$. With reference indices, the change in the spatial connection is

$$
 C^k_{ij}=\tfrac12 N^{ka}(\nabla_i m_{ja}+\nabla_j m_{ia}-\nabla_a m_{ij}).
$$

The trace $C^k_{ik}$ vanishes. The Ricci tensor therefore equals $2I_{ij}+\nabla_k C^k_{ij}-C^k_{ia} C^a_{jk}$. Integrate the derivative once by parts on the closed reference space. The identity $\nabla_k N^{ij}=-C^i_{ka}N^{aj}-C^j_{ka}N^{ia}$ contributes two equal quadratic connection terms, leaving one with positive sign. The spatial Lagrangian integrated with the reference measure becomes

$$
 \begin{aligned}
 \mathcal L_S={}& W N^{ij}(2I_{ij}+C^k_{ia}C^a_{jk})
       -(\nabla_k W)N^{ij}C^k_{ij}\\
 &+6F N^{ij}s_i s_j+4s N^{ij}s_i F_j-2\ell Fs^4 .
 \end{aligned}
$$

Here $s_i=\nabla_i s$ and $F_j=\nabla_j F$. The last line is the conformal part. For a real perturbation the metric and the scalar factors are real. Bilinear complex continuation permits separate Fourier coefficients. Products in this density are ordinary products with no conjugation.

## Extract each row of the equations

The gravitational row uses the **negative variation** of $(\mathcal L_S+\mathcal L_K)/(2\gamma)$, with $\gamma=\lambda/3$. This makes it additive with the positive variations of the matter and electromagnetic Hamiltonians. Supply each Fourier component as $e^{i(m\phi+n\psi)-izt}$ times the physical profile and its radial derivative in the increasing-$y$ frame. The covariant derivatives include the rotations of the $\phi$ and $\psi$ directions at rates $\sqrt{(1-y)/y}$ and $-\sqrt{y/(1-y)}$ respectively. The test has the conjugate spatial profile. Integration in time puts $+i\sum z$ on its time derivative, including the growth part of a complex frequency.

For $p$ input waves, introduce a distinct scalar label $a_i$ for each input and retain only powers zero and one of each label. Compute the coefficient of $a_1\cdots a_p$ in the gradient of the Lagrangian with respect to its local variables and first derivatives. The implementation uses the product rule in reverse order, then integrates the resulting coefficients against all tests. This permits arbitrary radial test columns at one angular number without evaluating the full action once for every column.

An action term of degree $p+1$ is needed for a row of degree $p$. The series for $m$ and $N$ are exact through that order. The time and spatial derivatives of $Q^k$ include each position of the differentiated factor. The reciprocal $1/F$ in the kinetic term is needed only through degree $p-1$ because each velocity vanishes on the background. For a repeated wave divide the result by its multiplicity factorial. For example the $\phi,\phi$ load has divisor two and the $\phi,-\phi$ load has divisor one. The implementation distinguishes repeated occurrences by object identity, with one representative per incoming wave. The cubic force on a first harmonic includes contributions from three first-order factors and from a first-order factor paired with a second-order solution.

## Checks and limits

- On a variable scale the tensor stiffness and speed, mixed scalar rows and momentum rows reproduce the [independent linear formula](coupled_geometry.md#curvature-and-kinetic-terms). A separate finite difference evaluates the radial derivatives of the test profiles.
- A direct finite-amplitude calculation uses the matrix exponential and its Fréchet derivative, the unsimplified derivative of $WN$, and the full mixed extrinsic curvature. Interpolating the coefficient linear in the test reproduces each of the first three force orders within $2\times10^{-7}$ on the synthetic sample.
- Repeated labels, independent copies of a wave and the batched linear matrix give the expected combinatorial factors.

These are variations on the specified metric and test space. The spatial integration assumes smooth fields on the closed geometry. A separate material edge would require its own action and boundary terms. Solving the retained rows alone does not verify all unprojected equations or guarantee stability.
