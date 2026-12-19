# One local magnetic response across the charged family

[Return to the knot response study](BHSM_KNOT_RESPONSE.md) · [Calculation](../src/bhsm/systems/family_magnetic.py) · [Tests](../tests/test_systems_family_magnetic.py)

**Conditional result.** Electron and muon loops give the missing magnetic response of the tau in the local lepton model. With one normalized photon, the three dimensionless responses separate two changes of mass ratio and one simultaneous change of charge. At fixed charge they obey a weighted cancellation. Their common mass scale stays invisible. An independent transverse current can break the cancellation or imitate those changes.

## What was already fixed

Use the [electron study's three retained slots](../artifacts/systems/electron.json) and [Operation Muon's December 15 projection](../artifacts/systems/operation_muon_family_pauli_20261215.json). Retain its tree log ratios $t=\log(m_\mu/m_e)$ and $u=\log(m_\mu/m_\tau)$, universal term $U_2$, electron and muon coefficients, muon derivatives and Rb2020 calibration $z=\alpha(0)/\pi$. No comparison row enters. The canonical local lepton vacuum, one photon with the required residue, slot selection, frozen shape and use of tree ratios as mass arguments are assumptions.

Use the [existing lepton integral and positivity proof](lepton_response.md). Here the argument of $I$ is a **log** ratio $\ell$, so $D(\ell)=I'(\ell)$.

$$
 P(k)=2\int_0^1 v(1-v)\log(1+kv(1-v))\,dv,\qquad
 I(\ell)=\int_0^1(1-w)P\left(\frac{e^{2\ell}w^2}{1-w}\right)\,dw .
$$

The equal-family contribution is already in $U_2$. Thus $C_\tau=U_2+I(t-u)+I(-u)$, $C_\mu=U_2+I(t)+I(u)$ and $C_e=U_2+I(-t)+I(u-t)$. Here $C_i$ denotes the second coefficient. The local two-loop truncation is $a_i=z/2+z^2C_i$.

| External family | $C_i$ | $a_i$ through two loops | $\partial_X C_i$ | $\partial_Y C_i$ |
|---|---:|---:|---:|---:|
| Tau | 2.04395357284 | 0.00117243786345 | 41.20556996 | 3.22994788 |
| Muon | 0.758461579404 | 0.00116550200392 | 20.59748132 | 2.57522012 |
| Electron | −0.328478419444 | 0.00115963742974 | −0.00007003750 | −0.00000874143 |

The new tau terms from the electron and muon are $2.01321944698$ and $0.359213091438$. Their log derivatives are $0.332604656039$ and $0.236505971682$. These dimensionless numbers omit higher loops, other sectors, finite-state matching and any additional transverse vertex. There is no empirical comparison or total error estimate here.

## Vary the whole environment at once

Let $X,Y$ denote the [two common costs](BHSM_SHARED_RESPONSE.md) multiplying $k(k+2)$ and $(k-2j)^2$. Their historical values are $1/(4\pi)$ and $(s^2-1)/(4\pi)$ for shape $s$. In this diagnostic allow both to vary. If a changing field also changes the normalization of the photon coupling, carry $\delta\log\alpha$ through the same derivative. This tests what the outputs can separate. It does not assert three independent physical controls.

Write $(p,q,r,s',h,j)=(D(t-u),D(-u),D(t),D(u),D(-t),D(u-t))$. In tau, muon, electron order,

$$
 G=\frac{\partial C}{\partial(t,u)}
 =\begin{pmatrix} p&-p-q\\ r&s'\\-h-j&j\end{pmatrix},\quad
 T=\frac{\partial(t,u)}{\partial(X,Y)}
 =\begin{pmatrix}64&8\\-35&-1\end{pmatrix},\quad
 \delta a_i=b_i\,\delta\log\alpha+z^2(GT\,\delta(X,Y))_i,\quad
 b_i=z/2+2z^2C_i.
$$

The two columns of $G$ have cross product

$$
 n=\big(rj+s'(h+j),\ h(p+q)+jq,\ ps'+r(p+q)\big).
$$

All entries are strictly positive. Their sum $N=0.183262759136$ is the determinant of the two contrasts $(C_\tau-C_e,C_\mu-C_e)$ in $(t,u)$. In $(X,Y)$ it becomes $216N=39.5847559734$. Thus the contrasts resolve both directions at fixed charge. With $W=n/N$ evaluated at the reference state,

$$
 W\simeq(7.84477\,10^{-9},3.38459\,10^{-6},0.999996607566),\qquad
 W\cdot\delta a=(W\cdot b)\,\delta\log\alpha,\qquad
 W\cdot b\simeq0.00115786516752 .
$$

This gives a fixed-charge consistency test and, when charge moves, a local inverse. Subtract $b\,\delta\log\alpha$ first, divide by $z^2$ and solve the two contrasts. The determinant of the full Jacobian in $(\log\alpha,X,Y)$ is $216 z^4 N(W\cdot b)>0$. The cancellation is a differential identity. The weights must be evaluated anew along a changing history.

**A finite check.** On $0<z<-1/(4U_2)$ every $a_i$ increases with $z$ at fixed mass ratios because $C_i>U_2$. Compare two spectra at different charges. Choose the family with largest log mass change from the smaller to the larger charge. Its two log ratios cannot decrease, so its coefficient cannot decrease. Its $a_i$ strictly increases. Thus identical triples require identical charge. The existing [fixed-charge injectivity result](lepton_response.md) then fixes both ratios up to common scale. This argument concerns the algebraic truncation and gives no perturbative accuracy far from the saved calibration.

Even without a charge value one contrast ratio survives in the truncation,

$$
 \mathcal R=\frac{a_\tau-a_e}{a_\mu-a_e}
 =\frac{C_\tau-C_e}{C_\mu-C_e}
 \simeq 2.18267061181,\qquad
 \nabla_{X,Y}\mathcal R\simeq(-3.45192010,-2.19967959).
$$

The derivative refers to the ratio on the left. With $X$ fixed it tests the change in $Y$ that escapes the earlier mass invariant $-t-8u-54/\pi$. One ratio alone cannot identify two independent costs.

## Where a field measurement enters

In the Operation Muon weak, uniform, transverse probe with zero electric field, write $S_i=\partial_B(f_s-f_c)$ and $O_i=\gamma_i\partial_B f_c$ on a coherent branch. In natural units $O_i=e/(2\pi m_i)$ and $S_i=O_i a_i$ in the positive frequency convention. A separate change of environment therefore obeys

$$
 \delta a_i=(\delta S_i-a_i\delta O_i)/O_i,\qquad
 \delta\log O_i=\tfrac12\delta\log\alpha-\delta\log m_i .
$$

The orbit subtraction must follow the moving mass and charge. The common mass scale would require separate calibrated orbital information. If the only changing control is $B$ itself, a smooth change of $O_i a_i$ multiplying $B$ enters beyond the linear splitting at $B=0$. A mixed derivative with a second control can probe the change of slope.

An independent transverse contribution $\delta v_i$ adds directly to $\delta a_i$ in this basis. It can mimic the charge projection, hide a mass change or obey the weighted cancellation accidentally. A physical interpretation needs the same formed states, kinetic residues, soft limit, current contacts and uncertainty for all three branches, including any spin-dependent loss. No knot geometry or law mapping materials to these coefficients has been selected.

## Numerical checks

Only the two new tau loops are integrated. For $k>0$, $v_*=\sqrt{1+4/k}$ and $L=2\operatorname{asinh}(\sqrt k/2)$, direct integration in $v$ gives

$$
 P=4/(3k)-5/9+(1-2/k)v_*L/3,\qquad
 2kP'=2/3-4/k+8L/(k^2v_*).
$$

The calculation uses 64 decimal digits. Each dyadic interval $[2^{-i},2^{1-i}]$, $i=2,\ldots,36$, is halved and integrated with 28 Gauss points per half, together with its reflection. Let $\delta=2^{-36}$ and $R$ be the largest squared tau ratio. The lower tail is at most $2R\delta^3/45$ by $P\le k/15$ and $2kP'\le 2k/15$. At the upper end $y=1-w<\delta$, set $b_*=\log(1+R/(4\delta))$. Use $P\le (b_*+\log(\delta/y))/3$ and $2kP'\le 2/3$. The upper error per integral is bounded by $\delta^2\max(1/3,b_*/6+1/12)$.

For each panel the halfwidth is at most one fifth of its center's distance $c$ to the nearer endpoint of $[0,1]$. In the disk of radius $c/2$, $|\arg k|\le 3\arcsin(1/2)=\pi/2$ and $|k|\le9R/(2\delta)$. Both weighted integrands are analytic there with magnitude bounded by

$$
 M=\max\left(1,\frac{\log(1+9R/(8\delta))+\pi/2}{2}\right).
$$

This follows from $|1-w|\le3/2$ and $|x/(1+x)|\le1$ for $\Re x\ge0$. Taylor truncation at degree 55, exactness on that polynomial and positive Gauss weights give total central error at most $2M(2/5)^{56}/(1-2/5)$. Including the tails gives less than $5.14\times10^{-21}$ per integral and $1.03\times10^{-20}$ for the two new contributions to $C_\tau$ **in exact arithmetic**.

The maximum observed discrepancy for both new values and slopes against the independently differentiated [Aoyama et al. Eq. 6.10](https://arxiv.org/html/2006.04822v2#S6.SS3.SSS1) is below $1.42\times10^{-21}$ before display rounding. The same closed form supplies the missing electron derivatives. Separate tests integrate the original two parameters adaptively and perturb all three controls together. The analytic quadrature bounds exclude roundoff, printed precision, archived input errors and physical uncertainties.
