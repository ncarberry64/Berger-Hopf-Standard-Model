# Coupling the charged state to the field through depth

[Physical question](BHSM_DEPTH_RESPONSE.md) · [Radial domain](depth_domain.md) · [Material variation](depth_force.md) · [Recovery bound](depth_bounds.md) · [Dynamics](../src/bhsm/systems/depth_local.py) · [Diagnostics](../src/bhsm/systems/depth_evolution.py)

## Which question this calculation answers

At `c4f94f88` the charged state read a depth average. Its distribution could not change independently. Here the charge produces a longitudinal electric field and a circulating current at **each** depth. Both fields act back on the same occupied states. Prepare a rotation that cancels its average axial stress. Can the same preparation transmit an imbalance across the median, restore the local pressure, and recover the state that carries the twist?

This is a conditional comparison on the spacetime side of the differential. The [intrinsic action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) lives on the effective four-dimensional spacetime. It does not by itself prescribe these bulk spinors. Use the vectorlike first-order comparison in [the domain calculation](depth_domain.md), the common electromagnetic coefficient from [the previous depth equation](return_radial.md), the old intrinsic mass scale and a fixed metric and material. The neutral generator $1/8+X/4$ in the mass basis fails to commute with the normal velocity $-Y$. Importing the earlier neutral source and scalar readout unchanged would need a new current identity. The present reduction holds the mass fixed and evolves the common electromagnetic connection alone. It does not solve the chiral attachment, Higgs dynamics, parent shape or microscopic electron selection.

## Local normalization and feedback

Set $\eta=t_{\rm proper}/R$, $R=\zeta r$, $\mu=mR$, $t=\cos\rho$, $s=\sin\rho$, $x=\rho-\pi/2$. Both caps contribute. Use $\langle f\rangle=\int_{-1}^1 f\,dt/2$. The conversion from the preceding clock and energy is $\eta=(t_{\rm proper}/r)/\zeta$, $RH=\zeta(rH)$. Take
$$
 F=(2x+\sin 2x)/\pi,\quad \Lambda=1-F^2,\quad
 N=(64\pi^2/3)R .
$$
The last expression uses the previous common kinetic normalization. No extra carrier is multiplied into the physical current. Write the angular half-density as $G=\sqrt{s}\,u$. Then $\int |G|^2d\rho/2=\langle |u|^2\rangle$. Use the two free Jacobi bases from the domain calculation, for both signs of $D_3$ at $j=2$. They have $\lambda=11/2,-9/2$ and radial levels $k=|\lambda|+1/2+n$. Each free Hamiltonian block is $kX+\mu Z$ on its coefficients. The first normal overtone has $n=1$. The spectator index has uniform weight over five states with normalized angular Haar measure. This produces invariant angular bilinears. There is no angularly localized knot in the calculation.

Use four orthonormal columns with signed occupancies $o=(1-f,f,-(1-f),-f)$. Subtraction refers to the reference sector. Write $[M]=\sum_l o_l u_l^\dagger M u_l$ with the angular contraction understood. The electron signs in radial gauge are
$$
 q=-[1],\qquad j_i=-[X\sigma_i],\qquad J_\rho=s[Y].
$$
The signed charge per $d\rho/2$ is $s q$. The radial velocity is $-Y$. The angular and radial matrices anticommute and square to one, so each single-column velocity has norm at most one. The signed difference need not behave as a single probability current. Neutrality means $\langle q\rangle=0$. The continuum identities are
$$
 D(t)=\int_t^1q(z)\,dz,\quad Q_N=D(0)/2,\quad
 \dot D=-J_\rho,\quad \dot Q_N=-J_\rho(0)/2,\quad
 \partial_\rho\Phi=-D/(N\Lambda s^3).
$$
The flux at each pole vanishes. The radial electric energy is $H_C=\langle D^2/(2N\Lambda s^4)\rangle$. Differentiate it on the neutral leaf to get the potential $\Phi$ up to a spatial constant. Its force on the charge is included through $-\Phi$ in the spinor Hamiltonian. Use $H_C$ once in the total energy. In particular
$$
 \dot H_C=-\left\langle\frac{D J_\rho}{N\Lambda s^4}\right\rangle .
$$
The finite density belongs to $(1-t^2)^4$ times a polynomial. Drop the constant Jacobi mode of the polynomial on the neutral leaf. For $k>0$ the primitive of $(1-t^2)^4P_k^{(4,4)}$ from $t$ to 1 is $(1-t^2)^5P_{k-1}^{(5,5)}(t)/(2k)$. The potential is the weighted transpose of that exact integral applied to $D/(N\Lambda s^4)$. The projected evolution preserves neutrality. Local continuity has a small truncation residual that the code measures independently.

Let $e$ be the row of angular wave modes. Diagonalize
$$
 -(\Lambda s e_i')'/(\Lambda s)+4e_i/s^2=d_i e_i,\qquad
 \langle\Lambda e_i e_j\rangle=\delta_{ij}
$$
in $sP_k^{(5/2,5/2)}(t)$, including even and odd functions. A prime differentiates in $\rho$. These are finite-energy modes of the weighted problem. Smooth unweighted gauge fields at a shrinking orbit would require their own regularity test. Write $a=e y$, $V=e v$, $A=a/\sqrt N$, $v=\dot y$ in inertial axes. Each wave has three components. The local Hamiltonian and wave equation are
$$
 H_G=iY\partial_\rho+\mu Z+X(D_3+\sigma\cdot A)/s-\Phi,\qquad
 \ddot y_i+d_i y_i=\langle e_i j/s\rangle/\sqrt N .
$$
These follow by varying the same energy, in $RH$ units,
$$
 {\cal H}=\sum_l o_l (G_l,H_0G_l)
 -\langle A\cdot j/s\rangle+H_C+
 \tfrac12\sum_i(|v_i|^2+d_i|y_i|^2).
$$
The common angular generator is $\langle[J+\sigma/2]\rangle+\sum_i y_i\times v_i$. Here $J$ denotes angular momentum in the $j=2$ representation. The [tests](../tests/test_systems_depth_local.py) vary the energy, check the generator, and compare complex currents and stresses by independent formulas.

## The pressure the parent must carry

All stresses below are per $dt/2$. Define
$$
 T_r=\frac{D^2}{2N\Lambda s^4},\quad T_a=\frac{\Lambda |V|^2}{2},
 \quad G_r=\frac{\Lambda|a'|^2}{2},\quad B=\frac{2\Lambda |a|^2}{s^2}.
$$
For a unit normal stretch, the half-density derivative contributes $P_f=\mathrm{Re}\sum_l o_l G_l^\dagger iY\partial_\rho G_l/s$. For the angular stretch the trace is $\Theta_f=[X(D_3+\sigma\cdot A)]/s$. Varying the longitudinal electric energy at fixed Gauss flux gives normal tension. The full normal pressure and sum of the three angular pressures are
$$
 P=P_f-T_r+T_a+G_r-B,\qquad
 \Theta=\Theta_f+3T_r+T_a-G_r+B .
$$
This check uses four spatial directions. The field contribution to $P+\Theta$ is $2(T_r+T_a)$. The momentum per $dt/2$ is $\Pi=\mathrm{Re}\sum_l o_l G_l^\dagger(-i\partial_\rho)G_l/s-\Lambda V\cdot a'$. With an arbitrary radial displacement $U$ vanishing at the tips, integrate the radial momentum equation by parts to obtain
$$
 \partial_\eta\langle U\Pi\rangle
 =\left\langle U'P+U\cot\rho\,\Theta+
 U\frac{\Lambda'}{\Lambda}(T_r+T_a-G_r-B)\right\rangle .
$$
The final term is the force from the prescribed inhomogeneous weight. Its opposite belongs to the parent. For $U=st$, $U'=2t^2-1$. The stored `momentum_defect` compares integrated force with measured change in this momentum. This is a weak conservation check. A moving parent also needs the independent [material equation](depth_force.md).

Consider the trace-free axial variation $\mathcal A(M)=M_{zz}-(M_{xx}+M_{yy})/2$. Varying the inverse angular frame differentiates $2\sigma_i J_i$ and $\sigma_i A_i$. The isotropic connection shift $3/2$ has zero trace-free first variation at equality of axes. The axial stress density is
$$
 g=\frac{[X(3\sigma_zJ_z-\sigma\cdot J)]}{s}
 +\mathcal A\left(\Lambda(a'a'^T-4aa^T/s^2-VV^T)-A j^T/s\right).
$$
For the diagonal contraction the symmetric part gives the same answer. Multiply the modal wave equation by $y_i$, use its stiffness form and integrate the time derivative of $y_i v_i^T$. The mixed current term cancels exactly, giving
$$
 \langle g\rangle = O+
 \left\langle\frac{4\Lambda}{s^2}(a_x^2+a_y^2-2a_z^2)\right\rangle
 -\partial_\eta\mathcal A\left(\sum_i y_i v_i^T\right),
 \quad O=\left\langle[X(3\sigma_zJ_z-\sigma\cdot J)]/s\right\rangle .
$$
The additional orbital term lets the angular states supply an opposing pressure. The global identity cannot be used pointwise. Test the local equation separately by computing $\langle s^2 g\rangle$ from the full expression. Both quantities would vanish for pointwise axial balance without another stress. The latter is a direct measure of the missing reaction along a smooth depth variation.

## Prepare the rotation before perturbing it

Start the positive columns at $F_z=-1/2,-3/2$ and the subtracted negative columns at $+1/2,+3/2$, all with $\lambda=11/2$ and $n=0$. Here $F_z=J_z+\sigma_z/2$ is distinct from the material label $F$. In rotating axes select eigenvectors of $H_G-\Omega F_z$ by largest overlap with those free columns. The iteration requires overlaps above .75. Solve the axial wave using $d_i$ and the transverse waves using $d_i-\Omega^2$. Use zero total axial generator to determine the first transverse amplitude and its wave equation to determine $\Omega$. Update Gauss potential and repeat. At arbitrary time the field equation uses all three components. In rotating axes the code subtracts the frame rotation from the derivatives of both $y$ and $v$ and removes a separate constant eigenfrequency phase on each column.

The integral gap at $f=0,1$ is $-4.25022115,+4.83656445$. A numerical root near $f=.46766295$ gives $\Omega=2.22899542$. This is a preparation chosen by the average pressure condition. It establishes neither a unique root nor selection by the parent. The derivative term vanishes on the rotation. The mean orbital and field terms are $-4.14921552,+4.14921552$. Yet $\langle s^2g\rangle=-.25743860$. Even the undisturbed state would require an opposing depth-dependent shear. Instantaneous equatorial isotropy has not been assumed.

## Which field can move the charge?

Use equal energy increments. First rotate normal levels 0 and 1 by opposite angles in the free positive and negative energy spaces, keeping each angular label. The absolute angle is about .01449307 at the smaller budget. This unitary displacement changes the longitudinal field via Gauss's law. The alternative is a pulse in $v$ at fixed columns. Use the projection of $s^{32}a$ for the original direction. For the axial tests project $s^{32}a_x$ or $t s^{32}a_x$ onto the wave modes, subtract its component parallel to the coefficient column $y_x$, and use the remainder in the $z$ velocity. This preserves the angular generator. Normalize each added speed to $\sqrt{2\Delta{\cal H}}$. The cross term in the energy vanishes.

A symmetry explains the weak response of the original direction. In the real $D_3,F_z$ basis define the antiunitary
$$
 C=Z\exp(-i\pi F_z)\exp(-i\pi F_y)K ,
$$
where $K$ conjugates. The angular part leaves $\sigma_x,\sigma_y$ fixed, reverses $\sigma_z$ and preserves $D_3$. The leg factor reverses $X$ and $iY$. Thus
$$
 C H(\mu,A_x,A_y,A_z,\Phi) C^{-1}
 =-H(-\mu,A_x,A_y,-A_z,-\Phi).
$$
At zero mass, paired columns in a planar wave remain paired by antiunitarity. Their charge, normal current and axial current cancel at every depth. Their planar currents add. This works even for a planar wave of odd depth parity. Separately, at zero mass $X$ times reflection $\rho\mapsto\pi-\rho$ commutes with the Hamiltonian for even potentials. Starting with reflection eigenstates leaves the charge even, so neutrality enforces zero integrated charge on each cap. A depth-odd **axial** pulse escapes both restrictions. This explains why direction and depth parity both matter in this example. It does not select that pulse dynamically.

At the saved mass a matched planar pulse changes northern charge by about $2.0\times10^{-10}$. At twice the mass the coarser control gives twice that small response. With the mass set to zero the planar pulses give changes below $10^{-12}$ while the odd axial pulse gives $6.75\times10^{-5}$. These are internal perturbation tests. The mass variations do not assign new particle masses.

## Numerical limits

The main calculation uses 12 levels per radial spinor component, 24 wave modes per direction and 121 Gauss nodes. DOP853 integrates to $2\pi$ with relative tolerance $2\times10^{-9}$ and absolute tolerance $2\times10^{-12}$. Check 513 times and save every fourth. The largest sampled energy drift is below $10^{-11}$, total charge below $2\times10^{-15}$, angular residual below $10^{-12}$, and integrated momentum discrepancy below $10^{-8}$. See the [record](../artifacts/systems/depth_response.json) for each launch and the local continuity and Coulomb work residuals. These numbers test the chosen projection.

For the positive displacement and original pulse compare 8, 16, 81 with tighter time tolerance. For the odd axial waveform the coarser basis changed crossing current by about $10^{-5}$. Compare instead with 16, 32, 161. The latter changes northern charge by at most $1.34\times10^{-7}$ and crossing current by $2.06\times10^{-6}$ at the matched times. Keep only the scale of the enhancement. The [continuous bound](depth_bounds.md) is specific to the stated finite matrices. Neither a continuum error enclosure nor long-time relaxation follows.
