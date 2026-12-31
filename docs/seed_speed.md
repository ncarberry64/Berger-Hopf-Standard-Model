# From two allowed paths to the family motion

[Study](BHSM_SEED_ROUTES.md) · [Pressure and the return](seed_pressure.md) · [Velocity calculation](../src/bhsm/systems/seed_velocity.py) · [Strain calculation](../src/bhsm/systems/seed_strain.py)

Use [the saved modes and pulse](seed_motion.md). Write $y=|z_1|^2$, $z_1=\sqrt y e^{i\phi}$, $z_2=\sqrt{1-y}e^{i\psi}$, $R=\partial_\phi-\partial_\psi$. On the fixed orientation the normalized columns are
$$
 f_i=\sqrt{k_i+1}\,z_1^{q_i}P_{j_i}^{(0,q_i)}(2y-1),\qquad -iR f_i=q_i f_i .
$$
The winding label $q_i$ is distinct from electric charge $Q$. Put $x=a^2-1>-1$ and $L_s=\operatorname{diag}(k_i(k_i+2)+x q_i^2)$ on row $s$. The scalar proxy has a round spectral reference at $x=0$. This choice of coordinates makes no claim about the outline of the seed. With $U_s=e^{i\theta B_s}$, $M_{ud}=U_u U_d^\dagger$, the target is $H_u M-M H_d=i\dot M$ for each pair UD and NE.

## Try the previous directions directly

Use the actual two angular fields $v^\flat=-dz+2u e^3$, $g^\flat=-dz$ of the [saved twisted state](mixed_paths.md), $u+iz=z_1$, $e^3=y\,d\phi-(1-y)\,d\psi$. They represent a source decomposition. Identifying them with the through and around directions is a test. Both have radial component $-2z(1-y)$ and their first angular components are $(2y-1)u/y$ and $-u/y$. For $f=F(y)e^{iq\phi}$, the three integrated derivative products, in order $vv,vg,gg$, are
$$
 \int_0^1 \left[
  2y(1-y)^2(F')^2(1,1,1)+\frac{q^2 F^2}{2y}((2y-1)^2,1-2y,1)
 \right]dy .
$$
Let $D$ consist of partner differences of these rows in the order U1−D1, U2−D2, N1−E1, N2−E2. At aligned entrance the required additional diagonal differences are
$$
 h=(-36x,-40-48x,20-8x,84+8x)^T .
$$
Even arbitrary signed constant weights on the three products fail. The left null vector $(-264744,322492,-491099,252505)$ has product $-1511240$ with $h$.

This also fails as a first-order metric response. Keep these tangent vectors fixed, lower their indices using the Berger metric $g_x=g_0+\rho e^3\otimes e^3$ with $\rho=-x/(1+x)$, and strain it by their symmetric products. Varying the normalized gradient quadratic form gives the negative derivative product plus $\tfrac14\int(\Delta\,\operatorname{tr}\delta g)|f|^2$, with $\Delta$ nonpositive. This follows by varying the volume in numerator and denominator and integrating by parts. The phase-averaged traces are $(1-y/2,1-3y/2,1-y/2)+\rho y(1,-1,1)/2$. Since $\Delta y=4(1-2y)$, the four-row response is
$$
 G=-D+p(1-\rho,3+\rho,1-\rho),
 \qquad p_{ui,di}=\tfrac12\int(2y-1)(|f_{ui}|^2-|f_{di}|^2)dy .
$$
The exact augmented determinant $\det[G\ h]=604496/385$ is independent of stretch. A rigid Hopf drift supplies a fourth column $(6,4,2,-2)^T$ and permits a formal diagonal fit at zero stretch correction. That fit includes order-one strain, outside small-deformation control. The two vector fields have first-angle weights $\pm1$. Their quadratic products have only $0,\pm2$. Neither provides weights 4 and 6 from the shared origin required by the nonzero-rate pulse. This motivates testing a distributed flow.

## Least-cost motion of the saved scalar triplets

Take the physical interpretation as a conditional comparison. Let $w$ denote the change of signed passage at the [same opening](spike_period.md), after subtracting the reference current. Measure angular speed in the same units for this calculation. A half-density transported by $wR$ has Hermitian generator
$$
 T_w=-i(wR+\tfrac12 Rw)=\tfrac12\{w,-iR\},\qquad
 (T_w)_{ij}=\tfrac{q_i+q_j}{2}\langle f_i,w f_j\rangle .
$$
The divergence term follows by differentiating the square root of the volume Jacobian. A divergence-free drift alone annihilates the constant. This test allows compression. A nonzero signed flow changing direction on each fiber would require accumulation or transverse replenishment to maintain a strictly positive material density.

Find a common real speed $w_*$ with $P_sT_{w_*}P_s=B_s$ for every triplet. The actual speed contribution is $-\dot\theta w_*$. Minimizing the split energy is minimizing the Haar mean square. Each matrix element tests a product of modes. Components orthogonal to all products add cost and cannot help. The products are independent of $\psi$ and have a finite expansion in the [diagonal Wigner basis](seed_labels.md). The right sides are real, so imaginary coefficients only increase the norm.

Use coefficients $a_{\ell p}$ multiplying the sum of both opposite-weight harmonics. Four origin links fix
$$
 a_{3,1}=2,\quad a_{5,1}=2,\quad a_{6,6}=1/3,\quad a_{8,4}=1/2 .
$$
The last also satisfies D12 because D0 and D1 both have weight zero. Only the remaining links N12, E12 and U12 need work, all at $|p|=2$. For even $\ell=2,\ldots,16$ let $A_{s\ell}$ be the normalized scalar overlap from that harmonic divided by the required $B_{s,12}$. The three required values after dividing out the drift factor are $d=(1/2,1/2,1/7)^T$. Haar orthogonality sets $D_{\ell\ell}=2/(\ell+1)$ here. The exact minimizer is
$$
 a=D^{-1} A^T(AD^{-1}A^T)^{-1}d .
$$
The builder checks the constraints and orthogonality to the full kernel. The resulting mean square is $18172364760751/5171189478840\simeq3.51416$. The sparsest speed has only six harmonics including $(4,2),(16,2)$, but its mean square is about 7508.5. The earlier five terms were a scalar generator. A velocity enters through derivatives and has different coefficients.

Two forward checks limit this construction.

* **Leakage.** From the constant, $\|T_{w_*}1\|^2=\sum p^2 a_{\ell p}^2/[2(\ell+1)]\simeq1.43479$. Only $1/7,1/9,1/4,1/6$ remain in U, D, N, E respectively. The difference is the leading probability coefficient outside each triplet for a small pulse increment under this drift alone. Projection is essential.
* **Pressure.** Average $w_*^2$ over $\phi$ to get $2\sum_p y^p(\sum_\ell a_{\ell p}P_{(\ell-p)/2}^{(0,p)}(2y-1))^2$. Integrate this against each normalized intensity. The four partner differences are approximately $(5.038,1.895,1.187,0.371)$ before the common factor. Their summed quark-to-lepton ratio is 4.44969. The required ratio $-(40+84x)/104$ is strictly less than $11/26$ for all admissible stretches. A common scale, a sign change of the pressure convention or a change of speed cannot reconcile them. At a turning point the minimum speed produces no split correction at all.

## Can the same opening recognize color?

As a **separate** response test let an electric push do work on passage. A relaxed coordinate minimizes $\kappa w^2/2-gQ(q_0+w)$ and gives $w=gQ/\kappa$ and an effective contribution $-gq_0Q-g^2Q^2/(2\kappa)$. This negative energy after work is distinct from the positive stored energy. It has the sign of the [relaxed environmental term](BHSM_SHARED_RESPONSE.md). The two rows have electric charges $(2/3,-1/3)$ and $(0,-1)$. The same law $A Q+B Q^2$ would give respective differences $A+B/3$ and $A-B$. The saved **mean** shifts require
$$
 A=-4/3-21x,\qquad B=-36-21x .
$$
At $x=0$ the required values are $-4/3,-36$. Even allowing a common conversion factor, the ratio fixes $(q_0+w)/q_0=1+2BQ/A$. On electron charge this is $-53$ at the reference. If $x>-4/63$ passage reverses for that charge. For $-1<x<-4/63$ it exceeds $149q_0/59>2$, reversing the bypass. At equality $A=0$ cannot be produced with nonzero coupling and nonzero reference. Thus this simple route requires counterflow. The distinction between colorless and colored rows here is inherited from the electric charges. It cannot derive color itself.

There is a stronger failure even allowing general family matrices. Grant the required angular drift separately and let a common polynomial in charge act in the rotating frame. Write $R_s=U_s^\dagger L_s U_s$. The required differences are $F_Q=R_D-R_U$ and $F_L=R_E-R_N$. The quadratic matrix must be $3K/4$ with $K=F_Q-F_L$. Minimizing any set of positive quadratic coordinates with affine charge sources gives a negative semidefinite quadratic matrix, by completion of squares. For the saved pulse,
$$
 K_{00}=-(827x+13)\theta^2/252+O(\theta^4),\quad
 K_{11}=-20-28x+O(\theta^2),\quad
 |K_{01}|=|\theta|[(48+36x)/\sqrt7+(35+x)/\sqrt6]+O(\theta^2).
$$
Dropping the positive cross term in the last square gives an upper bound for the leading coefficient of the 01 principal determinant. With $z=x+1>0$ this is $-11771z^2/126-15842z/63-11806/63$. The determinant is negative for sufficiently small nonzero displacements at each fixed stretch. Passive charge relaxation alone therefore fails even for arbitrarily slow departure. The [distributed pressure construction](seed_pressure.md) keeps the positive energy of driven motion instead.
