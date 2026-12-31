# How do the charge and field constrain transverse motion?

[Coupled response](BHSM_COUPLED_RESPONSE.md) · [Frame rotation](coupled_frame.md) · [Original phase release](formation_phase.md) · [Calculation](../src/bhsm/systems/coupled_shift.py) · [Tests](../tests/test_systems_coupled_shift.py)

**The initial phase change can meet the transverse momentum constraint without supplying a new incoming population.** This requires a small correction to the scale factor in the earlier scalar preparation. During the subsequent motion, the two charged columns and both electromagnetic polarizations contribute to the shift equation. The same coupling returns the force to the charged system.

## Shift convention and the two polarizations

Use the spatial line element with $dx^i+\beta^i dt$ and positive optical time. At fixed canonical data the Hamiltonian contains $-\int\beta^i J_i$, where $J$ is the total optical momentum. Its variation with respect to the shift imposes a constraint. There is no independent material term quadratic in the shift at fixed spatial metric. The metric's own motion and variations of the spin frame enter separately.

For $y=\cos^2x_{\rm angle}$ set $x=\sqrt y$, $z=\sqrt{1-y}$ and use the increasing-$y$ frame $e_r=2xz\partial_y$, $e_\phi=x^{-1}\partial_\phi$, $e_\psi=z^{-1}\partial_\psi$. Use the [same transverse harmonics](selection_modes.md) as for the Maxwell vector potential. With a common $e^{im\phi}$, $m=1$, and $f_j=y^{m/2}$ times a normalized Jacobi polynomial,

$$
 B_j=(0,0,zf_j),\qquad
 C_j=\Omega_j^{-1}(im zf_j/x,-2x[(1-y)f_j]',0),\qquad
 \Omega_j=m+2j+2 .
$$

The two families have unit norm for $dy$ with angular averages. Curl exchanges them with coefficient $\Omega_j$. Both are divergence free. The conjugate test changes the sign of the imaginary radial coefficient. The implementation orders all $B_j$ first, then all $C_j$. Exchanging the angular axes requires exchanging the occupied and missing columns and the corresponding sense of passage.

## Momentum from both charged columns

Use the [mechanical derivative and symmetric stress](circulation_stress.md). For any column $\chi$ let $\Sigma_i=\chi^\dagger\sigma_i\chi$ in the orthonormal frame, summed over both mass legs without a chirality sign. Set $\Pi_i=-ie_i+\sigma_i/2-A_i$. The symmetric momentum can be written

$$
 J_i^{\rm spin}=\mathrm{Re}\,\chi^\dagger\Pi_i\chi+\tfrac14(\mathrm{curl}\,\Sigma)_i .
$$

In the term with the Hamiltonian acting on $\chi$, $\{\alpha_i,M\}=0$ removes the mass matrix, and $\alpha_i\alpha_j=\delta_{ij}+i\epsilon_{ijk}\sigma_k$ supplies the derivative of the spin density. The symmetric time-space average gives the factor $1/4$. The occupation signs apply to both terms.

For a transition in the positive Fourier sector, integrate the orbital derivative onto the background. The derivative acts on its bra for the positive sideband and on its ket for the conjugate sideband. This gives opposite radial signs. Integrate the spin curl onto the test vector. The independent test instead differentiates both columns and uses the mean of their two kinetic energies times the Dirac current in the symmetric stress. The two momentum matrices agree to within $3\times10^{-12}$ at spin order 19 with ten profiles in each transverse family.

## Include the electromagnetic momentum once

With the stationary spinors varied in the preceding expression at fixed background $A$, the remaining optical terms are

$$
 \delta J_{\rm rest}=-\rho_0\,\delta A+
 \lambda^{-1}(\delta E\times B_0+E_0\times\delta B),
 \quad
 \delta E=-\nabla(\lambda L^{-1}R u)+iP,\qquad
 \delta B=\mathrm{curl}\,\delta A .
$$

Here $R u$ is the signed density change and $P$ the canonical transverse field variable in the [charged equations](selection_modes.md). The term $-\rho_0\delta A$ comes from the mechanical derivative. The electric field includes the longitudinal change from Gauss's law. Curl exchanges the polarizations. These entries are evaluated at the reference metric for the mixed shift and charged variation.

There is an independent canonical check. For any transverse test $b$,

$$
 b^i E^j F_{ij}=E^j(\mathcal L_b A)_j-E^j\partial_j(b^i A_i).
$$

Integrate the last term by parts and apply $\mathrm{div}E=\lambda\rho$. This cancels the explicit vector potential in the mechanical momentum. The tests evaluate the resulting Lie derivative in coordinates, including the density variation on the background potential. At order 45 per Maxwell polarization the two evaluations agree within $10^{-12}$.

The physical matrix $V_\beta$ returned by the calculation includes the overall minus sign. Its rows have the order of the two signed matter sidebands of both columns, then $\delta A$ and $P$. In the shift equation use $V_\beta^T X$. In the charged equation use $G_X^{-1}V_\beta\beta$, with the signed matter time form and the two Maxwell blocks exchanged with factor $\lambda$. This equality of the two mixed variations is checked with independent trial coefficients.

## Correct the phase launch

For the background spatial metric $S^2d\Omega_3^2$ the proper energy flux in an orthonormal frame is the optical flux divided by $S^4$. Converting its spatial index to the reference **one-form** supplies one factor of $S$. Thus $-T_{ni}=J_i/S^3$ in the normalized units, with $n$ the unit future normal. At initially zero shift and isotropic extrinsic curvature $K^i{}_j=-\delta\dot S\,\delta^i{}_j/S^2$, the momentum constraint reads

$$
 \gamma\,\delta J=2S^3\,d(\delta\dot S/S^2).
$$

The [earlier launch](formation_phase.md#prepare-only-what-the-constraints-allow) used $S^2$ in front of the differential. The corrected condition requires $F_a=f_a/S^3$, where $f_a$ are the two positive density magnitudes. For the same phase ansatz with positive Fourier coefficient $-iH_a$, use

$$
 H_1=F_2'g,\quad H_2=F_1'g,\quad
 M=f_1 H_1-f_2 H_2,\quad Y=i\delta\dot S=\gamma M/(2S).
$$

These choices ensure $\delta J/S^3$ is a gradient. Its optical transverse projection need not vanish on its own. Indeed for a divergence-free test with radial component $i b_r$, integration by parts gives $\langle b,\delta J\rangle=(6/\gamma)\langle b_r(\partial_r S)Y\rangle$. The geometric term cancels the negative charged shift vertex. The tests check the cancellation before selecting the two dipole-compatible phase coefficients.

The correction is small for this particular comparison because the stationary scale is close to one. We also test the identity on a smooth synthetic scale $1+0.01((2y-1)^2-1/3)$ to expose the factor of $S$. That check uses only the kinematics of the initial data. It assigns no equilibrium or physical interpretation to the synthetic profile. The shift equation does not settle stability on its own.
