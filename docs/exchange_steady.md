# Could the observed level mixture become steady?

[Level exchange](BHSM_LEVEL_EXCHANGE.md) · [Energy barrier](exchange_budget.md) · [Reduced equations](organize_cost.md) · [Calculation](../src/bhsm/systems/exchange_steady.py) · [Checks](../tests/test_systems_level_exchange.py)

**A steady column at the remaining budget would have to lose almost its entire positive free population.** A time-dependent differential can evade that restriction. This answers a question that the energy test of a freely beating pair cannot settle.

Work only in the retained optical model. By steady we mean constant fields, relative velocities, strain and ray distributions, allowing a rigid angle drift and one common phase rotation of the normalized charged column. The two angular inventories, transparent orbit means and diagonal tensor means are the saved ones. This excludes undamped translating waves and a genuinely time-dependent column. The results use analytic norm estimates with numerical finite matrices, without interval certification.

## The pressure and Maxwell conditions at rest

The zero-frequency [angular solution](organize_flow.md) fixes the shift $\sigma=(w_1-w_2)/\sqrt{2Z}$, and [mean pressure balance](recurrence_pressure.md) gives strain $d=-RP$. These are exactly the stationary values in the [reduced energy](organize_cost.md). They include the raw matter and Maxwell pressure. At these values the contact and shear mismatches vanish. The charged equation requires an eigenvector of the resulting Hamiltonian, and both transverse derivatives of the reduced energy must vanish.

Take $y=\Omega p/\sqrt\lambda$, $z=v/\sqrt\lambda$ and $u=\|(y,z)\|$. Here $p,v$ are Maxwell variables and $\Omega$ is the diagonal frequency matrix. In the notation of the [energy envelope](exchange_budget.md) let $A(u)=0.47+0.003u+0.038u^2$. On the component reached from the saved state, $u<9$ and $\|R^{1/2}P\|\le A(u)$. Dilate $(y,z)$ simultaneously. The bare quadratic derivative is $2u^2$. The magnetic term contributes at most $0.136u$ in absolute value. The angular derivative is bounded by $0.0024u$ using the linear dependence of $J$ on $y$ and the shift bound below. The pressure credit contributes at most $A(9)(0.003u+0.076u^2)$. Thus
$$
 u\le \frac{0.136+0.0024+0.003 A(9)}{2-0.076 A(9)}<0.09 .
$$
The $z$ equation is homogeneous with matrix $I+\sum_i d_i W_i$, where $W_i$ are the transverse speed vertices. The perturbation has norm below 0.018 at this radius, so $z=0$.

Write $H=H_f+V$. The upper bounds for the mass, electric, magnetic, angular and strain parts of $\|V\|$ are respectively 0.000446, 0.004584, 0.006033, 0.152090 and 0.108608. The sum is below 0.273. If $p_+$ is the total free positive weight, the variance of $H_f$ is at least $13^2 p_+(1-p_+)$ by separating the two signs. On a stationary eigenvector of $H$, that variance is $\|(1-cc^\dagger)Vc\|^2$. Hence
$$
 \min(p_+,1-p_+) \le
 \tfrac12(1-\sqrt{1-4(0.273/13)^2}) < 0.000442 .
$$
At trip 432 the remaining energy 9.316532 requires **at least 5.41% negative weight**. This excludes the positive majority at rest, leaving $p_+<0.0442\%$. The observed weight is about 84.91%. The sign in this argument is a sign of the free energy. Electric charge contrast is a different observable.

## Bounds for the stationary map

The following supplies the norm estimates and checks how many resting solutions exist within this class. Use the [vertices](directional_flow_equations.md) as represented by the saved matrices. All matrix norms below are spectral, all vector norms Euclidean and absolute values on matrices entrywise. Put $s_k=\|V_k\|$ for the electric scalar matrices, $r_k=2\sqrt{2k+1}$ for the bound on $|\rho_k|$, $S_j$ for the angular matter vertices and $C_{jk\ell}$ for the angular cross term of scalar $k$ with Maxwell mode $\ell$. Set $h_\ell=\sqrt\lambda/\Omega_\ell$,
$$
 D_j(x)=\left\|\left(h_\ell\sum_k |C_{jk\ell}|x_k\right)_\ell\right\|,\quad
 B_j=\|S_j\|+u D_j(s),\qquad
 K=|L_1+L_2|/(2Z).
$$
The constant shift at zero source is $\sigma_0$. Then $|\sigma|\le|\sigma_0|+K(2\|S_j\|+uD_j(r))_j$ and also $|\sigma|\le f=|\sigma_0|+2KB$ by expectation values. For the dilation bound use the first estimate at nine dotted with $D(r)$, which gives 0.002348 or less. For the charged angular operator use the first estimate at 0.09 dotted with $B$. The second bound will be used for differences.

For the next estimates set $u=0.09$, $D=D(s)$ and $a=A(u)$. Use the pressure matrices $T_i,L_{i\ell},G_i,B_i^{\rm em},W_i$ and magnetic matrices $M_\ell$ from the energy calculation. Define
$$
 \begin{aligned}
 M&=\|(h_\ell\|M_\ell\|)_\ell\|,\quad
 m_i=\|(h_\ell\|L_{i\ell}\|)_\ell\|,\qquad
 e_i=\max(\|\Omega^{-1} B_i^{\rm em}\Omega^{-1}\|,\|W_i\|),\\
 t_i&=\|T_i\|+u m_i+s^T|G_i|r,\qquad
 g_i=s^T|G_i|s.
 \end{aligned}
$$
Use $t,g,m,e$ without subscripts for the norms of these four vectors after multiplication by $R^{1/2}$. The strain operator then costs at most $a t$, the magnetic term $u M$, and the scalar term $\lambda\sum_k s_k r_k/\mathrm{gauss}_k$.

For a given input $(cc^\dagger,y)$ take one specified ordered eigenprojector of $H$ and, independently, the right side of the static Maxwell equation $y=-\tfrac12\nabla_y(F-\|y\|^2)$, where $F$ is the reduced energy. The latter has norm at most $M+f^TD+a(m+u e)<0.071$. Both outputs stay in the domain. This simultaneous update is a mathematical means to find stationary states. It does not replace physical time evolution.

For input distances $b=\|cc^\dagger-c'c'^\dagger\|$ and $w=\|y-y'\|$, any expectation of a fixed operator $O$ changes by at most $2\|O\|b$ by the rank-two trace norm. Consequently $|\Delta J|\le4Bb+2Dw$ and $\|R^{1/2}\Delta P\|\le4tb+2(m+ue)w$. Differentiate the scalar, angular and stress terms, or subtract them with one factor held fixed at a time. With $v_*=m+u e$ the resulting bounds for $\|\Delta H\|$ and the Maxwell output distance are respectively $L b+N w$ and $2N b+U w$, where
$$
 \begin{aligned}
 L&=4(\lambda\sum_k s_k^2/\mathrm{gauss}_k+B^T K B+t^2+a g),\\
 N&=M+f^TD+2 B^T K D+2 t v_*+a m,\\
 U&=2D^T K D+2 v_*^2+a e .
 \end{aligned}
$$
The values are 0.524343, 0.071607 and 0.017816 to upward rounding.

## Why the mass blocks matter

The full free spectrum has minimum spacing one. Within a mass block the spacing is at least two. Only the constant mass matrix couples blocks, so **differences of Hamiltonians preserve each block**. At perturbation radius 0.273 the eigenvalue intervals stay disjoint. Put $\eta=1-2(0.273)=0.454$. A normalized eigenvector labeled by one block has component in the other of norm at most $|\mu|/\eta$ by solving the other block equation. This also holds for the second input.

Expand the chosen eigenvector for the second input in the eigenbasis for the first. For a different index in the same block the denominator in the overlap identity is at least $1+\eta$. Sum the squared numerators using orthogonality. For each of the 21 opposite indices the denominator is at least $\eta$ and the numerator is bounded by $2|\mu|\|\Delta H\|/\eta$ since $\Delta H$ preserves blocks. Taking the perpendicular norm gives an eigenprojector distance bounded by
$$
 \sqrt{(1+\eta)^{-2}+21(2|\mu|/\eta^2)^2}\,\|\Delta H\|<0.689\,\|\Delta H\|
$$
for nonzero difference. The row sums of the two output bounds in the maximum metric are below 0.412. The space of rank-one orthogonal projectors times the closed radius-0.09 ball is complete. Contraction gives **one stationary solution per ordered free index**, modulo phase and rigid angle. Simplicity and reality make each stationary column real up to phase.

The [numerical solutions](../artifacts/systems/level_exchange.json) have fixed point defects below $10^{-10}$ and positive half-region contrast above 0.025 on all 42 branches. The field check includes the stationary sky, strain, Maxwell force and charged eigenvalue equation. Twenty-one negative branches fit below the current energy. The closest in energy, labeled $-6.5$, has energy about $-12.972$ and contrast 0.9693. Reaching even that branch would take another 22.29 units of mixing. A solution of these equations is **not a stability result**. The [signed-energy variation](organize_cost.md) supplies descending directions at higher branches. There is no physical selection of a negative level or a conclusion about unlimited spatial resolution.
