# Which turn gives half spin, and which carries a current?

[Surface flow](BHSM_SURFACE_FLOW.md) · [Calculation](../src/bhsm/systems/rotor_selection.py) · [Checks](../tests/test_systems_rotor_selection.py)

**At the symmetric surface, two equally weighted paths can give a minus sign even when no direction of circulation is preferred.** The earlier odd rotor retains energy in a balanced state. To identify either effect with an electron we would need the actual rotation loop, the bundle on which it acts and the response of the charged state. These issues can be separated using the existing geometry.

## What the surface determines

Use the [diagonal quaternionic attachment](BHSM_AETHER_DIAGONAL_SP1_M4_ATTACHMENT_V15_50.md) with lengths $A,B>0$ and right action $(u,v)\mapsto(uh,vh)$. The spatial quotient has coordinate $w=uv^{-1}$. Write

$$
 d=\frac{A^2-B^2}{A^2+B^2}=-\tanh x,\quad x=\log(B/A),\quad
 \lambda=\frac{1+d}{2},\quad
 \frac{2R_4}{L_F}=\sqrt{1-d^2}.
$$

This $d$ measures the mismatch of the two metric lengths. It is distinct from the profile difference in the [charge experiment](geometry_sources.md). Along the circle $w=e^{i\theta}$ put $u=e^{i(\theta+\psi)},v=e^{i\psi}$. For unit angular rate the squared speed is $A^2(1+\psi')^2+B^2\psi'^2$. The horizontal lift minimizes this expression along the fiber, so $\psi'=-\lambda$. Equivalently the mechanical connection $(A^2 u^{-1}du+B^2 v^{-1}dv)/(A^2+B^2)$ vanishes along the lift. The endpoint after one circuit is

$$
 (u,v)=(h,h),\qquad h=e^{-2\pi i\lambda}.
$$

Thus an equal split $A=B$ gives the central element $-1$. For a fundamental doublet this acts by minus the identity. For a scalar singlet or the adjoint action it acts trivially. This statement concerns one regular circuit and the stated representation. It assumes no globally selected Abelian axis over the Hopf base, as required by the [global obstruction](BHSM_HOPF_U1_OBSTRUCTION_DIAGONAL_LOCKING_V14_73.md). The mechanical connection is distinct from the electromagnetic gauge potential.

### What a transmission experiment could recover

Compare opposite semicircles from $w=1$ to $w=-1$, with the same endpoint frames and no other phase difference. Test equal coherent splitting into the two paths and symmetric and antisymmetric recombination. In the fundamental representation the two parallel transports are $U_\pm=\exp(\mp i\pi\lambda\sigma_3)$. The transfer amplitudes $(U_+\pm U_-)/2$ give fractions

$$
 P_{\rm sum}=\cos^2(\pi\lambda)=\sin^2(\pi d/2),\qquad
 P_{\rm difference}=1-P_{\rm sum}.
$$

Both probabilities are independent of the incident polarization. Measuring the sum output would recover $|d|=2\arcsin\sqrt{P_{\rm sum}}/\pi$ and hence the radius ratio. At $d=0$ the sum output is dark and all power goes to the difference output. This is an interference test on two paths around the quotient. The [normal flux through an obstacle](obstacle_flow.md) would require its own matching problem.

The result depends on path preparation. An imposed relative phase $\delta$ changes the sum probability for $\sigma_3=s=\pm1$ to $\cos^2(\delta/2+s\pi\lambda)$. At $d=1/2,\delta=\pi/2$ it is one and zero respectively. This example uses extra phase data. It cannot establish spontaneous orientation. On paths within the displayed commuting subgroup that sample varying depths, the return element uses $\int\lambda\,d\theta$. Even a nonconstant profile with $d(\theta+\pi)=-d(\theta)$ gives $h=-1$ if both signs of the displacement are accessible. A single cap need not contain those paths.

### The same lengths enter the rotor inertia

In the [reconstructed identity cap](BHSM_AETHER_POST_CUT_CHILD_CAP_RECONSTRUCTION_V15_46.md) take $A=R_*\cos\chi$, $B=R_*\sin\chi$, $f=\chi$ and $0<\chi\le\pi/4$. Now $d=\cos2\chi$. Integrate the retained normal weight $\sin^2\chi\cos^2\chi$ with $\sigma(0)=-1/2$ and $\sigma(\pi/4)=0$. At constant lapse and $X$ the shape factor of the inertia per proper depth, relative to its median value, is

$$
 F_c=-2\sigma=\frac{2}{\pi}(\arcsin d+d\sqrt{1-d^2}),\qquad
 \frac{dI/d\rho}{(dI/d\rho)_{\rm median}}=(1-d^2)^{3/2}(1-F_c^2).
$$

The local inertia weight is maximal where $P_{\rm sum}=0$. This supplies a second readout of the same depth in this cap. It gives no minimum of the total energy under a change of bubble size. Such a change moves the entire profile and the measure.

## Which sign survives a closed rotation?

There are three different constructions.

1. **Spatial rotations.** Write a unit quaternion as $w=z_1+z_2j$. Rotate the two complex planes by $p\theta$ and $q\theta$, with relatively prime integer weights. The Spin(4) lift acts by $a w b^{-1}$ with $a=e^{i(p+q)\theta/2}, b=e^{i(q-p)\theta/2}$. Both end at $(-1)^{p+q}$ after $2\pi$. Free action requires $|p|=|q|=1$ by testing each axis. The free Hopf rotations therefore have endpoint $+1$, consistent with the [integer Hopf generator of a single leg](geometry_sources.md). A single-plane rotation fixing a point, weights $(1,0)$, has endpoint $-1$. The [adopted spinor sector](BHSM_FOUNDATIONAL_DIRAC_SPIN_GLUE_V14_45.md) supplies the representation in which this distinction is measured.
2. **Vertical fiber circuits.** A full diagonal right rotation $h=e^{i\theta}$ contracts in $Sp(1)$. An explicit based contraction is $H_t(\theta)=v_t(\theta)v_t(0)^{-1}$, where $v_t(\theta)=\cos t\,e^{i\theta}+\sin t\,j$ and $0\le t\le\pi/2$. Applying the same action to any configuration through this disk contracts its orbit whenever those rotations are admissible throughout. Such a loop has trivial holonomy for a **flat** sign line. A different quotient period, a restricted space or a different physical loop requires its own test.
3. **Horizontal transport.** The earlier $h=-1$ compares endpoints of a lifted base loop. The lift is open on the total space and the mechanical connection has curvature. The sign changes continuously into a noncentral phase on changing $d$. For the test angular derivative with that holonomy as its only boundary condition the spectrum is $n\pm\lambda$, $n\in\mathbb Z$. Its lowest squared magnitude $(1-|d|)^2/4$ has a cusp **maximum** at $d=0$. Treating this shift as a fixed antiperiodic domain during variations would give a different spectrum.

The [basic physical eta field](BHSM_PATH_B_PHYSICAL_TOPOLOGY_AND_FR_GATE_V14_32.md) admits no such Finkelstein–Rubinstein (FR) loop in its based map space. The [full preimage](BHSM_HOPF_SMASH_TOPOLOGICAL_TRANSGRESSION_V14_33.md) supports a different topology. A degree or a parallel-transport sign alone does not supply its physical rotation-loop map. The [global reset transmission](../theory/bhsm_action_ae2_global_spin_reset.md) already transports spin data. Inserting the circuit as a second independent boundary phase would change the domain.

## How much current can the odd sector select?

In the [retained odd sector](../theory/ae3_reciprocal_join_localization_enclosure.md), the antiperiodic domain is an input. The lowest angular states have $J=\pm1/2$. With positive population $p$,

$$
 \langle J\rangle=p-1/2,\quad
 \langle J^2\rangle=1/4,\quad {\rm Var}(J)=p(1-p),\quad
 E_{\rm FR}=1/(8I_H).
$$

The [balanced standing wave](BHSM_AETHER_FR_ZERO_CURRENT_CHILD_V15_37.md) has zero mean and nonzero variance. In the alternative [counterrotating pair](BHSM_AETHER_PARENT_CHILD_RELATIVE_ROTOR_V15_36.md), the two signed states are $(+1/2,-1/2)$ and $(-1/2,+1/2)$. Each has zero total angular label and the energy uses $1/I_{\rm rel}=1/I_c+1/I_p$. A mean constraint on a single standing wave differs from a vanishing total generator on each paired state. Both leave local constraints to check.

For a pure ground doublet moved along the test ray $\psi(\theta)=e^{i\theta J}\psi(0)$, the cyclic geometric phase in this convention is $\arg\langle\psi(0)|\psi(2\pi)\rangle+i\int\langle\psi|\partial_\theta\psi\rangle d\theta=\pi-2\pi\langle J\rangle$ modulo $2\pi$. The endpoint phase is always $\pi$. The cyclic phase equals $\pi$ for balanced weights and zero for a single signed eigenmode. This uses the [Aharonov–Anandan cyclic phase](https://doi.org/10.1103/PhysRevLett.58.1593), without assuming the free rotor Hamiltonian drives this path.

For a general displacement coordinate $y$ on the **same fixed odd domain**, the rotor alone gives $E'=-I'/(8I^2)$ and $E''=(2I'^2-II'')/(8I^3)$. These depend on the full inertia and are independent of $p$. The localized energy can resist collapse wherever $I\to0^+$ with the domain intact. It cannot by itself select a handed branch. The remaining energy, constraints and possible loss of the domain still matter.

### Filter the balanced pair without losing its compensation

For a conditional two-port test preserve orientation and use flux-normalized transmission probabilities $T_+,T_-$. The input has equal populations. Per incident configuration the through fraction is $T=(T_++T_-)/2$ and the transmitted signed child moment is $(T_+-T_-)/4$. Reflection carries its negative. For $T>0$,

$$
 \left|\langle J_c\rangle_{\rm through}\right|
 \le \frac{\min(T,1-T)}{2T}.
$$

This bound follows from $0\le T_\pm\le1$ and is attained when one probability is zero or one. A fully transmitting pair stays balanced. In a lossless reciprocal two-port with one mode per orientation per lead, the two scattering matrices are transposes up to phases when reversal interchanges orientations. In a unitary two-by-two matrix the off-diagonal entries have equal magnitudes by its row and column norms. Thus $T_+=T_-$ and the conditional current also vanishes for partial transmission. This assumes reciprocity of that preparation. A rotating background can change under reversal. The two-path experiment with extra phase and a second output is a different channel test.

The outstanding physical step is to determine the transporting representation and the state of the incoming and returning channels on the same bubble. The calculations above cannot fix an electron's spin projection, magnetic moment or stable size without those data.
