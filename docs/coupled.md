# Matter and a local spatial Maxwell comparison

[Results and interpretation](BHSM_COUPLED.md) · [Code](../src/bhsm/systems/coupled.py) · [Independent variations](../tests/test_systems_coupled_variation.py) · [Evolution tests](../tests/test_systems_coupled.py)

## Common preparation

The [previous calculation](BHSM_STATE.md) provides a finite occupation change for each charged family. The [path record](../artifacts/systems/slice_path.json) gives $R_0=\exp(\ell_1)$ and $\Delta t=T(u_{369}-u_1)$ on its interior grid. The test uses the stored rational Yukawa inputs in order $\tau,\mu,e$ from [the baseline](../artifacts/systems/baseline.json). It retains the earlier controls $v_0=\sqrt2[3/(2R_0)]/Y_\tau$, $m_f=v_0Y_f/\sqrt2$ and quartic $1/8$. The physical units and potential scale remain open.

Use the [axial spatial metric](axis_gravity.md) with transverse length $A$, axial length $C$, volume $V=2\pi^2 A^2 C$ and logarithmic rates $h,k$. In temporal gauge the neutral potentials $w,b$ multiply the same invariant one-form $\omega^3$ in weak and hypercharge coordinates. The scalar is $v_0(a+i d)/\sqrt2$. Define

$$
 W_H=Vv_0^2,\qquad p=\frac{C}{2A^2}+\frac{1+(w+3b)/4}{C},
 \qquad S=\sum_f z_f,\qquad \delta=w-b .
$$

The [paired state](round_stress.md) has one Bloch vector $r_f=(x_f,y_f,z_f)$ per occupied leg, with the complementary leg subtracted. The identity part of its Hamiltonian cancels. Prepare $r_f=(m_f,0,p)/\sqrt{m_f^2+p^2}$ once at $A=C=R_0$, $a=1,d=P_a=0,P_d=-S$. Evolve $\dot r_f=2(m_f a,m_f d,p)\times r_f$ and the canonical scalar equations. The [saved evolution](../src/bhsm/systems/shared_higgs.py) receives the shifted $p$ and the additional gradient force below. Nothing resets the state or the scalar angular momentum after preparation.

For the background kinetic, potential and gradient energies take

$$
 K=\frac{P_a^2+P_d^2}{2 W_H},\quad U=\frac{W_H v_0^2}{32}(a^2+d^2-1)^2,\quad
 G=\frac{W_H(a^2+d^2)\delta^2}{8C^2}.
$$

Thus $E_m=2\sum_f[m_f(a x_f+d y_f)+p z_f]+K+U+G$. The scalar force includes $-W_H\delta^2(a,d)/(4C^2)$. The [neutral Hessian](../theory/ae31_c2_neutral_connection_hessian.md) determines the difference direction. With $D=\partial_{(w,b)}E_m$ and $J_Q=-2S$,

$$
 D_3=\frac{S}{2C}+\frac{W_H(a^2+d^2)\delta}{4C^2},\qquad
 D_Y=\frac{3S}{2C}-\frac{W_H(a^2+d^2)\delta}{4C^2}.
$$

The scalar rotation cancels $S$ in $S+aP_d-dP_a$. This quantity stays zero and also multiplies $-\delta/(2C)$ in the integrated axial momentum. Both neutral Gauss constraints and the metric momentum condition are checked for this homogeneous reduction. The particle and deficit have opposite electric charge. These statements apply to the finite difference of occupations.

## Local gauge variation

This branch compares local field dynamics with the [retarded cap solution](retarded_caps.md). It does not add a boundary kinetic term to the saved parent. For each $q_i\in(w,b)$ use illustrative weights $Z_i=g(6,10)_i$, $g=1$ or $2$, and canonical momenta $\pi_i$. The numbers $6,10$ are neutral traces. The common scale is a test input.

$$
 M_i=Z_i V/C^2,\quad
 T_i=\frac{\pi_i^2}{2M_i},\quad B_i^{\rm energy}=\frac{2 Z_i V q_i^2}{A^4},\quad
 \dot q_i=\pi_i/M_i,\quad
 \dot\pi_i=-4Z_i V q_i/A^4-D_i .
$$

The orthonormal fields are $\mathcal E_i=-\dot q_i/C$ and $\mathcal B_i=2q_i/A^2$. The field energy $F$ sums $T_i+B_i^{\rm energy}$. The common direction has potential $q_Q=(3w+5b)/8$ and kinetic weight $16g$. The orthogonal difference has weight $60g/16$. The Hamiltonian splits exactly into these two terms. Each axial field has zero intrinsic Poynting vector. The electric energy rate is

$$
 \dot T=(k-2h)T-\sum_i D_i\dot q_i
           -\sum_i\frac{4Z_i V q_i}{A^4}\dot q_i .
$$

The last term transfers energy from magnetic storage. Its negative enters the magnetic energy equation. Matter receives the opposite of the middle term. The corresponding common-direction equation uses $D_3+D_Y$ and $\dot q_Q$. A magnetic preparation sets $w=b=1/100$ with zero momenta. The empty comparison sets both to zero. The doubled-weight control repeats the magnetic preparation with $g=2$.

## Metric equations and the local balance

Integrated pressure is minus the metric derivative of energy at fixed canonical state. One transverse pressure is $-\tfrac12\partial_{\log A}E$ and the axial one is $-\partial_{\log C}E$. Thus

$$
 P_t=SC/A^2+K-U-G+F,\qquad
 P_l=2pS-2SC/A^2+K-U+G-F .
$$

Supply $(E_m+F,P_t,P_l)/V$ to the [two metric equations](axis_gravity.md). Use the expanding root $h=k=\sqrt{\kappa(E_m+F)/(3V)-1/R_0^2}$ initially. The comparison chooses dimensionless $\kappa=8$ and zero cosmological term, without fitting any expansion history. If the radicand is negative the initialization fails. The empty initial rate is about $0.63461$ while the first interior secant of the saved log-radius history is about $0.08898$. There is no assumption that this choice solves the original history.

The intrinsic work is $\dot E=-2hP_t-kP_l$. A fixed transverse distance $\pi R_0/6$ from one Hopf circle defines angular extent $\alpha=\pi R_0/(6A)$ and volume fraction $f=\sin^2\alpha$. The ratio follows by integrating the Haar volume in [Hopf coordinates](hopf_radiation.md). The axis is tangent to each tube. The normal speed relative to the comoving frame is $A\dot\alpha=-h\pi R_0/6$. Check $0<\alpha<\pi/2$ and subluminal speed. The inside power is $f\dot E+\dot f E$. The signed outward sweep is $-\dot f E$. The exterior has the opposite sweep and complementary work. Normal traction is $P_t/V$ on both sides of this diagnostic cut. A material surface would require its own dynamics.

The [parent lift](parent_enclosure.md) separately computes the parent area and the pullback of this same metric work. Do not add the pullback a second time. The [retarded run](retarded_caps.md) changes the local accounting because some energy leaves the intrinsic state through the parent normal.

## Verification

The [record](../artifacts/systems/coupled.json) stores the initial and final states ordered as $A,C,h,k,w,b,\pi_w,\pi_b,a,d,P_a,P_d$ followed by three triples $x_f,y_f,z_f$. Additional integral registers are passive. Fourth-order Runge–Kutta at 46 decimal digits uses 12 and 24 steps, followed by a numerical reversal from the fine endpoint. Across these controls the maximum absolute state or register difference on step doubling is below $8\times10^{-18}$. Reversal tests numerical consistency only. The state evolution is never reinitialized during a run. Independent tests reconstruct the chiral Hamiltonian, differentiate metric and canonical variables off the trajectory and verify the work and constraint equations. These are numerical checks of a finite comparison, with no empirical reference or relative error.
