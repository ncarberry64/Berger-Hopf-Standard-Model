# How one environment responds to each charged family

[Environmental response study](BHSM_KNOT_RESPONSE.md)

**The same fixed caps support bounded small oscillations for each of the three compensated occupations tested separately.** The scalar amplitude rises slightly for the electron and falls for the muon and tau. A wave that can propagate changes the oscillation frequency in the opposite direction from an instantaneous adjustment in every row. Each state still requires an opposing stress near the poles.

Each experiment contains one occupied leg and its reference deficit. It is electrically neutral overall. The current below includes both. The material, metric, surface location and radius remain fixed. These comparisons describe internal linear motion in the weighted field energy domain. They do not determine particle lifetimes, binding of an isolated charge, or nonlinear or moving boundary stability.

## Numerical comparison

All inputs and readings use the same dimensionless controls. The electron row comes directly from the two saved studies. The other rows change only the family Yukawa coefficient. The last column is the extra moment needed for bounded incremental stress at the poles.

| Pair | Scalar shift $a-1$ | Current $-2z$ | Squared frequency before mixing | Instantaneous shift | Propagating shift | Required moment |
|---|---:|---:|---:|---:|---:|---:|
| Electron | $+6.226\,10^{-17}$ | −1.99999991 | 10.08827045 | $+2.130\,10^{-9}$ | $-2.018\,10^{-9}$ | −0.567672 |
| Muon | $-1.130\,10^{-12}$ | −1.99638374 | 10.12493753 | $+8.681\,10^{-5}$ | $-8.164\,10^{-5}$ | −0.566636 |
| Tau | $-2.215\,10^{-10}$ | −1.41302738 | 20.23863392 | $+0.017014$ | $-0.002581$ | −0.400015 |

Shifts apply to squared frequency in time $t/R$. The table uses 16 powers of $\cos x$ per field for comparison with the saved electron calculation. The separation and sign arguments below hold without a radial cutoff. They apply to the stated branch and do not bound all digits in the table.

## The sign change in the scalar response

Use the common radius $r$, scalar scale $v_0$, $W=2\pi^2r^3v_0^2$, $k=v_0^2/8$, $m=v_0 Y_f/\sqrt2$, and parent radius $R=\zeta r$. The scalar and the occupied Bloch vector rotate together at $-z/(Wa^2)$. Their angular momenta cancel in the neutral constraint. Write $X=\sqrt{1-z^2}>0$ for the Bloch transverse component. In the notation of the electron equilibrium, the common projected potential and the difference are

$$
 U_Q=(3w+5b)/8=-3\chi z/(32\pi^2 r),\qquad
 \delta=w-b=\frac{\chi z}{r(20\pi^2+\chi Wa^2/r^2)}.
$$

Here $\chi=G(0)$ is the static radial response. With $L=3+2U_Q-\delta/4+rz/(Wa^2)$ the two equilibrium equations read

$$
 XL=2rma z,\qquad
 Wk a(a^2-1)=
 \frac{z^2}{Wa^3}
 \left[1-\left(\frac{Wa^2\delta}{2rz}\right)^2\right]-2mX .
$$

The first term on the right is the support from the angular momentum after paying for the relative gauge gradient. Its bracket lies between $3/4$ and one. The other term grows with both mass and transverse occupation. The common scalar can therefore shift either way under different preparations.

Here $0.994<r<0.996$, $210<v_0<212$, $8\,10^5<W<9\,10^5$, $k>5500$, and $2rm_\tau$ agrees with 3 to $10^{-15}$. The saved ratios to tau lie in $(0.060,0.061)$ and $(0.00029,0.00030)$ for muon and electron. The bounds below give $1/\pi\le\chi<0.39$. On $|a-1|\le10^{-9}$ this gives $2.992<L<3.000002$. The first equation has a unique continuous root in $0<z<1$ at each $a$. Indeed $XL/z$ decreases strictly since $L=3+\ell_0 z$ with $|\ell_0|<0.009$. On the two scalar faces the left side of the second equation has opposite signs with magnitude above 8, while its right side stays below 4 in magnitude. This proves existence on the branch.

The first equation gives $z=L/\sqrt{L^2+(2rma)^2}$. Thus $0.70<z_\tau<0.72$ and $z_\mu,z_e>0.99$. For the electron $X<0.00031$ and $2mX<3\,10^{-7}$, below the remaining angular contribution of at least $8\,10^{-7}$. For each heavier family $2mX>0.01$ and that contribution is below $2\,10^{-6}$. This proves the scalar signs independently of the small differences in the table.

The pressure trace is $z(L-rz/(Wa^2))/r+3[z^2/(2Wa^2)-Wk(a^2-1)^2/4]-Wa^2\delta^2/(8r^2)>2$. The positive material and field moments in the saved static calculation multiply the same nonnegative source factor $\sum_i D_i^2/C_i$. They reinforce this pressure. The regular finite energy solution still has a linear pole term where a smooth Cartesian one-form would require quadratic vanishing.

## Why the radial spectrum needs a stronger estimate

The saved electron comparison isolated one negative energy oscillator below a squared frequency of 10.3. Tau lies much higher. We need to exclude a collision with either propagating field.

Use depth $x\in[0,\pi/2]$, $c=\cos x$, $s=\sin x$, $F=(2x+\sin2x)/\pi$, $\Lambda=1-F^2$, $p=\Lambda c$ and $f=15\Lambda/(2\pi\zeta)$. The projection is $b_u=\langle f,u\rangle_p$, with $\langle f,1\rangle_p=1$. The free radial form is

$$
 \langle u,Tu\rangle_p=\int p[(u')^2+4u^2/c^2]\,dx.
$$

Use the even natural median condition and the finite energy completion at the pole. Put $t=s^2$, $H(t)=\Lambda/c^3$ and $h=\sqrt H$. Multiplication by $h$ carries this space unitarily to weight $c^4$. Integration by parts carries $T$ to the same differential form with weight $c^4$ plus potential

$$
 V=\frac{h_{xx}-4\tan x\,h_x}{h}
   =\frac32-\frac{16c}{\pi^2 H}
             -\frac{t(1-t) H_t^2}{H^2}.
$$

To check its lower bound, differentiating $F$ gives
$4t(1-t)H_{tt}+(2-12t)H_t-3H=-32\sqrt{1-t}/\pi^2$.
After two more derivatives $J=H_{tt}$ satisfies

$$
 4t(1-t)J''+(10-28t)J'-35J=8/(\pi^2(1-t)^{3/2}).
$$

At $t=0$ the function is analytic. Near one, integration of $1-F$ gives
$H=8/(3\pi)+4c^2/(5\pi)-16c^3/(9\pi^2)+O(c^4)$, so $J$ tends to negative infinity. A nonnegative maximum is impossible both inside and at zero by the differential equation. Hence $J<0$. Since $H_t(0)=3/2-16/\pi^2<0$, concavity yields $1\ge H\ge1-0.152t$ and $|H_t|\le4/(5\pi)<0.255$. Using $c\le1-t/2$ gives $1-c/H\ge0.348t$. Substitution proves $V>-0.122$. The bounded weight change and the vanishing endpoint terms extend the form identity by completion.

For the comparison operator without $V$, write the test function as $c\,P(s)$. Its action after division by $c$ is $-(1-s^2)P''+7sP'+5P$. Orthogonal even polynomials in weight $(1-s^2)^{5/2}ds$ are complete by polynomial approximation in $s^2$ and give eigenvalues $(n+1)(n+5)$ for $n=0,2,4,\ldots$. Integration by parts and the increasing eigenvalues give the corresponding form bounds and compact embedding. Thus with $e$ the normalized $c$ in the transformed space,

$$
 T\ \ge\ 20.878\,I-16\,ee^* .
$$

In particular the second eigenvalue exceeds 20.878. The first is below $2\pi<6.3$ by the constant trial in the original space, using $(8/3\pi)c^4\le p\le c^4$. The same trial gives $\chi\ge1/\langle 1,T1\rangle_p\ge1/\pi$.

## The loaded field also stays clear

In the transformed space write $\widehat f=hf/\|f\|_p$. Two integrals control the angle to $e$,

$$
 N=\int\Lambda^3 c\,dx=
 \frac{1048576(17552925952-1758511755\pi^2)}{573597399375\pi^6},\qquad
 L_5=\int\Lambda c^5\,dx=\frac{692224}{165375\pi^2}.
$$

These follow by expanding $F$ and integrating powers of $x$ and $\cos x$ by parts. The normalization $\zeta=512(43264-3675\pi^2)/(11025\pi^5)$ gives $1.89<\|f\|_p^2=(15/(2\pi\zeta))^2 N<1.90$. Hence $\chi\le\|f\|_p^2/4.878<0.39$. Jensen's inequality for the power $3/2$ with weight $c^8$ and argument $\Lambda/c^3$ yields

$$
 |\langle e,\widehat f\rangle|^2
 =\frac{(\int\Lambda^{3/2}c^{7/2}\,dx)^2}{N\int c^6\,dx}
 \ \ge\ \frac{L_5^3}{N(35\pi/256)(5\pi/32)}>0.965.
$$

For any $9.8\le\lambda\le20.26$, write $hu=(b_u/\|f\|_p)\widehat f+u_\perp$. With $q=|b_u|/\|f\|_p$ the quadratic form of $T-\lambda$ is at least

$$
 (0.618-16\cdot0.035)\|u_\perp\|^2
 -32\sqrt{0.035}\,q\|u_\perp\|-16q^2 .
$$

It is strictly positive on the zero projection space. At $b_u=1$ its minimum is greater than $-(16+256\cdot0.035/0.058)/1.89>-100$. The constant trial gives a negative value. Since $T-\lambda$ is invertible and the constrained form is coercive on variations, the multiplier equation gives the minimum $1/G(\lambda)$ for $G(\lambda)=\langle f,(T-\lambda)^{-1}f\rangle_p$. Consequently

$$
 -\frac{1.90}{\lambda-6.3}\le G(\lambda)<-1/100,\qquad
 0<G'(\lambda)\le\frac{1.90}{3.5}\left(\frac1{3.5}+\frac1{0.618}\right)<1.04.
$$

For the derivative, the positive part of the spectral sum for $G$ is smaller than the magnitude of its one negative term. Each differentiated denominator costs at most the reciprocal distance to its part of the spectrum.

## Bounded internal motion

Use the constrained tangent equations of the electron study, including the same gauge rotation and a scalar radial oscillator. In time $t_{\rm proper}/R$, the oscillator with negative quadratic energy has bare squared frequency

$$
 \mu=\zeta^2[L^2+(2rma)^2]-v^2/(Wa^2),\qquad v^2=R^2\,2maX .
$$

For tau, $z>0.70$ and $\chi\ge1/\pi$ sharpen $L<2.9958$. Thus $20.21<\mu_\tau<20.245$. For muon $10<\mu_\mu<10.18$. The remaining coefficients are

$$
 \begin{aligned}
 P&=R^2[k(3a^2-1)+3z^2/(W^2a^4)+\delta^2/(4r^2)],&
 t_1&=R\sqrt W a\delta/(2\sqrt5\pi r^2),\\
 \ell&=Wa^2/(20\pi^2r^2),&
 d_0&=-R(2mz/X+2z/(Wa^3))/\sqrt W,\\
 d_1&=-1/(4\sqrt5\pi r),& d_2^2&=3/(16\pi^2 r^2).
 \end{aligned}
$$

Substitution using $2mz/X=L/(ra)$ gives $v^2<2.5$, $P>10000$, $|t_1|<0.001$, $\ell>4000$, $|d_0|<0.004$, $|d_1|<0.04$ and $0.018<d_2^2<0.020$. The scalar and the field difference have positive form above 20.26, since the scalar cross term costs at most $P y_0^2/2+2t_1^2 b_u^2/P$ and the remaining projection penalty exceeds 100. The other field has the free spectrum above.

For $H_g=G/(1+\ell G)$ the exact shift equation is

$$
 \lambda-\mu=C(\lambda)=
 v^2\left[d_2^2 G+d_1^2H_g+
  \frac{(d_0-t_1H_g d_1)^2}{P-\lambda-t_1^2H_g}\right].
$$

Here $0<H_g<1/3900$, $H_g'<1.04/39^2$. The negative term dominates both positive terms. The magnitude is below $2.5\cdot0.020\cdot1.90/(\lambda-6.3)$. Differentiation with $J_g=(d_0-t_1 H_g d_1)/(P-\lambda-t_1^2 H_g)$ gives $C'=v^2[d_2^2G'+(d_1-t_1J_g)^2H_g'+J_g^2]<0.06$ because $|J_g|<0.005/9000$. The endpoint signs and monotonicity isolate exactly one root in $[9.8,10.3]$ for muon and $[20.18,20.26]$ for tau. Replacing $G$ by $\chi$ makes every shift positive, with a unique root between $\mu$ and $\mu+0.03$ by the same scalar denominator bound.

For clarity, the coupled acceleration has block matrix $[(\mu,-g^*),(g,B)]$, where $B$ is the positive block of scalar and two fields and $g=v(d_0,d_1f,d_2f)$. Its eigenvector at the isolated root is $(1,-(B-\lambda)^{-1}g)$. The squared norm of the second part equals $C'<0.06$. The line therefore has negative signature in the metric $\operatorname{diag}(-1,I)$. On its invariant orthogonal complement $|u|^2\le0.06\|y\|^2$ for scalar coordinate $u$ and remaining coordinates $y$. Since $B\ge4$ and $\|g\|^2<0.11$, the loss in potential energy there is at most $(20.26\cdot0.06+2\sqrt{0.11\cdot0.06})\|y\|^2<1.4\|y\|^2$. The conserved quadratic energy controls the full positive form norm on that complement. Reversing the sign of the isolated oscillator's energy controls its bounded motion separately. This proves linear boundedness after removing the common rotation and fixing the charge and Bloch length. The equilibrium remains a saddle.

## Replay and boundaries

The function `family_caps.audit(electron, bubble, coupled)` reads the three whole records from the systems archive. It reuses the saved static gain and pressure coefficients and copies the electron equilibrium and frequency comparison. It computes the propagating radial matrices using exact moment recurrences evaluated at 58 decimal digits. The independent tests compare to quadrature, differentiate the original unrotated matter Hamiltonian, check the cartesian rotating frame, and test the unsplit weak and hypercharge pencil. No measured masses, fitted field strengths or lifetimes enter. The separate calculation does not add these three solutions together.
