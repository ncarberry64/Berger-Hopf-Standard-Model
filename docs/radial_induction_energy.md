# What the parent must bring to the release

[Overview](BHSM_RADIAL_INDUCTION.md) · [Constrained dynamics](radial_induction_feedback.md) · [Numerical record](../artifacts/systems/radial_induction.json) · [Tests](../tests/test_systems_radial_induction.py)

## A charge and field budget can miss the parent

Use the energy and notation of the [transfer equations](radial_induction_feedback.md). The target $X_*$ includes the matter wave up to phase and its stationary Maxwell field. Write $E_*=H_0(X_*)=12.9994728131$. The earlier preparation matches this value to the stored precision in the matter and field account. With initially unperturbed rays, the new energy moment is $e=-21.55464076$, hence $u=e/D=-0.000473946$ and $\dot u$ is zero to numerical precision. The contribution $-Ku^2/2$ is about $-0.01404663$. The initial $um$ is below $3\times10^{-11}$ in magnitude. The full projected energy is **12.98542619**. Even the earlier zero-current launch at energy 13 is short by 0.01352003 after imposing the same constraint.

The constraint determines this deformation. Suppressing it at launch would violate the clock equation. Treating its subsequent relaxation as an extra source of energy would count the same interaction twice.

## Can a returning ray carry the negative difference?

At $X_*$ both $m$ and $e$ vanish. The matter rows can be made real and the field velocity is zero. The derivatives with respect to the conjugate momenta vanish there for all three matter functionals, so $\{e,H_0\}=\{e,m\}=0$. Thus $Du=\sum r_k$ and $D\dot u=\sum \dot r_k$ even if the rays still carry a disturbance. Put

$$
 A=\sum f_k/k^2,\quad B=\sum f_k,\qquad
 \alpha=KA/D^2,\quad\beta=bB/D^2 .
$$

Cauchy–Schwarz on each sum gives

$$
 \mathcal H-E_*\ \ge\
 \frac{1-\alpha}{2}\sum_k k^2r_k^2/f_k+
 \frac{1-\beta}{2}\sum_k\dot r_k^2/f_k .
$$

The two multipliers $1-\alpha$ and $1-\beta$ are 0.73066 and 0.87612. Hence the launch with no incident ray perturbation cannot reach the exact circulating target at any time under these equations, **even allowing residual parent motion**. The same strict shortfall excludes convergence to that state. The quadratic form in the remaining ray variables stays positive definite near the target and its minimum depends continuously on $X$. This is a statement about the specified target in the restricted Hamiltonian. Other persistent configurations remain possible.

If the energy exactly matches, reaching $X_*$ would require both ray oscillators to be at rest at zero displacement. This is the complete equilibrium up to wave phase. Uniqueness of the regular autonomous equations precludes hitting that orbit at a finite time from a different state. Approaching it asymptotically is a separate question. The calculated linear frequencies give no evidence for damping. The test of useful capture is lasting proximity and charge retention, not exact arrival in a finite time.

## Three preparations with the correct total

Keep $X$ fixed at the original launch. For an initial ray energy $E_r$ one has $|R|=|\sum r_k|\le\sqrt{2AE_r}$. To raise the total energy most efficiently while $e+R$ remains negative, increase $R$ up to this bound. The remaining scale contribution $um-Ku^2/2$ increases over that interval. Putting the energy into rate changes would reduce the attainable $R$ and the kinetic term cannot be positive.

For these initial data $\{e,m\}=0$ because the mass variation moves into the other mass leg at zero field. The initial $\{e,H_0\}$ also vanishes for the selected profile. One way to check the latter is to take the imaginary part of the matrix element of $Q_q H_{\rm free}^2$. In the occupied mass leg $H_{\rm free}^2$ is a diagonal radial Jacobi pair plus the spatial Dirac operator, up to scalar terms. The two diagonal rows each have constant phase and the off-diagonal contribution to the imaginary part is proportional to $\int q'(y)K f(y)\,dy=0$ by reflection. The constrained launch with zero ray velocities therefore has $\dot u=0$.

The least-energy solution takes $r_k=R(f_k/k^2)/A$, $\dot r_k=0$. Solve the first root on $0<R<-e$ of

$$
 H_0(X)+R^2/(2A)+m(e+R)/D-K(e+R)^2/(2D^2)=E_* .
$$

The two displacements are 3.60949 and 3.75495. Their energy is 0.00608790, smaller than the original gap because the parent deformation changes as well. This minimum refers to the two projected oscillator coordinates. It does not assign a preparation cost to the complete parent universe.

For an independent timing test set both displacements to zero and the rates to $(v,-v)$. Their sum vanishes, so the scale and its rate are unchanged. The energy gap fixes $|v|=14.06400$. Compare both signs. No rate or phase is reset later. The [eight-cycle results](BHSM_RADIAL_INDUCTION.md) show that all three initial conditions still permit transfer back out of the target.

## Why adding radial profiles preserves the energy obstruction

This endpoint estimate permits finitely many **even, nonconstant** radial harmonics $q_j$, with the same unit-scale quadratic coefficients $D_j=2L_j/\gamma$, $K_j=6(L_j-2)/\gamma$, $L_j=4j(j+1)$. It does not claim to evolve a system of multiple lapse constraints. At the stationary target the mutual brackets of all the energy moments vanish by the real-phase argument above. This is enough for the endpoint bound.

Let $p,m$ in this paragraph denote the two uniform ray ratios $L_1+L_2,L_1-L_2$. For the harmonic with temporal frequency $k=2r>0$ the Legendre addition formula gives the orbit coefficient

$$
 a_{jr}(p,m)=\sqrt{2j+1}\frac{(j-r)!}{(j+r)!}P_j^r(p)P_j^r(m)
$$

for $j\ge r$ and zero otherwise. Here $P_j^r$ is the associated Legendre function. At fixed $r$ these products are mutually orthogonal in $dp\,dm/4$, with norm squared $1/(2j+1)$. Write $Q=\sum h_j a_{jr}$. For the projected response only the even part of $Z=4I+L_1 I_1+L_2 I_2$ survives. Indeed $|Q|^2$ is unchanged by exchanging or simultaneously negating the ratios. These operations reverse the odd momentum and mixed shear terms of the [saved distribution](circulation_streams.md). Thus

$$
 Z_{\rm even}=4C-g(L_1^2)-g(L_2^2),\qquad
 C=3/(2\gamma),\quad g(x)=4e_p(x)+2x e_p'(x),
$$

where $e_p$ is the even ray polynomial. For $g(x)=g(0)+xv(x)$ the calculated constant is 0.001413 and the absolute sum of Chebyshev coefficients of $v$ is below 5,994. This bounds $|v|$ on $[0,1]$ for the fitted polynomial.

Integration in one ratio removes all cross terms of the other ratio's squared moment. The normalized $p^2$ moment on row $j$ is

$$
 \frac{(j+1)^2-r^2}{(2j+1)(2j+3)}
 +\frac{j^2-r^2}{(2j-1)(2j+1)} \le \tfrac12\quad(r\ge1)
$$

by the three-term recurrence. Consequently $\langle(L_1^2+L_2^2)|Q|^2\rangle\le\langle|Q|^2\rangle/2$. Although $Z$ itself can be negative, its **projected** form is bounded between 2,688 and 8,684 times the unweighted form. These numbers are conditional on the fitted coefficients, evaluated in floating point.

Use residue matrices $F_k=2k^2\langle Z a_r a_r^T\rangle$, with $a_r$ the column of coefficients. Factor them as $F_k=C_k C_k^T$ on their ranges, so standard oscillator coordinates contribute $C_k z_k$ to the constraint. Parseval on each orbit gives

$$
 \sum F_k/k^2\preceq8684\,I,\qquad
 \sum F_k\preceq8684\,\operatorname{diag}(L_j/3).
$$

The second identity uses the mean square directional derivative on the unit sky. Substitute into the two Cauchy bounds with diagonal $D,K$. Since $L_j\ge24$, the position and velocity losses are at most $8684(3\gamma/2)(24-2)/24^2<0.526$ and $8684\gamma/48<0.191$. The endpoint remains positive for every such finite set of profiles.

At the unchanged launch every extra scale contributes at most $m_j^2/(2K_j)$ by completing the square. The initial mass source vanishes, so only the stationary subtraction remains. At either retained matter order its normalized single-leg density is a nonnegative polynomial of degree at most 37. Bounding each normalized Legendre coefficient by the supremum of the basis function gives a density norm at most 38. Thus $\|\mathbf m\|_2\le2\mu(38)<0.038$ and the total possible positive correction is below $6\times10^{-9}$. The kinetic contribution is nonpositive. The original shortfall therefore survives. This estimate excludes changes of mean size, other gravitational components and changes of the background distribution.

## Is the projected response consistent with positive flow?

For the single retained profile a realization of the linear impulse solution on each orbit has

$$
 \delta I=\sum_{k=2,4}\frac{2Z a_k}{f_k}
 (k^2 r_k\cos(k\theta)-k\dot r_k\sin(k\theta)).
$$

Averaging it against $q_2$ returns $\sum r_k$. Transport along $\dot\theta=1$ gives $-Z h\,d q_2/d\theta$. By Cauchy, $|\delta I|^2\le8 E_r Z^2\sum k^2 a_k^2/f_k$. The [polynomial grid check](../tests/test_systems_radial_induction.py) finds $I>480$ and $Z^2\sum k^2 a_k^2/f_k<16000$ for the fitted distribution. It substitutes cosines for the two ratios. Each coordinate of a trigonometric polynomial of degree $d$ has second derivative bounded by $d^2$ times its uniform norm. Linear interpolation with spacing $\pi/256$ has error at most $1/8$ times the spacing squared times this derivative bound. Applying this in each coordinate bounds the error of bilinear interpolation by $(d\pi/512)^2$ times the uniform norm. The separate degree limits are 34 and 76. The sampled $E_r<0.3$ then gives $|\delta I|<200$. This is a consistency check at the reported times in the linear ray approximation, without interval certification or a nonlinear ray solve.
