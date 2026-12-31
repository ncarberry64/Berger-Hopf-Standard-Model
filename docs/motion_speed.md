# How much motion must remain if the lowest positive level holds?

[Study](BHSM_MOVING_LEVELS.md) · [Prior continuation](BHSM_LEVEL_EXCHANGE.md) · [Moving bound](../src/bhsm/systems/motion_speed.py) · [Checks](../tests/test_systems_motion_speed.py)

**Keeping enough weight on +6.5 to protect the charge also forces continued motion and a nonzero mean differential.** This statement concerns the full moving equations at the saved resolution. Whether the dynamics keeps that weight indefinitely is an independent question.

Use the [trip 432](../artifacts/systems/level_exchange_history.json) model with the same winding, reflected partner, inventories, raw stress, incoming history and no external work. Work on the [connected energy component](exchange_budget.md) of a global continuation under the assumptions of the [sliding loss theorem](exchange_limit.md). The finite matrices below are checked numerically without interval arithmetic.

Let $c$ be the normalized column in the 42 free modes, $i$ the index with energy +6.5 and $g=|c_i|^2$. Use $q$ for the weight at **negative free energy**, irrespective of electric charge. Write $[\,]$ for the time average over a window of length $H$. Two different persistence conditions are useful.

* If the long-window lower limit of $[g]$ is at least 0.625, the charge contrast has a positive mean by the [overlap bound](recurrence_levels.md#a-sign-test-valid-in-the-full-retained-space). Its proof works on the time-averaged density matrix by Cauchy–Schwarz on both halves. The first two spatial components of the mean differential after removing the uniform rotation contribution have combined norm at least $4.65\times10^{-6}$ in the limit inferior.
* If $g\ge0.625$ **at each time** on the tail, charge stays separated there. The coherences between +6.5 and the negative levels have a persistent sense of rotation. More than a quarter of their mean squared magnitude must remain as variation of their real parts, even if mixing tends to zero. A similar bound holds for their imaginary parts. This does not require a prescribed wave, frequency, or nonzero population transfer at all times.

## Budget for a moving generator

Write $i\dot c=(E+V)c$ with $E$ the free diagonal, $V$ the full interaction and $F=2c^\dagger E c$. Let $\mathcal H\le9.317$ be the remaining live energy. Use $u$ for the Maxwell radius from the energy study. Put $x^2=\sum_{j=1}^2 w_j^T A^{-1}w_j$ for the two angular fields and $y^2=d^TR^{-1}d$ for strain. The [environmental squares](preparation_dynamics.md) give at least $x^2/2$ in angular energy and at least $y^2/2+d^TP$ for the tensor contribution, with full pressure $P$. Since $u<9$, the pressure bound gives $\|R^{1/2}P\|\le0.47+0.345u$. Therefore
$$
 \begin{aligned}
 \mathcal H-F&\ge -0.001+u^2-0.136u+x^2/2+y^2/2-(0.47+0.345u)y\\
 &\ge -0.42+0.6u^2+0.5x^2+0.25y^2 .
 \end{aligned}
$$
The second inequality follows by completing squares in $y$ then $u$. It allows moving rays and material, with no assumption that they minimize their energy.

Use the [same vertex bounds](exchange_steady.md#bounds-for-the-stationary-map) at $u=9$ for the coefficients of strain and angular motion. Set $W_j=\sqrt{2A_j}/\sqrt{2Z}$, so $(w_1-w_2)_j/\sqrt{2Z}=W_j b_j$ with $\|b\|\le x$. The angular term costs at most $x\|W B\|$ with diagonal $W$ and the vector $B$ of angular operator bounds. The strain term costs at most $y\|R^{1/2}t\|$ with the vector of stress operator bounds. The numerical caps in operator norm give
$$
 \|V\|\le0.0051+0.068u+0.312x+0.241y
 \le 0.0051+0.66\sqrt{\mathcal H-F+0.42}.
$$

## Rotation and a lower bound on actual changes

Take the off-diagonal row $X_j=c_i\bar c_j$ over all negative energies. Its norm is $\rho=\sqrt{gq}$. The projector equation gives
$$
 i\dot X=\Lambda X+D,\qquad \Lambda_j=6.5-E_j\ge13,\qquad
 D_j=[V,cc^\dagger]_{ij}.
$$
The Euclidean row norm obeys $\|D\|\le\|V\|$. In fact the full commutator has operator norm $\|(1-cc^\dagger)Vc\|$. Likewise $\|\dot X\|$ is bounded above by the speed of the column after removing common phase.

The [signed energy bound](exchange_budget.md) gives $q\ge(13-\mathcal H-0.111)/66>0.054$. If $g\ge0.625$, then $q\le0.375$ and $F\ge13-66q$. This implies
$$
 \frac{\|D\|}{\rho}
 \le\frac{0.0051}{\sqrt{0.625(0.054)}}
    +0.66\sqrt{\frac{66-3.263/0.375}{0.625}}<6.4 .
$$
Thus the weighted rotation $-\operatorname{Im}(X^\dagger\dot X)/\rho^2$ exceeds $13-6.4=6.6$ and the common-phase-removed speed exceeds 1.21. At the saved restart, using the actual $F$, $\rho$ and row-weighted gap 16.029 sharpens these two lower estimates to 14.35 and 4.74. Rotation here is a property of the level products and is invariant under common phase. Identifying it with a measured spin would require another argument.

For the fluctuation result write $X-[X]=A_1+i A_2$, $V_j=[\|A_j\|^2]$, $s=[\rho^2]$, $b=\|[X]\|^2$ and $k=6.4/13$. The mean equation implies $\|[D]\|^2\ge13^2 b-O(1/H)$, so $b\le k^2s+O(1/H)$. Integrate the derivative of $A_1^T\Lambda^{-1}A_2$. The free part contributes $V_2-V_1$ and the driving terms involve only $D-[D]$ after averaging. By Cauchy–Schwarz,
$$
 V_1+V_2=s-b,\qquad
 |V_2-V_1|\le \sqrt{(s-b)(k^2s-b+O(1/H))}+O(1/H).
$$
In every subsequential limit, $(s-b)-\sqrt{(s-b)(k^2s-b)}\ge(1-k)s$ by rationalizing the difference. Thus $\liminf V_j/s\ge(1-k)/2>0.2538$ for each quadrature. Several products can still cancel in a measured pressure or angular channel.

## A moving inequality for the mean differential

A fixed test of the equations links $g$ to the angular source $J$. Define $M=L_1-L_2$ from the [mean response law](organize_flow.md#a-mean-response-with-no-assumption-of-capture). Put $h=(0.05427/M_{11},0.03536/M_{22},0,\ldots)^T$, $z=M^T h$, $a=0.00822$. Take the real skew matrix $K$ in the [calculation](../src/bhsm/systems/motion_speed.py) and set $B=c^\dagger i aKc$. Its two bands per block were found by searching for a strong lower matrix bound, then rounded and checked directly. These coefficients are only test weights. None enters the dynamics.

Since $\dot B=a\langle[K,E+V]\rangle_c$, add this derivative to $z^TJ-g$ and add $a\mathcal H$ to control the field terms. Write $\langle O\rangle_c=c^\dagger O c$ and $P_i$ for the +6.5 projector. The terms independent of the fields, apart from the scalar constraint, have matrix
$$
 N=2z^TS-P_i+a\big(2E+[K,E+V_{\rm mass}]\big).
$$
Here $S$ denotes the angular vertex array. Expand the other terms using the [seven interactions](exchange_price.md). Use coordinates $b$, $R^{-1/2}d$, and $\Omega p/\sqrt\lambda$, with norms bounded by $x,y,u$. For the terms linear in these coordinates let $T_j$ be their matrix coefficients. They are respectively $a W_j[K,S_j]$, $a\sqrt{R_{jj}}[K,T_j^{\rm matter}]$ and the sum of the Maxwell angular-source vertex contracted with $z$ and $a\sqrt\lambda [K,M_j^{\rm mag}]/\Omega_j$. In the last coefficient the angular-source vertex is $2\sqrt\lambda\sum_{l,k}z_l C_{lkj} V_k/\Omega_j$ in the earlier scalar notation.

The remaining commutators involve the electric constraint, scalar stress, angular cross term and magnetic stress. Bound each as in the generator estimate, replacing every scalar or mixed vertex by its commutator with $K$. Their sum in absolute value is below $a(0.10+0.002y+0.04xu+0.04yu)$. Completing squares again leaves at least $a(0.40x^2+0.19y^2+0.45u^2-0.53)$ from the energy bound and these remainders. Each linear term plus its quadratic cost is bounded below by $-\langle T_j^2\rangle_c/(4a\beta_j)$, with $\beta_j=0.40,0.19,0.45$ in the respective groups. This follows by completing the square and using $\langle T_j\rangle_c^2\le\langle T_j^2\rangle_c$.

The minimum eigenvalue of $N-\sum_j T_j^2/(4a\beta_j)$ exceeds $-0.46185$. Consequently
$$
 z^TJ+\dot B\ge g-0.46185-a(9.317+0.53)>g-0.543 .
$$
The endpoint correction $|\Delta B|/H$ is at most $0.762/H$. Define the nonuniform geometric contribution $\mathcal G=(w_1+w_2-L_1 B_0)/\sqrt Z$, with the inventory offset removed. The mean response law gives
$$
 \sqrt{2}Z\,h^T[\mathcal G]=z^T[J]+O(H^{-1})
 \ge [g]-0.543-O(H^{-1}).
$$
The earlier energy bound ensures bounded surroundings as required by the law. Since $\sqrt{2}Z\|h\|<17600$, a limiting mean share above 54.3% already suffices for a nonzero mean in these two spatial components. A mean share of 62.5% gives the stated joint guarantee. One-flight endpoint readings alone cannot establish either long-run hypothesis.
