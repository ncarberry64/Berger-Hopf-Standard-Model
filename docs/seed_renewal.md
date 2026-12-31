# How the field starts and renews circulation

[Study](BHSM_SEED_INDUCTION.md) · [Wave and family test](seed_beats.md) · [Mode implementation](../src/bhsm/systems/seed_parent_modes.py) · [Energy and return checks](../src/bhsm/systems/seed_induction.py)

## A source with a return path

Use the [directional parent constraint](directional_flow_equations.md) in the unit optical reference with normalized volume. Put $z_1=\sqrt y e^{i\phi}$, $z_2=X+iY=\sqrt{1-y}e^{i\psi}$ and $R=\partial_\phi-\partial_\psi$. The orientation gives $\operatorname{curl}R=-2R$. We extend the same symmetric gradient quadratic form to transverse modes with second-angle dependence. Keep the reference sources balanced and hold all other channels fixed. Treat the free transverse Maxwell pair as the changing source. This is a projection of the parent equations, with no external time-dependent drive.

Let $F_i$ be real orthonormal divergence-free fields with curls $c_i F_i$. Write $Z=D+iB=\sum z_iF_i$ for the rescaled canonical electric displacement and magnetic field. Define
$$
 T_{kij}=\int F_k\cdot(F_i\times F_j),\qquad
 u_k=\int F_k\cdot(D\times B),\qquad
 W=\sum\omega_k F_k .
$$
The shift couples to $u/\lambda$ with $\lambda=1/(32\pi^2)$ and $\gamma=\lambda/3$. Integration by parts using $\mathrm{Ric}=2g$ gives
$$
 S_k=\int|\nabla_{(a}F_{k,b)}|^2=(c_k^2-4)/2,\qquad
 \omega_k=u_k/(3S_k).
$$
For example, $\int|\nabla F|^2=c^2-2$ and the cross contraction contributes $-2$. The six rigid rotations have $S=0$. Require zero total source along them and choose the nonrotating frame. The axisymmetric sector recovers $S_j=2j(j+2)$ in the saved equations.

Eliminating the shift gives a positive term. With $T(\omega)_{ij}=\sum_k\omega_k T_{kij}$,
$$
 \lambda H=\tfrac12(\|z\|^2+u\cdot\omega),\qquad
 \dot z_i=-ic_i z_i-c_i[T(\omega)z]_i .
$$
Indeed $\partial_D(\lambda H)=D+T B$ and $\partial_B(\lambda H)=B-T D$ in components. Apply curl to the second derivative and negative curl to the first. Antisymmetry conserves both $H$ and $\sum|z_i|^2/c_i$. The shift has no independent velocity. Its work comes from the same fields that source it.

For comparison only, let $w=R\cdot W$ change the [passage through the gap](seed_pressure.md) at unit gain, with $\eta=\kappa/2$. The rates become $q_0+w$ and $2-q_0-w$. The full $W$ supplies the transverse return. The scalar projection $wR$ alone need not be incompressible. We test the previous scalar split operator. Transport along the full vector would require a separate particle map.

## Starting at zero

A pattern independent of $\psi$ cannot generate dependence on $\psi$ spontaneously in these symmetric equations. Choose a second pattern using the [saved transverse current](induction_phase.md). Its shape is $2uR+(2/3)\nabla t$ with $t=-w_3$. Orient this pair as $(X,Y)$ using the round isometry exchanging $z_1$ and $\bar z_2$ while preserving $R$. This changes orientation relative to the seed. The calculation does not select that orientation. Take
$$
 W_X=\tfrac32 X R+\tfrac12\nabla Y,\quad
 W_Y=\tfrac32 Y R-\tfrac12\nabla X,\quad
 U=W_X/\sqrt{3/8},\quad V=W_Y/\sqrt{3/8}.
$$
Both normalized fields have curl $-3$. The Hopf components before normalization are $X,Y$. Since $R\times W_X=W_Y/3-\nabla X/3$, the transverse part of $R\times U$ is $V/3$.

First project the field onto $Z=aR+bU$. With $P=\operatorname{Im}(\bar a b)$, $d=2/135$,
$$
 W=\frac{2P}{45}V,\qquad
 \lambda H=(|a|^2+|b|^2+dP^2)/2,\qquad
 \dot a=2ia+2dPb,\qquad \dot b=3ib-3dPa .
$$
Thus $\dot P=\operatorname{Re}(\bar a b)$. Either wave alone gives zero momentum. In-phase waves start from $P=0$ with $\dot P=ab$ for real data. At fixed launch energy the equal split maximizes the magnitude of this initial rate. The two constants $|a|^2-2dP^2$ and $|b|^2+3dP^2$ give, for this launch,
$$
 \ddot P+[1+d(3|a_0|^2-2|b_0|^2)]P+12d^2P^3=0 .
$$
The equal launch therefore oscillates in a confining even potential. The main circulation changes sign with time moving forward. Its signed average over $\psi$ vanishes, while
$$
 \langle w^2\rangle_\psi=\frac{16}{6075}(1-y)P^2 .
$$
The normalized density $2(1-y)$ gives the five pressure moments $(-3/4,-1/3,-4/7,4/165,0)$ per unit mean. The first lepton difference needs $20-8x>0$ at both saved stretches.

## Restoring the omitted field directions

At $a=1,b=i$ the part of the nonlinear field rate from $bU$ has components proportional to $(1,1,-2\sqrt2)$ along $R$, $\partial_\phi+\partial_\psi$ and the normalized axisymmetric curl $-4$ mode with positive leading polynomial in $1-y$. The two-wave projection drops nine tenths of the squared norm of this part of the **force**. Only a dynamical calculation measures the actual energy transferred.

For all retained $\phi$-independent modes use coordinates $(\phi,X,Y)$. The metric is
$$
 y\,d\phi^2+dX^2+dY^2+(X\,dX+Y\,dY)^2/y
$$
with volume density one. For $\ell=m+2j$, $m\ge0$, take real and imaginary parts of
$$
 A=(X+iY)^m P_j^{(1,m)}(1-2y),\qquad
 F=(A,\partial_Y(yA)/c,-\partial_X(yA)/c),\quad c=\pm(\ell+2).
$$
Omit the zero sine at $m=0$. The last two curl equations hold directly. The first is $[(X\partial_X+Y\partial_Y+2)^2-\Delta_{\rm flat}]A=c^2 A$ by the Jacobi equation. Normalize by $\|F\|^2=2\int y A^2$ for a real part or sine part.

For field degree $L$ retain the complete sourced shift through $2L$. The determinant contains terms $A_k\{yA_i,yA_j\}/(c_i c_j)$ and cyclic permutations, with the planar Jacobian in braces. In the first term the bracket is divisible by $y$. In the other terms integrate by parts to take the derivative off $yA_k$, zero at the rim. Each integral pairs $yA_k$ with a polynomial of degree at most $\ell_i+\ell_j$. Jacobi orthogonality excludes higher degrees. The computation uses $L+8$ Gauss points in $y$ and $4L+17$ angles, sufficient also for the displayed pressure moments. The field truncation still needs refinement.

Set $a_0=b_0=\sqrt{\lambda H_f}=0.0795461$ from the saved $H_f=1.9984243362$. Evolve 30 and 56 complex field coefficients by DOP853 to $\tau=8\pi$, sampling 257 times. The main shift and mean pressure agree within $10^{-7}$ of their respective peaks between resolutions. The maximum relative discrepancies in both invariants are below $5\times10^{-10}$. The other four rigid sources vanish by $\phi$ symmetry, and the retained two vanish numerically. Starting with cosine modes the induced shift has sine parity in $\psi$, which keeps the signed Hopf average zero.

At the last sample $2.2163\times10^{-5}$ of the initial energy is in other field modes. The mean pressure is $5.15\times10^{-12}$. The main flow has renewed, with no exact return at that time. Four nominal beats do not establish survival for all time.

## Holding the circulation steady

Use the same equations. In the degenerate curl $-4$ space choose normalized real $F_0,F_2$ with $m=0,2$ (cosine). Two fields in quadrature $v=F_0+i bF_2$ have
$$
 u(v)\cdot\omega(v)=d_* b^2,\qquad d_*=19/1440 .
$$
The three nonzero source coefficients for $b=1$ are $-1/(2\sqrt2),3/(10\sqrt2),3/(5\sqrt2)$ at curls $-4,+4,-6$ with sine order two. Their rigid projections vanish. A common electromagnetic phase rotation leaves $u$ fixed.

Seek $z=a e^{i\nu\tau}v$, $s=a^2$, $\nu=4+s\rho$, $v=F_0+i b F_2+s h$. Keep real cosine orders $0\bmod 4$ and imaginary cosine orders $2\bmod 4$. The determinant couples them through sine shifts of order $2\bmod 4$, closing this subspace. Take $h$ off the two resonant directions. Dividing out the small parameter gives
$$
 (4+c)h+\rho v-ic\,T(\omega(v))v=0 .
$$
At $s=0$ the two resonant equations are $\rho=4d_* b^2$ and $(\rho-4d_*)b=0$. The root $b=1$ has nonsingular two-variable Jacobian. The other derivatives in $h$ are the nonzero $4+c$. The implicit function theorem gives a small-amplitude branch at each fixed truncation. The numerical solve continues this preparation to the same total energy as the launch.

| Complex field modes | $\nu-4$ | Mean pressure | Largest real part of linearized rate |
|---:|---:|---:|---:|
| 30 | 0.000333783 | $6.51227\times10^{-9}$ | 0.000352464 |
| 56 | 0.000333774 | $6.51227\times10^{-9}$ | 0.000352480 |
| 90 | 0.000333774 | $6.51227\times10^{-9}$ | 0.000352480 |

Every retained field equation, including directions outside the solve, has absolute residual below $10^{-13}$ at the computed state. For stability differentiate the cubic rate in the rotating frame, including the derivative of the momentum constraint. The growing eigenvector has odd angular orders. Its linearized rigid moment vanishes by parity. At 90 modes the computed rate is approximately $0.00035248+1.0000526i$. A disturbance along it grows by a factor $e$ in about 2,837 optical time units in the linear approximation. This is numerical evidence of instability in the finite systems. A time-independent pressure in a prepared state gives no recovery guarantee.

## A bound independent of the chosen pattern

The smallest nonrigid symmetric gradient stiffness here is $5/2$. Consequently
$$
 \lambda H\ge \tfrac32\sum S_k\omega_k^2\ge\tfrac{15}4\|W\|^2,\qquad
 \eta\langle w^2\rangle\le \frac{4\eta\lambda H}{15}.
$$
At $H=H_f$ this is $0.00142391$. Compare with the [saved lower bound](seed_pressure.md) of $54.10101$ even for unrestricted angular shapes at round entry. Under the common energy and speed convention the pressure conversion would have to exceed 37,994.7, or an additional source would have to supply the missing response. This inequality covers the positive constrained subsystem. It places no general cap on the energy of an open parent with matter, passing radiation and a moving boundary.
