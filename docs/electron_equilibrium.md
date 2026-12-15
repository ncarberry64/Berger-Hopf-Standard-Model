# What holds up the electron field?

[Study](BHSM_ELECTRON.md) · [Magnetic threshold](hopf_zero.md) · [Time-dependent pressure](electromagnetic_pressure.md) · [Code](../src/bhsm/systems/electron_equilibrium.py) · [Tests](../tests/test_systems_electron_equilibrium.py)

There are two ways to ask the question. Give the field the strength needed for a spatial zero and find the source and stress it requires. Or give the particle its actual current, let the fields and mass background respond, and see where they settle in a rotating frame. The two calculations miss one another by a large margin.

## One variation through the spacetime differential

Use the [saved normal problem](normal_domain.md) and [projected Hamiltonian](volume_source.md). Freeze the round geometry, keep the reflected sides, take $K_{F5}=1$ and write $c=\cos x$, $0\le x\le\pi/2$, $\rho=\pi/2-x$. The differential in this experiment is the spatial change of the existing signed response $\sigma=-F/2$ on one side and its reflection on the other. Its gradient is distributed over a finite region. The projected state samples the whole change.

$$
 F=(2x+\sin2x)/\pi,\quad \tau=F'=4c^2/\pi,\quad \Lambda=1-F^2,
 \quad g=15\Lambda^2/8,\quad P=\tau g,\quad \zeta=\int P/c,\quad \beta=P/(\zeta c).
$$

The effective intrinsic radius is $r=R/\zeta$ for parent radius $R$. The two projected readings are $q_i=\int\beta u_i$, written $(w,b)$. The two neutral traces give $C_i=4\pi^2(2,10/3)_i$ including both sides. There is one matter Hamiltonian with derivatives $D_i=\partial H_m/\partial q_i$ and integrated pressure trace $\Pi=2P_t+P_l$. Everything below refers to the **increment** relative to the parent background. With $W_f=F^2/\Lambda$ the [normalized material variation](material_reaction.md) gives

$$
 \xi=H_m-\Pi+\frac{\Pi+D\cdot(u-q)}{\zeta c},\qquad
 M_m=\int Fg\,\xi'=A_0\Pi+4D\cdot{\rm Cov}_\beta(W_f,u),\qquad
 A_0=4\langle W_f\rangle_\beta-1=\int Fg\sec x\tan x/\zeta>0 .
$$

Indeed $(Fg)'=P(1-4W_f)$, and the endpoint terms vanish. Holding the canonical data fixed in this variation is essential. For a static field the two quadratic forms are

$$
 E_g=\tfrac12\sum_i C_i\int\Lambda c[(u_i')^2+4u_i^2/c^2],\qquad
 M_g=\sum_i C_i\int F^2c[(u_i')^2+4u_i^2/c^2].
$$

A bounded addition to physical radial stress requires $M_m+M_g+M_{\rm other}=0$. The pressure per depth divided by $\rho^2$ tends to $-4$ times this sum divided by $\pi$. Physical volume per depth scales as $\rho^3$. A remaining nonzero sum means a $1/\rho$ term even though the integrated pressure is finite.

## The electron contribution in the stored launch

Read the saved $z_i$ and keep each positive occupation and its own reference deficit together. For any retained subset let $S=\sum z_i$ and restore the neutral scalar momentum $P_d=-S$. With $V=2\pi^2r^3$, $W=Vv_0^2$ the empty-field trace is $3S/r+3S^2/(2W)$. Here $A_0\simeq0.186577866$. The three separate moments are $0.397813783$ for tau, $0.561581297$ for muon and **$0.562593717$ for electron**. The common scalar adds $3A_0\sum_{i<j}z_iz_j/W\simeq0.00000155931$ when all three are present. This reproduces the archived $1.521990356$ without running any trajectory again.

The lightest mass gives the largest $z_i$ at the same positive spatial momentum, since $z_i=p/\sqrt{p^2+m_i^2}$. Removing the other two particles also removes their energy. In the stored isotropic Einstein comparison $3/r^2-\kappa E_e/V\simeq1.78984>0$. Even setting the expansion rate to zero would leave a shortfall. The single-pair comparison holds the geometry fixed and makes no claim to reproduce the gravitational history.

## Work backward from a held spatial zero

Impose the first common connection $w=b=-3/2$ on the projected state. The massive positive rest state has Bloch vector $(1,0,0)$ and $D=0$. Use the responding scalar root near one of $W k a(a^2-1)+2m=0$ with $k=v_0^2/8$. The trace is $-3U$ where $U=Wk(a^2-1)^2/4=m^2/(Wka^2)$. The root lies in $(0.99,1)$ by direct signs. With the stated controls $m<0.00046$, $W>8\times10^5$, $k>5500$, $A_0<1$, hence $|M_m|<10^{-14}$. Its calculated value is $-2.33\times10^{-17}$.

There is a lower bound independent of radial shape. Put $h=Fg/\zeta$. Both endpoint values vanish. Integrate by parts and apply Cauchy to the field and derivative together,

$$
 q_i=\int[(\beta-h')u_i-hu_i'],\quad
 q_i^2\le J\int F^2 c[(u_i')^2+4u_i^2/c^2],\qquad
 J=\int\left[\frac{c(\beta-h')^2}{4F^2}+\frac{h^2}{cF^2}\right].
$$

This applies to regular fields with finite moment and vanishing endpoint product $hu_i$. Infinite positive moment would fail as well. Since $\sin x\le F$ (compare derivatives and endpoints), $\Lambda\le c^2$ and $1-c\le F^2$. Thus $|\beta-h'|/F\le(15/2\pi) F(c\Lambda^2+4c^2\Lambda)\le75/(2\pi)$ and $h^2/(cF^2)\le225/64$. Integrating these bounds gives $J\le(\pi/2)[5625/(16\pi^2)+225/64]<64$. Consequently

$$
 M_g\ \ge\ \frac{\sum_i C_iq_i^2}{J}\ >\ \frac{48\pi^2}{64}\ >\ 7 .
$$

The estimate $J\simeq2.05454$ suggests a much stronger bound of $230.58$. The conservative inequality already suffices. Neither spreading the static field nor concentrating it near the median can cancel the pressure with this rest state. A physical holding mechanism would have to contribute its own current **and** opposing stress. No such source is silently counted here.

## Solve the radial field instead of imposing it

The common linear solution is

$$
 Lv=\beta,\quad L=-(\Lambda c\,\partial_x)' +4\Lambda/c,\qquad
 v'(0)=0,\quad \chi=\int\beta v,\qquad
 u_i=-D_i v/C_i,\quad q_i=-\chi D_i/C_i .
$$

The expression for $L$ denotes $Lv=-(\Lambda c\,v')'+4\Lambda v/c$. Its positive energy norm controls the load by $\int\beta^2 c/(4\Lambda)<\infty$. Completing the even finite-energy test functions in this norm and representing the load gives existence and uniqueness. Testing the negative part and using the interior equation yields $v>0$. At the pole $\Lambda c\sim8\rho^4/(3\pi)$ and $\beta\sim160\rho^7/(3\pi^3\zeta)$. The exponents solve $j(j+3)=4$. The $-4$ solution has infinite energy. If the coefficient of the regular $+1$ solution vanished, the forced term would begin at $-5\rho^5/(9\pi^2\zeta)$, contradicting positivity. So $v\sim a_1\rho$, $a_1>0$. This is a weighted finite-energy solution. A smooth Cartesian one-form $u_i\omega^3$ in a regular four-ball would require $u_i=O(\rho^2)$, a separate failure for nonzero sources.

Set $k_0=\beta c/(4\Lambda)=15\Lambda c^2/(8\pi\zeta)$, strictly decreasing. If $v$ starts rising at a stationary point or the median, $v\ge k_0$ there. Then $(\Lambda c\,v')'=4\Lambda(v-k_0)/c$ stays positive while $v$ rises. Such a rise cannot end or reach a zero pole value. Hence $v$ decreases and $0<\chi\le v(0)\le k_0(0)<0.6$.

For a prescribed $q_i$ the least-energy fields are $q_i v/\chi$ by orthogonal projection. At the held zero they cost about $635.697$ and give $M_g\simeq828.566$. Their required common holding derivative has magnitude $847.596$, while the state supplies zero. With actual sources let $\gamma=\sum_iD_i^2/C_i$. Then $E_g=\gamma\chi/2$. The covariance above becomes $4\gamma\,{\rm Cov}_\beta(W_f,-v)\ge0$ because both variables increase. This proves **both additions to $A_0\Pi$ are positive for a nonzero static current**, before truncation.

## Let the state and background respond together

Keep the saved electron mass parameter $m$, choose a frame with scalar coordinates $(a,0)$ and momenta $(0,-z/a)$, and take the Bloch vector $(X,0,z)$, $z=\sqrt{1-X^2}$. All three planar pairs rotate at $\Omega=-z/(Wa^2)$. The scalar momentum enforces the neutral constraint. It gives zero total axial momentum and preserves the combined charged occupation and deficit. Write

$$
 \ell=Wa^2/(4r^2),\quad \mu=\chi/(4\pi^2),\quad
 \delta=w-b=\frac{\mu z}{r(5+4\mu\ell)},\quad
 D=(z/(2r)+\ell\delta,\ 3z/(2r)-\ell\delta).
$$

These equations solve both field readings together. With $p_*=[3/2+(w+3b)/4]/r$, the [matter equations](../src/bhsm/systems/coupled.py) reduce to

$$
 X(2p_*+z/(Wa^2))-2maz=0,\qquad
 Wk a(a^2-1)+2mX+\frac{Wa\delta^2}{4r^2}-\frac{z^2}{Wa^3}=0 .
$$

Existence in the comparison follows by signs. Take $|a-1|\le10^{-10}$, $0\le X\le0.001$. Here $0.99<r<1$, $210<v_0<212$ and $0.00044<m<0.00046$. Since $\ell\delta<z/(4r)$ both readings have magnitude below $0.008$ and $p_*>1.49$. At fixed $a$ the first expression changes from negative to positive. It increases strictly, since $p_*$ increases as $z$ decreases, $Xz$ increases and $-z$ increases. Its unique root is continuous in $a$. On the two scalar faces the first term of the second expression has opposite signs and magnitude above $0.8$. All remaining terms together have magnitude below $10^{-5}$ using $\delta<zr/(Wa^2)$. Thus there is a joint root. These bounds also give $\gamma<0.025$ and $\Pi=2zp_*+3(z^2/(2Wa^2)-U)-Wa^2\delta^2/(8r^2)>2.97$.

| Reading | Relative equilibrium |
|---|---:|
| $w,b$ | −0.00355679, −0.00355794 |
| $\Omega$ | −0.00000115539 |
| $a-1$ | $6.23\times10^{-17}$ |
| $\Pi,\gamma$ | 3.00817757, 0.01919235 |
| $A_0\Pi$ | 0.56125935 |
| Matter change due to field profile | 0.00175199 |
| Static field reaction | 0.00466054 |
| Required other moment | **−0.56767188** |

The equations describe a relative equilibrium in the reduced subsystem. The second derivative with respect to relative phase is $-2maX$, while that with respect to scalar radial momentum is $1/W$. These variations preserve the neutral constraint. The point is a saddle of the constrained energy. A dynamical stability verdict would require the linearized evolution. Equating this solution with a persistent electron would be premature.

## Numerical checks

Use $v_N=\sum_{j=1}^N a_j c^j$, retaining the regular linear branch. The stiffness entries integrate $\Lambda c^{i+j-1}(4+ij\sin^2x)$. In exact arithmetic, energy orthogonality and Cauchy give
$0\le\chi-\chi_N=\|v-v_N\|_L^2\le\int (\beta-Lv_N)^2c/(4\Lambda)$.
Quadrature at 68 nodes and 52 decimal working digits gives $\chi\simeq0.37261540451$ and $a_1\simeq0.301697731$. The estimated right side falls from $1.09\times10^{-14}$ at six modes to $1.58\times10^{-28}$ at sixteen. These estimates are numerical, without outward rounding. The sign proofs use the differential equation. Independent tests compare even powers with the previous basis, differentiate the energy and pressure, rotate the state, and minimize the field moment under the held reading. No parent trajectory is repeated.
