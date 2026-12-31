# Evolving the geometry and charge together

[Study and findings](BHSM_NONROUND.md) · [Original geometry](nonround_history.md) · [Field equations](nonround_field.md) · [Recovery bounds](nonround_return.md) · [Numerical tests](../tests/test_systems_nonround_flow.py)

## Which variables move?

The starting data are the fine outgoing endpoint of the [saved short evolution](../artifacts/n12_direct_checkpoint/BHSM_N12_POSITIVE_DURATION_PERSISTENCE_WITNESS.json). We use the endpoint as a spatial seed. The parent equations determine the subsequent shape, expansion and radial transport jointly with the new charged field. The earlier event certificate applies to the earlier problem only.

Write $q$ for the $3n+1$ shape coefficients, $v=\dot q$, $\mu$ for the $2n$ log lapse and shift coefficients, and $z$ for all charged and scalar variables. The [geometry conventions](nonround_history.md#coordinate-and-clock-conventions) specify $C,A,B,N,\beta$ throughout the half cap. The wall is fixed at $\chi=\pi/4$. Its proper time obeys $d\tau=N_b\,dt$, its radius is $R_b=AB/\sqrt{A^2+B^2}$ there, and $\lambda=N_b/R_b$ advances its conformal time. These three clocks are recorded separately. Changing $\beta$ moves the coordinate grid relative to normal observers. Both null rates and the normal expansion and shear are needed to interpret that shift.

For $V=CA^3B^3$, $a=(\log A)'$, $b=(\log B)'$, $l=(\log N)'$, and $\mathcal V=(2\pi^2)^2$, the [cap action](../src/bhsm/systems/nonround_action.py) is
$$
\begin{aligned}
 L_g={}&\int NV\left[\frac{3}{C^2}\{l(a+b)+a^2+b^2+3ab\}
 +3/A^2+3/B^2-\frac{15\sqrt[3]5}{8}
 -\Lambda(X/2+X^4/8)\right.\\
 &\left.\hspace{8mm}+\frac{H_C^2+3H_A^2+3H_B^2-(H_C+3H_A+3H_B)^2}{2}\right]d\chi
 -\frac{1}{8\mathcal V^2 I}-\frac{59}{30}\lambda,\\
 I={}&\int V\Lambda(1+X^3)N^{-1}d\chi,\quad
 X=C^{-2}+3\cos^2\chi/A^2+3\sin^2\chi/B^2-(\beta/N)^2 .
\end{aligned}
$$
Here $H_i$ are the normal expansion rates of the [saved action](nonround_history.md#where-the-local-balance-comes-from). The last two terms keep the selected inverse inertia and vacuum energy once each. With the historical carrier the value, gradient and Hessian agree with the independent [v17.60 calculation](../src/bhsm/interface/aether_n3_exact_full_local_action_jet_v17_60.py) at orders 12 and 13 on the same input.

The main experiment instead uses the proper-length coordinate for the identity map $f=\chi$ on two reflected halves with a common median. For $D(x)=\int_0^x C\sin^2(2\chi)d\chi$, put $U=D(\chi)/D(\pi/4)$, $\Lambda=2U-U^2$. Thus
$$
 \delta\Lambda=2(1-U)\frac{\delta D(\chi)-U\delta D(\pi/4)}{D(\pi/4)}.
$$
This couples every radial point to the whole cap. Include the denominator in both variations of $L_g$ and in the first variation of the field generator. The two halves and fixed identity map are assumptions. An independent material map and the motion of an unequal median would require further equations.

## Current and scalar on the same clock

Use the [flux matrices](nonround_field.md) with local coefficient $4\pi^2(A^2+B^2)^{5/2}\Lambda(1+X^3)$ in the saved units. Keep both canonical signs of the field and one spatial spin projection of the massive channel. A matter column $a_i$ now labels the heavy channel and its lighter exits. The lighter energies include two spectators. Use the [earlier leg factors](passage_modes.md), $s_i=+1$ for the heavy leg and $-1$ for an exit, $c_h=1$, $c_\ell=1/2$, and the saved Yukawa values $Y_i$. With $s$ the scalar divided by its launch value, $r=R_b/R_{b,i}$ and $A_0$ the prepared scalar-radius product, put
$$
 m=(A_0sr)^2/4,\quad e_i=\sqrt{9/4+2mY_i^2},\quad
 \epsilon_h=e_h,\quad\epsilon_\ell=e_\ell+3,\qquad
 j_i=\frac{1}{\pi}\sqrt{\frac{c_i}{8}(1-3s_i/(2e_i))}.
$$
The two trace currents are $J_0=\sum j_i a_i$ and $J_X=-i\sqrt3\sum s_i j_i a_i$.

Write $y=(Q,P)$ for the complex field coefficients and $\mathbb J=\left(\begin{smallmatrix}0&I\\-I&0\end{smallmatrix}\right)$. The field charge $I_f=i y^\dagger\mathbb J y$ is signed. Let $d=(y,J_0,J_X)$ and $H$ be the real symmetric Hessian of the canonical field generator in the [field derivation](nonround_field.md). The complex quadratic form includes two real quadratures in the normalization of the saved amplitudes. The [combined energy](../src/bhsm/systems/nonround_source.py) per matter copy is
$$
 E=\lambda\left(\sum\epsilon_i |a_i|^2+\tfrac32 I_f
 +2 j_h^2 |a_h|^2/m +\tfrac12 E_s\right)+d^\dagger H d ,
$$
$$
 E_s=\frac{p_s^2}{2W r^2}+\frac{W k r^4}{4}(s^2-1)^2,\qquad
 W=2\pi^2 A_0^2,\qquad k=A_0^2/8 .
$$
The heavy correction removes its local one-body contraction. The retained field already supplies its own current block and propagating poles. A conjugate pair sharing one real scalar accounts for the factor one half. With no independent interaction between the two copies in this projection, dividing the two-cap action by $2\mathcal V$ gives $L=L_g-E/\mathcal V$ apart from canonical one-forms. This normalization and reflection are modeling choices for the charged state.

Hamilton's equations are
$$
 i\dot a=\partial_{\bar a} E,\qquad
 \dot y=\mathbb J\partial_{\bar y} E,\qquad
 \dot s=2E_{p_s},\qquad \dot p_s=-2\partial E/\partial s .
$$
The scalar force differentiates the whole generator at fixed canonical data. These equations conserve $a^\dagger a+I_f$. The diagnostic positive and negative parts use one fixed launch basis throughout. The total work relation along a solution is
$$
 dE = E_q\,dq + E_{\log N}\,d\log N+E_\beta\,d\beta .
$$
Each term includes its projected coefficients and any trace term. The pressure is the negative length derivative at fixed canonical data. The saved radial quarters integrate the local partials at fixed carrier profile, including the $X$ dependence. The trace and the nonlocal variation of $\Lambda$ enter the total force separately. The normal bulk energy omits the shift and wall. $E/N_b$ reparametrizes the generator by the wall clock. Neither quantity equals the total energy of gravity plus matter.

## Launch, feedback and maximum of time

The empty preparation uses $A_0=209.93141785$, $a_h=1$, $y=0$. The contact responds immediately. The loaded preparations import the complex inward amplitudes and $A_0$ from the [previous passage](../artifacts/systems/passage.json). They grant the stored phase and field without prescribing any subsequent turn or pause. At the launch radius take the normalized round eigenmodes $\phi_j$ with positive trace and frequencies $\omega_j$ in the same trial space. For each imported coefficient $b_j$ initialize
$$
 Q_j=-\phi_j b_j/\sqrt{2\omega_j},\qquad
 P_j=i M\phi_j b_j\sqrt{\omega_j/2}
$$
and sum the first three modes. The signs implement the old heavy vertex convention. Other modes begin empty and evolve. In all runs $s=1$, $p_s=0$ initially. This embedding gives conditional initial data. It does not derive a charged formation event, its cost or its phase.

Hold $q,z$ fixed at launch. Iteratively take the minimum Euclidean norm linear correction in $(v,\mu)$ to set $v^T L_v-L=0$ and $L_\mu=0$. These are $2n+1$ conditions. The chosen norm defines a projection of the seed and leaves an initial-data selection problem. Since $E_v=0$, the shape Euler equations and differentiated multiplier equations give
$$
 D\binom{\dot v}{\dot\mu}=B,\quad
 D=L_{(v,\mu)(v,\mu)},\qquad
 B=\binom{L_q}{E_{\mu z}\dot z/\mathcal V}-L_{(v,\mu)q}v .
$$
The [solver](../src/bhsm/systems/nonround_flow.py) differentiates the matter load in the known $(v,\dot z)$ direction, and adds the inverse-mass correction to $E_{\mu\mu}$ from the varying optimal field velocity. Complex-step and direct variations independently test the derivatives. Control runs with zero added source let the field respond to the cap with its force on gravity switched off.

For the main order-12 runs use 96 Gauss points, 64 points on each proper-length prefix, and 24 radial field modes. Take 72 fourth-order Runge–Kutta steps at $t_i=0.000645(i/72)^{3/2}$. Near loss of invertibility solve the bordered equations in a parameter $\xi$,
$$
 D(v,\mu)_\xi-Bt_\xi=0,\qquad (v_{18})_\xi=-1,\qquad
 q_\xi=v t_\xi,\qquad z_\xi=\dot z t_\xi .
$$
The index is zero based. Take steps of 0.42 and locate $t_\xi=0$ by a bracketed secant calculation. Use both flanks at $\Delta\xi=\pm0.05$ only to check the sign change. Stop the physical record at the first resolved maximum of time. The [controls](../src/bhsm/systems/nonround_analysis.py) change the pivot, time steps, field resolution, material weight, feedback and spatial order. At higher spatial order the initial geometry is padded with zero coefficients and the larger set of constraints is solved anew.

For delayed tau at order 12 the smallest absolute eigenvalue of $D$ is about $1.4\times10^{-14}$ with the next at $9.56\times10^{-8}$. The nearly null unit direction has absolute projection $0.001516$ on $B$. At an exact singularity a nonzero projection would exclude finite acceleration in these equations. Numerically $t_\xi$ changes from $+1.58\times10^{-8}$ to $-1.57\times10^{-8}$ and the wall lapse remains positive. The reversal also affects proper time, even as $dR_b/d\tau$ remains positive. This is evidence of a limit in the chosen finite equations. It leaves open a different resolution, chart, junction or physical continuation.
