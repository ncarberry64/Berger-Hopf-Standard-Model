# When does a moving charge maintain a geometric differential?

[Motion study](BHSM_MOVING_LEVELS.md) · [Angular response](organize_flow.md) · [Energy bound](exchange_budget.md) · [Calculation](../src/bhsm/systems/motion_mean.py) · [Tests](../tests/test_systems_motion_mean.py)

**If the mean share of the +6.5 level stays strictly above 70.6%, with a fixed margin on long windows, the moving state must retain a nonzero mean geometric differential.** The mean half-region charge contrast must then exceed 0.173 as well. A separate sufficient condition for the differential uses mean contrast above 0.714, without any restriction on a particular level.

These estimates use the instantaneous vertices directly. The [charged speed study](motion_speed.md) obtains a stronger two-component occupation bound by also using the time derivative of the state. The charge-only and signed projection tests below are independent of that argument.

These statements concern the finite winding-five optical system. They allow arbitrary time dependence in both mass blocks, all seven angular modes, the four pressure modes and the transverse Maxwell field at radial order ten. Keep the assumptions of the [closed motion result](exchange_limit.md), the saved angular inventories and live energy at most 9.851 on the connected side of the barrier. The conclusions apply when the drop in energy per flight tends to zero. No steady column, phase choice or one-flight period is required.

## Distinguish circulation from loss

Let $P$ be the squared overlap with the +6.5 free level, $Q$ the half-region contrast and $J$ the seven actual angular moments including the field. Remove uniform material rotation as in the [mean response law](organize_flow.md#a-mean-response-with-no-assumption-of-capture). Write
$$
 G=\frac{w_1+w_2-L_1 B_0}{\sqrt Z},\qquad
 D=\frac{L_2-L_1}{\sqrt{2Z}\sqrt Z}.
$$
On an interval of length $H$, brackets indicate means. Then $[G]=-D[J]+O(1/H)$. The sign is important. A geometric response opposed to the mean angular load can be present even when the time-dependent parts obey all the lossless restrictions. The [sliding argument](exchange_limit.md) removes dissipative harmonics. It puts no zero requirement on $[J]$.

Here are three simultaneous lower bounds, each including an endpoint correction.
$$
 \begin{aligned}
 \|[G]\| &\ge ([P]-0.706)_+/27000-O(1/H),\\
 \|[G]\| &\ge ([Q]-0.714)_+/295000-O(1/H),\\
 d^T[G] &\ge r_1(16[P]+13[Q]-20.43)-O(1/H).
 \end{aligned}
$$
In the last line $d$ is the original three-component angular readout padded by zeros, $r=-D^T d$ and $r_1\simeq 7.5740\times10^{-6}$. This is a particular signed measurement. The other two tests allow the response to move between components.

The [overlap estimate](recurrence_levels.md#a-sign-test-valid-in-the-full-retained-space) gives $Q\ge 2(\sqrt{63P/64}-\sqrt{(1-P)/64})_+^2-1$. The right side is convex, since above $P=1/64$ it is affine minus a positive multiple of $\sqrt{P(1-P)}$ and its derivative joins zero at the threshold. Jensen's inequality gives the same estimate for the means. This proves the charge statement. Sign at **every instant** needs separate control such as $P(t)>0.62402$ throughout.

## Certify the angular projections

Use the normalized free column $c$ and the [free pair energy](exchange_budget.md) $F=2c^\dagger E c$. Write $y_\ell=\Omega_\ell p_\ell/\sqrt\lambda$ for the magnetic potential in energy units. The full transverse radius satisfies $\|y\|\le u<9$. In the existing energy lower bound replace $0.038u^2$ inside the pressure square by $0.342u$. Completing the square in the remaining quadratic after subtracting $0.8u^2$ gives
$$
 H_{\rm live}\ge F+0.8u^2-0.25,\qquad
 \|y\|^2\le c^\dagger B c,\qquad
 B=(10.101\,\mathbf1-2E)/0.8 .
$$
The last inequality holds on the budget component. The matrix $B$ itself can have negative eigenvalues.

For a real direction $v$ in angular moment space write $v^TJ=c^\dagger(S+\sum_\ell y_\ell M_\ell)c$. Here $S=2\sum_j v_j S_j$ uses the matter angular matrices. For the [Gauss correction](recurrence_charge.md), $M_\ell=2\sqrt\lambda\sum_{jk}v_j C_{jk\ell}V_k/\Omega_\ell$ with $C$ the angular cross tensor and $V_k$ the scalar matrices in the same basis. For an observable matrix $O$ and any $\beta>0$, completing the squares in $y_\ell$ and using $|c^\dagger M_\ell c|^2\le c^\dagger M_\ell^2 c$ gives
$$
 c^\dagger O c-v^TJ\le
 \lambda_{\max}\!\left(O-S+\beta B+\frac{\sum_\ell M_\ell^2}{4\beta}\right).
$$

Use the matrices representing the indicated observables in the table. The directions were chosen numerically to find useful bounds and fixed before checking their eigenvalues. The inequality holds for every choice independently of optimality.

| Observable | Direction | $\beta$ | Upper eigenvalue |
|---|---|---:|---:|
| $P$ | $(3448,1378,-5,-17,56,-131,40)/10^5$ | 0.00256 | 0.705793 |
| $Q$ | $(4257,-3255,-657,1593,262,-1125,31)/10^5$ | 0.00045 | 0.712997 |
| $16P+13Q$ | $r/r_1$ | 0.014 | 20.427642 |

The first two directions have $\|D^{-T}v\|$ below 27000 and 295000 respectively. Substituting into the mean law and projecting against $-D^{-T}v$ proves the displayed bounds. The quoted thresholds leave rounding room around numerical matrix evaluations. No interval certificate or optimal threshold is asserted.

## Keep the endpoint terms

Write $\nu=1/6$, $I$ for material inertia, $C_s$ for the matrix mapping angular modes to the skin basis, $c_0=C_s^T e_0$, $U$ for material velocity profiles on the cut and $u_f=U e_0$ for the rigid profile. Let $k(a)$ denote the angular symbol with columns in face space and $\bar k$ its age average. All face products below use the cut measure. Define
$$
 p_F(a)=\int_0^a F(s)\,ds-\frac{T}{2\epsilon}\bar F,\qquad
 p_2'(a)=k(a)-\bar k,\qquad \bar p_2=0.
$$
For the contacting sky $h_1$, set $Y_k=\langle p_k,h_1\rangle$ and $Y_u=\langle p_{u_f},h_1\rangle$. For the transparent sky $h_2$, set $Y_2=\langle p_2,h_2\rangle$. Brackets here average the face product over age. Put $x_\perp=x-e_0x_0$ and $M=\bar k^T U$ with face inner products understood. Then
$$
 [G]=-D[J]+\Delta A/H,\qquad
 A=Z^{-1/2}\left\{
 L_1\left(Y_k+(M+I C_s^T)x_\perp-\frac{I c_0}{I+\nu}Y_u\right)+L_2Y_2\right\}.
$$

Indeed $p_F(T)=(1-2\epsilon)p_F(0)$. Integration by parts against the transport law gives $\dot Y_k=\langle k,h_1\rangle+w_1/3-M\dot x$ and $\dot Y_u=\langle u_f,h_1\rangle-\nu\dot x_0$. Since $Me_0=0$, the rigid angle disappears after using the conserved first inventory to eliminate $\dot x_0$. Periodic transmission and rigid orbit means give $\dot Y_2=\langle k,h_2\rangle+T_2 w_2$. Substitution into the two field equations proves the formula. The [bounded coordinates](exchange_limit.md#the-energy-bound-supplies-the-required-regularity) keep $A$ bounded.

## Check the recorded motion

The previously saved trips 289–432 have mean contrast 0.809964. The smallest trip mean is 0.791599. The charge inequality alone gives $3.25\times10^{-7}$ for the positive long-window term before subtracting the endpoint contribution. Endpoint weights alone cannot be substituted for time-averaged occupations.

The new calculation reconstructs the contacting sky at both endpoints from the preceding outgoing trace $h_{\rm out}$ and recorded first field,
$$
 h_1(a,t)=h_{\rm out}(t-a)-\int_0^a k'(s)w_1(t-a+s)\,ds.
$$
It obtains the transparent primitive directly from the stored moments. In the measured finite-window estimates it uses the **signed** endpoint terms, then subtracts the norm of the difference between the reconstructed identity and the observed geometric mean, times the readout norm for the signal. These estimates check the recorded data. They give no independent bound on accumulated trajectory error.

For trips 433–864 the mean contrast is 0.84740 and the mean +6.5 share is 0.79221. The observed mean differential has norm $1.25755\times10^{-4}$. The signed readout is $6.63639\times10^{-5}$ against a lower estimate of $2.46778\times10^{-5}$. Including both endpoint terms leaves a difference of $5.61\times10^{-10}$ in the mean field norm.

At trip 432 the largest difference between the reconstructed contacting moments and their stored values is $4.22\times10^{-4}$. The memory integral differs by $1.04\times10^{-5}$. At trip 864 those two discrepancies are $6.45\times10^{-4}$ and $2.58\times10^{-5}$. Replacing five Gauss nodes per spline cell by eight changes neither discrepancy at the stored precision. The restart therefore contains a small inconsistency between the stored evolution and the spline history. Its origin and long-time effect need a separate check. The diagnostic leaves both intact. The algebraic estimates remain conditional on the optical equations and the stated budget. They do not prove that the required occupation or contrast persists forever.
