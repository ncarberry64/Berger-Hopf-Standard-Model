# Reading a spin dipole from the electric field and the tide

[Author's surface interpretation](BHSM_SURFACE_AND_BUBBLE.md) · [Current](slice_current.md) · [Stress](slice_stress.md) · [Calculation](../src/bhsm/systems/spin_magnetism.py) · [Tests](../tests/test_systems_spin_magnetism.py)

**A polarized electron packet can have zero translational momentum and a circulating current.** Under the assumptions below, the spatial change of its electric field and the orientation of the spin suffice to reconstruct its direct magnetic field. The spacetime tide from the same packet supplies an independent way to write that relation. Both follow from one source. Neither identity proves that gravitation generates the current.

## Start with the existing local spinor

Use the [intrinsic charged-lepton action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) in a local orthonormal frame with $\hbar=c=1$, fixed positive tree mass $m$, signed charge $q$ and Maxwell stiffness $Z>0$. The hatted convention has $q=-1$ for a single charged leg. Keep the same convention in the sources and field energy. There is no measured mass, photon normalization or quantum anomaly in the calculation.

Consider a smooth localized Pauli packet $\varphi$ of width $L$ with $mL\gg1$, in a flat spatial patch idealized as $\mathbb R^3$. Retain the leading terms in gradients in the frame of its center. Solve a quasistatic comparison with no incoming or externally imposed fields and decaying boundary conditions. A free packet spreads. This is an instantaneous slow-source approximation, with no claim of self-confinement. An isolated leg requires a separate compensator on a compact parent. The saved homogeneous occupation and deficit have different local sources and cannot be substituted here.

Set $n=\varphi^\dagger\varphi$ with $\int n=1$, $\mathbf s=\varphi^\dagger\boldsymbol\sigma\varphi/2$ and $\mathbf p=\operatorname{Im}\varphi^\dagger\nabla\varphi$. Drop the field feedback on the sources at this order. After removing the rest phase, the lower Dirac component is $\chi=-i\boldsymbol\sigma\cdot\nabla\varphi/(2m)$ at leading order. The Pauli product in $j_i=q(\varphi^\dagger\sigma_i\chi+\chi^\dagger\sigma_i\varphi)$ and the two derivatives of the [symmetric stress tensor](slice_stress.md#local-tensor-at-the-lowest-level) give

$$
 \mathbf j=\frac{q}{m}(\mathbf p+\nabla\times\mathbf s),\qquad
 \mathbf g=(T^{0i})=\frac{\mathbf p}{2}+\frac{m\mathbf j}{2q}
 =\mathbf p+\frac12\nabla\times\mathbf s .
$$

The first half of $\mathbf g$ in the middle expression is the spatial derivative. The second comes from the time derivative acting on the rest phase. See also [Sebens, *How Electrons Spin*, Eqs. 19 and 29–32](https://arxiv.org/pdf/1806.01121#page=14) for the factor of two between spin contributions. A phase gradient can supply convection independently.

Take $\mathbf p=0$ pointwise and $\mathbf s=n\mathbf S$ for a constant spin vector. The two curls integrate to zero. Integration by parts gives $\int\mathbf x\times(\nabla\times\mathbf s)=2\int\mathbf s$. Thus

$$
 \int \mathbf x\times\mathbf g=\mathbf S,\qquad
 \boldsymbol\mu=\tfrac12\int\mathbf x\times\mathbf j=\frac q m\mathbf S .
$$

For a pure spin state $|\mathbf S|=1/2$. This reproduces the [minimal tree result](../theory/muon_minimum_pauli_readout_20260930.md) $g_{\rm tree}=2$. It uses the spin representation already present. It does not derive spin from a bubble or count any additional mechanical rotation. The [signed magnetic work test](magnetic_binding.md) probes a matched gap in a calibrated field. Counting the same moment a second time as an extra coupling would change that gap.

## Use the electric field to reconstruct the direct magnetic contribution

Let $A=-\Phi\,dt+\mathbf A\cdot d\mathbf x$, $\mathbf E=-\nabla\Phi$, $\nabla\cdot\mathbf A=0$. With $-\Delta\Phi=qn/Z$ and $-\Delta\mathbf A=\mathbf j/Z$, commuting a constant-spin derivative through the decaying inverse Laplacian yields

$$
 \boxed{\ \mathbf A=\frac{\mathbf S\times\mathbf E}{m},\qquad
 \mathbf B_{\rm direct}=
 \frac{\mathbf S\,\nabla\cdot\mathbf E-(\mathbf S\cdot\nabla)\mathbf E}{m}\ } .
$$

Indeed $-\Delta(\mathbf S\times\mathbf E)=q\nabla n\times\mathbf S/Z$. The candidate is transverse and the boundary condition removes the homogeneous ambiguity. No spherical shape was used. For $\mathbf k\ne0$ the Fourier coefficient is $(q/mZ)[I-\hat{\mathbf k}\hat{\mathbf k}^{T}]\mathbf S\,\hat n(\mathbf k)$. This transverse projection depends on the entire charge distribution. Even where $n$ and its derivatives vanish, the spatial variation of $\mathbf E$ can carry a nonzero magnetic dipole signal. Reversing the spin preserves the electric field and flips the magnetic field.

For any radial profile write $N(r)=4\pi\int_0^r n(u)u^2du$, $c_r=N/(4\pi r^3)$ and $\mathbf S=S\hat{\mathbf z}$. In orthonormal spherical components,

$$
 E_r=\frac{q r c_r}{Z},\quad
 B_r=\frac{2q S c_r}{mZ}\cos\theta,\quad
 B_\theta=\frac{q S}{m Z}(c_r-n)\sin\theta,\qquad
 \frac{q r B_r}{2 E_r}=\boldsymbol\mu\cdot\hat{\mathbf r}.
$$

The last ratio requires $E_r\ne0$ and the **same** polarized density throughout. It cancels the unknown width even inside the source. Switching the charge reverses both fields. The inferred moment still has the signed charge.

## Compare with the curvature sourced by that same packet

As an additional weak-field comparison take signature $(-+++)$, $\kappa=8\pi G$ and the stationary harmonic-gauge form of the [linearized Einstein equation, Carroll, Eq. 6.22](https://arxiv.org/pdf/gr-qc/9712019#page=154). Keep the leading $T_{00}=mn$, $T_{0i}=-g_i$ and neglect higher-order stresses, support, field energy and the effect of the metric on Maxwell's equations. This retains the mass monopole and the leading odd spin term. Put $h_{00}=-2U$, $\mathbf h_0=(h_{0i})$ in Cartesian axes. Then

$$
 \Delta U=\frac{\kappa m}{2}n,\qquad
 \Delta\mathbf h_0=2\kappa\mathbf g,\qquad
 U=-\frac{\kappa m Z}{2q}\Phi,\qquad
 \mathbf h_0=-\frac{\kappa m Z}{q}\mathbf A .
$$

For the radial case $h_{0\phi}=-\omega r^2\sin^2\theta$ in coordinates, with $\omega=\kappa S c_r$. Here the decaying condition fixes the rotating-frame freedom. To compare curvature directly define $D_{ij}=R_{0i0j}=-\partial_i\partial_j h_{00}/2$ and $H_{i\ell}=\epsilon_{\ell jk}R_{0ijk}/2=\partial_i(\nabla\times\mathbf h_0)_\ell/2$ at linear order. These are curvature components in the specified rest frame. The relations give

$$
 D_{ij}=\frac{\kappa m Z}{2q}\partial_i E_j,\qquad
 \boxed{\ \mathbf B_{\rm direct}
 =\frac{2q}{\kappa m^2 Z}[(\operatorname{tr}D)I-D]\mathbf S\ },\qquad
 H_{i\ell}=-\frac{\kappa m Z}{2q}\partial_i B_{{\rm direct},\ell} .
$$

The inverse from $D$ requires $\kappa q\ne0$. It uses a shared charge and mass profile, plus an independent spin orientation. The ordinary tide alone cannot tell the two spin directions apart. The spin-dependent curvature instead determines the gradient of the direct field under these same assumptions. Neither relation authorizes adding a second copy of the dipole. Turning $\kappa$ off at fixed packet gives zero curvature with the original direct magnetic field intact. A conversion through the curved Maxwell operator would have to be calculated separately and vanish with that perturbation.

## Two exact controls and a failure of the inverse

The code uses $n_a=3a^2/[4\pi(r^2+a^2)^{5/2}]$, so $N=r^3/(r^2+a^2)^{3/2}$. Each result for a spatial field, current density, shift or curvature coefficient is multiplied by $4\pi$. Use $q=-1$, $m=8$, $Z=7$, $\kappa=1/32$, $S=1/2$, $r=12$ solely as rational test inputs. Widths 5 and 9 give different electric and magnetic fields. Their north-axis ratios recover the same signed moment $-1/16$. The tests also differentiate the potentials, check a nonspherical Fourier mode, integrate the circulation, reverse spin and compare with a uniform ball.

Mix equal weights of spin up at width 5 and spin down at width 9. This ensemble has zero integrated spin and zero dipole, but at the same radius $4\pi B_r=-589/415233000$ on the north axis. Balancing spin separately at each width gives the same charge, mass density and total spin with zero local magnetic field. Hence simply knowing an electric field and a global spin is insufficient when polarization varies. Establishing the actual spatial relationship between polarization, charge and stress on the [responding BHSM surface](BHSM_SURFACE_AND_BUBBLE.md) is the open physical step.
