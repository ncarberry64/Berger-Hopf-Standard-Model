# A pressure driven reversing field

[Overview](BHSM_AXIAL_RESPONSE.md) · [Tensor basis](axial_tensor.md) · [Local rotation](axial_shift.md) · [Drive calculation](../src/bhsm/systems/axial_drive.py) · [Time bounds](../src/bhsm/systems/axial_bounds.py) · [Checks](../tests/test_systems_axial_response.py)

## First test the symmetry

The [retained nonround quotient](nonround_field.md) has angular line element $a^2 d\Omega_3^2$ with $a=AB/\sqrt{A^2+B^2}$. The two evolving parent radii still give just one angular length in the quotient. A radial lapse, radial shift and scalar width common to all angular directions cannot turn one vector component into another. On the reflected branch $x\mapsto-x$ also commutes with the equations in signed depth. A radial shift transforms as a vector, so its product with a radial derivative preserves this symmetry. Even data and even sources have no odd response by uniqueness. A radial component that changes sign by its coordinate convention does not qualify as a reversing **angular** field.

Allow the [volume-preserving angular strain](axial_tensor.md) on the spacetime differential, retaining the invariant angular sector. A shear with components $h_{xz}$ or $h_{yz}$ can redirect the planar field toward the axis. If it changes sign between caps, the induced axial field does too. A reflected source has zero projection on this shear. A seed must come from asymmetric data, pressure or geometry. A time derivative of the shear is one such datum. Nothing here assumes that every disturbance contains it.

## Which quantities respond

Use the [projected doublet](return_contact.md) with the two saved Maxwell connections, the same scalar and matter state and the same normal probability. The [shift calculation](axial_shift.md) defines the clock, normalization and even profiles. Let $s=\cos x$, $p=\Lambda s$, $\beta=P/(\zeta s)$, and brackets integrate with $dx/2$ over both caps. Use the symmetric frame $\exp h$ with $h$ traceless and symmetric. Denote the five orthonormal matrices by $D_a$, with the first two $(xz^T+zx^T)/\sqrt2$ and $(yz^T+zy^T)/\sqrt2$ in angular unit vectors. The other three resolve the two planar trace-free components and the axial stretch. The angular index $x$ in these matrices refers to the first frame vector, separate from the depth variable.

Expand $h=\sum F_l D_a b_{la}$, with $\langle I_\tau\Lambda s^3 F_l F_j\rangle=\delta_{lj}$. The wave rows $e$ obey $\langle p e^T e\rangle=1$ as a matrix identity. Retain only **odd** perturbations $u_i=e q_i,v_i=e p_i$ of the canonical positions and momenta. The backgrounds $U_i,V_i$ are even. The first variations of projected matter and scalar readings vanish by reflection. The nonzero second variations still act in the odd equations. This is a sector of the frozen weighted metric comparison. The radial lapse, radial shift, independent matter profile and scalar material modes are not solved by this restriction. Odd angular strain is a possible extra metric response outside the saved two-radius ansatz.

## Vary the energy once

At unit angular determinant the inverse metric contracts radial gradients, while the metric contracts electric momenta and the angular magnetic dual. The three terms in the wave energy for one connection are
$$
 \frac12\left\langle p\left(
 |\exp(h)(V+v)|^2+\frac{|\exp(-h)(U'+u')|^2}{\zeta^2}
 +\frac{4|\exp(h)(U+u)|^2}{(\zeta s)^2}\right)\right\rangle .
$$
A prime is a depth derivative. Use the [projected spin connection](volume_source.md) and the [homogeneous Dirac block](round_stress.md). In principal axes the connection term is half the sum of the squared lengths divided by the angular determinant. Thus its unit-determinant factor is $\tfrac12\mathrm{tr}\exp(2h)=3/2+\mathrm{tr}(h^2)+O(h^3)$. Gauge readings contain $\exp(-h)(U+u)$. Write $J_i$ for the signed negative derivatives of the total matter and scalar energy with respect to those readings, divided by their wave normalization $\sqrt{C_i r}\zeta$. This includes the induced neutral scalar current. $C_i$ is $64\pi^2/3$ or $5\pi^2$. First variations of the integrated readings vanish, so their squared first variations make no contribution. The spin and gauge corrections of degree two are
$$
 \left\langle\beta\left(\langle T\rangle_{\Delta}\,\mathrm{tr}\,h^2+
 \sum_i J_i\cdot(h u_i-\tfrac12 h^2 U_i)\right)\right\rangle .
$$

For the time connection the orthonormal components of a parallel vector rotate by the skew part of $(\partial_\tau e^h)e^{-h}$, equal to $[h,\dot h]/2$ to second order. The spin Hamiltonian couples its rotation vector to $\langle S\rangle_{\Delta}/2$. With $\widehat a\,v=a\times v$ and $G_j D=[\widehat e_j,D]$, the corresponding term in the Lagrangian is $\dot b^T B b$, where
$$
 B_{la,kc}=\langle P F_l F_k\rangle
 \sum_j\frac{\langle S_j\rangle_{\Delta}}8\,\mathrm{tr}(D_a G_j D_c).
$$
This follows from $\mathrm{tr}(\widehat e_j[h,\dot h])=-2\,\mathrm{ax}([h,\dot h])_j$, with $\mathrm{ax}$ the inverse of the hat map. The canonical shear energy is $(|\pi-Bb|^2+b^T d_h b)/2$. $d_h$ uses the tensor eigenvalues divided by $\zeta^2$. This keeps the symmetric frame spin term and assumes no independent torsion or normal spin current.

For a single wave, the terms bilinear in wave and shear reduce to
$$
 p_i^T C_i^{(v)} b+q_i^T C_i^{(q)}b
 =\left\langle p\left(2v_i\cdot h V_i-
 \frac{2u_i'\cdot h U_i'}{\zeta^2}+
 \frac{8u_i\cdot h U_i}{(\zeta s)^2}\right)
 +\beta J_i\cdot h u_i\right\rangle .
$$
The tensor equation gets the **transpose** of these same couplings. This is the pressure reaction. Quadratic terms solely in $h$ from the two displayed energies also enter its stiffness. Omitting these terms while evolving the pressure would change the energy.

For the additional shift comparison use the readjusted rotation. Write $\mathcal L=\mathcal L_0+\mathcal L_1+\mathcal L_2$ by degree. The new quadratic terms are
$$
 \tfrac12\|\mathcal C(\mathcal L_1/p)\|^2+
 \langle\boldsymbol\chi\cdot\mathcal L_2\rangle .
$$
The first-order contribution is $\mathcal L_1=p\sum_i(u_i\times V_i+U_i\times v_i)$. The second includes $p\sum_i u_i\times v_i$ and the tensor generator. For the latter insert $G_j$ between local tensor momentum and position with measure $I_\tau\Lambda s^3$. The second term is important even though the net charge of the odd perturbation is zero. This is a Hessian with the background shift retained. A full calculation at second order would also need the changing even state and the other constraint equations.

## Induction, pressure work and return

Let $z=(q,b,p,\pi)$, $\mathcal H_2=z^T H z/2$, and $G$ act as $\widehat z_{\rm axis}$ on vectors and by commutator on tensors. In rotating components the conserved quadratic form is
$$
 \tfrac12 z^T K z=\mathcal H_2-\Omega(p,\pi)^T G(q,b),
 \qquad \dot z=A z,\quad A=\mathbb J K.
$$
The second term accounts for work exchanged with the rotation at fixed total generator. Individual wave and tensor fractions need not sum to one. The tests differentiate the metric energy using matrix exponentials, compare the shift Hessian with a direct density variation and check the rotating work identity.

Without the angular shift, axial components have the particularly simple equation
$$
 \boxed{\quad\ddot q_{i,z}+d q_{i,z}
   =-C^{(q)}_{i,z} b+C^{(v)}_{i,z}\dot b .\quad}
$$
A pure initial $yz$ shear velocity therefore gives a nonzero axial acceleration while the odd gauge field and its momentum both start at zero. In a local orthonormal frame the electric perturbation is proportional to $v+h V$, up to sign. The perturbation of angular magnetic flux is $2(u+hU)/(\zeta s)$, and of radial gradient $(u'-hU')/\zeta$. This distinguishes physical frame components from canonical mode energies. With angular shift the complete drive for mode $k$ is read from the row of $A^2+d_k\,1$ instead.

Use 16 odd modes per wave direction and 12 per tensor direction on the 32-mode even state. Launch the lowest odd mode in just one canonical momentum, separately for each test. Normalize by the full initial energy including any shift correction. The quadratic scaling gives identical ratios at both saved budgets. No pressure waveform is prescribed afterward. Evaluate the matrix exponential on 513 times through two trips. The stored plot uses every fourth time.

| Input on the original projection | Peak common axial wave energy / added energy | Peak free tensor energy / added energy |
|---|---:|---:|
| Opposite $yz$ shear rates | .049722 | 1.00927 |
| Opposite planar difference-field velocities | $5.11\times10^{-12}$ | $1.76\times10^{-10}$ |
| Opposite planar common velocities | below $10^{-17}$ | .082850 |
| Opposite axial common velocities | 1.01181 | .085308 |
| Opposite planar diagonal shear rates | below $10^{-17}$ | 1.00264 |

The small difference-field pathway uses the existing axial neutral background. Its first-order pressure reaction is enough to generate a signal with no initial shear or axial wave, but the coupling is very weak. The near-zero common controls are quoted as numerical limits. The readjusted shift calculation gives a tilt-to-axial peak of .052772 and reverse peak of .091668 at its higher preparation cost. Raising odd resolution to 24 and 18 changes the recorded fractions and overlap diagnostics by less than $8\times10^{-6}$ absolute. The controls test the finite model only.

## Can the parent drive both fields needed for the pressure test?

The [material calculation](axial_material.md) gives a smooth odd comparison pair. Its two axial components have a quarter-period offset and cancel the two incremental leading pole moments. It does not assume that the parent can generate them. For the first odd mode of the difference field, amplitude $a_1$, maintaining that profile requires peak drive $|(d_1-\nu^2)a_1|=.02354524$. Projecting the independently differentiated spatial force gives the same result. In the comparison with only the symmetric pole constraint the number is .00377857. Even one required mode can veto a proposed mechanism.

For a direct harmonic shape $\mathrm{Re}(B_\nu e^{i\nu\tau})$ the first-mode drive is $T_\nu B_\nu$, with $T_\nu$ the corresponding row of $-C^{(q)}+i\nu C^{(v)}$. The mean bare tensor energy is $B_\nu^\dagger W_\nu B_\nu/4$, where $W_\nu=d_h+(i\nu+\Omega G)^\dagger(i\nu+\Omega G)$. Hence a drive of magnitude $D$ costs at least $D^2/(4T_\nu W_\nu^{-1}T_\nu^\dagger)$ in this comparison. For the two-pole trial this is .000279 for the common direction and over three million for the difference direction. The latter is a linear inverse estimate far outside the perturbation regime. Use the **forward bound** below to reject the drive at small energy. These two separate minima are never added.

## Bound all initial data in the retained linear comparison

The rotating energy $K$ has two negative directions. It cannot alone control excursions. Let $U$ contain the real and imaginary parts of the slow conjugate eigenmode of $A$. In exact arithmetic this is an invariant negative plane, so its $K$-orthogonal complement is invariant as well. Reflect the sign on that plane,
$$
 Q=K-2KU(U^TKU)^{-1}U^TK .
$$
For the actual finite matrices check positivity of $Q$, $\lambda_{\max}(Q,H)<2.09$ and $\|A^TQ+QA\|_F/\lambda_{\min}(Q)<10^{-6}$. The last inequality suffices even with an approximate plane. Thus through $2\pi\zeta$ and any initial $\mathcal H_2\le .000404$,
$$
 \|z\|_Q\le \sqrt{2(.000404)(2.10)} .
$$
This permits arbitrary combinations of odd inputs in the model. Let $l$ select the first odd axial difference position. The numerical row norm $\|l(A^2+d_1\,1)Q^{-1/2}\|_2$ is below $1.2\times10^{-5}$ on both grids with and without shift. The absolute drive is therefore **below $5\times10^{-7}$** at every time in this interval. Even the less demanding trial exceeds this. For the two-pole trial the discrepancy exceeds a factor of 47,000. This does not exclude a different pressure distribution or a new contributing parent degree of freedom.

The map to the two free axial energy coordinates $(p_z,\sqrt d\,q_z)$ has norm below 1.03 from $Q$. Their combined quadratic energy stays below .00091. The old field-only average-pressure requirement at fixed transverse magnetic moment was .50370. The latter is a separate benchmark with that moment held fixed. It cannot be used as an energy lower bound on arbitrary changes to the other sectors.

## Twist between samples

The angular connection still lives in the prescribed handed invariant sector. At each depth a nonzero invariant angular one-form satisfies $U\wedge d_{\rm angular}U=2s_{\rm hand}|U|^2\,{\rm vol}_{\rm unit}$. A positive frame transformation preserves nonvanishing, and an angular shift changes the coordinate rate used to reconstruct the electric field. Use the canonical momentum for the normal observer.

On $|x|\le\pi/8$ the even common position along $x$ exceeds .90 and its electric momentum along $y$ exceeds 1.90 in the rotating frame. The odd wave evaluation row has norm below 6. These spatial bounds use sine series with even frequencies and cosine series with odd frequencies on 32769 nodes. Add half a mesh step times a derivative bound, using the norm of the frequency vector times the coefficient matrix norm for the row and the absolute frequency-weighted sum for the even functions. The odd position and momentum maps in those directions have norms below .5 and 2.2 from $Q$. Subtracting the bounds gives position above .77 and electric momentum above 1.35 throughout both trips in the finite comparison. This controls the specified electric contact. It does not derive microscopic localization, protect against opposite handed sectors or upgrade floating-point checks to interval certificates.
