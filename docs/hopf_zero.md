# The least magnetic energy compatible with spatial rest

[Overview](BHSM_ELECTRON.md) · [Calculation](../src/bhsm/systems/hopf_zero.py) · [Independent checks](../tests/test_systems_hopf_zero.py) · [Free field](surface_minimum.md) · [Parent comparison](electron_equilibrium.md)

**What would “minimum” mean for a massive charged particle?** Test one precise criterion. Hold the common scalar fixed, use the round three-dimensional slice of radius $R$, and require a nonzero charged spinor with zero **spatial** Dirac eigenvalue. Then a massive positive state has energy $m$, since $(mX+D_A Z)^2=m^2+D_A^2$ with anticommuting Pauli matrices on the two legs. This criterion assumes the charge representation, spinor and scalar. A freely evolving curved-space particle need not satisfy it. It says nothing about a vanishing physical mass.

## Solve first for the field seen by the state

Choose the [round frame](round_stress.md) with unit-radius $d\omega^3=2\omega^1\wedge\omega^2$. Each form has length $1/R$. Use a signed connection $A=t\omega^3$, absorbing the coupling, as in the common neutral direction $w=b=t$. Thus

$$
 |B|=2|t|/R^2,\qquad U_B=4\pi^2 Z t^2/R,\qquad
 \frac1{4\pi^2}\int A\wedge dA=t^2 .
$$

Here $Z$ multiplying the field energy is a positive stiffness, distinct from the Pauli matrix above. The normalized Hopf connection $\omega^3$ has linking integral one. Scaling the potential changes electromagnetic helicity continuously without changing the linked curves. Fixing the curves alone cannot select the required strength.

The [angular block convention](BHSM_EXACT_BERGER_DIRAC_CAP_OBSTRUCTION_V14_59.md) gives $R D_t=3/2+2\boldsymbol\sigma\cdot J+t\sigma_3$ on spin $j=n/2$, with spectator multiplicity $n+1$. Reversing the charge convention sends $t$ to $-t$. The unpaired highest up and lowest down weights have eigenvalues $n+3/2\pm t$. Pair the other up weight $k-j$ with the down weight $k+1-j$, $0\le k<n$. The diagonal difference is $2(2k-n+1+t)$ and the off-diagonal element is $2\sqrt{(n-k)(k+1)}$. The eigenvalues are

$$
 \tfrac12\pm\sqrt{(2k-n+1+t)^2+4(n-k)(k+1)} .
$$

The radicand is at least $4n$ for $n\ge1$. Only the unpaired edges can vanish. This proves the entire sequence without a cutoff. The tests build the full matrices independently. For the broader family of Hopf magnetic backgrounds and stereographic transport see [Erdős and Solovej, Theorems 35 and 39](https://arxiv.org/pdf/math-ph/0001036).

| $\lvert t\rvert$ | Dimension per spatial charged spinor | $R U_B/(Z\pi^2)$ |
|---:|---:|---:|
| 1 | 0 | 4 |
| 3/2 | 1 | 9 |
| 5/2 | 2 | 25 |
| 7/2 | 3 | 49 |
| 9/2 | 4 | 81 |

At a chosen first crossing and field direction a normalized spinor is unique up to phase. Rotation changes the field direction. The two signs reverse the aligned polarization. The crossings occur at different fields, and all states at one crossing share its spatial eigenvalue. The table counts neither massive four-spinor components nor internal family copies.

## A global result with an explicit external assumption

[Wang and Zhang, *The sharp curl-Sobolev inequality*, Theorem 1.6, preprint v3](https://arxiv.org/abs/2607.23827v3) give a sharp lower bound for a magnetic field admitting such a spinor on the round unit sphere. Using their theorem as an input for smooth potentials gives $\|B\|_{3/2}\ge3(2\pi^2)^{2/3}$. The norm is invariant under the constant radius rescaling. With $V=2\pi^2 R^3$, Hölder gives

$$
 U_{\rm EM} \ \ge\ \frac Z2 V^{-1/3}\|B\|_{3/2}^2
 \ \ge\ \frac{9\pi^2 Z}{R}.
$$

Equality is attained by the first Hopf crossing with zero electric field. Hölder also requires constant magnetic magnitude. The preprint supplies the global step beyond the Hopf family. Our code verifies normalization and attainment, without independently proving the preprint. The result concerns the spatial magnetic problem. It supplies neither the current to maintain a static field nor a bound for an arbitrary geometry with material response.

For a preassigned population and constant scalar, adding its rest energy to this constrained minimum picks the least mass among the allowed representations. All three [retained lepton labels](electron_families.md) have the same electromagnetic threshold. The electron wins only because its mass is already the smallest. The threshold would still be there for a universe containing only a muon.

## Reverse the calculation and ask for the actual source

For the stored [relative occupation](coupled.md), the positive leg and subtraction of its negative partner give twice the positive energy. This neutral comparison has one negative particle charge with an opposite reference deficit. Both current contributions have the same sign. For $|t|\le3/2$ the least spatial magnitude over **all** angular blocks is $(3/2-|t|)/R$. Indeed the free gap is $3/(2R)$ and the perturbation norm is $|t|/R$. An edge attains this bound. Take $t\le0$ and $N$ identical swaps. The total dimensionless energy and its stationary condition are

$$
 R H=2N\sqrt{(mR)^2+(3/2+t)^2}+4\pi^2 Zt^2,\qquad
 8\pi^2 Zt+2N\frac{3/2+t}{\sqrt{(mR)^2+(3/2+t)^2}}=0 .
$$

For $m>0$ the second derivative is strictly positive, and the first derivative changes sign between $-3/2$ and zero. Beyond the first crossing the field costs at least $9\pi^2 Z$ and the matter costs at least $2NmR$. Thus the interior minimum is global within this one-connection comparison, up to reversal. The minimum increases strictly with mass by evaluating the lower mass at the heavier minimizer.

| Given family, one swap | Minimizing $t$ | $R H$ |
|---|---:|---:|
| Tau | −0.00111903 | 4.24184941 |
| Muon | −0.00158029 | 3.00383109 |
| Electron | −0.00158314 | 2.99841699 |

These dimensionless controls have $Z=6+10=16$ from the [previous local comparison](../src/bhsm/systems/coupled.py). The electron gives about **0.10554%** of the connection needed for a spatial zero. More decisively, at that zero the two massive chiralities balance, the electromagnetic velocity expectation vanishes and the holding current would have to have magnitude $12\pi^2 Z$. No finite $N$ cures that mismatch with positive $Z,m$. The sign and vanishing statements survive a change in stiffness. A massless Weyl state or an added environmental current requires another source calculation. The parent fields have different kinetics and are evaluated separately.

## Can a field gradient define the local boundary?

On the round slice the first mode has constant magnetic magnitude. Its direction twists, but there is no location picked by a gradient of its energy density. As a second test, pull the mode through a stereographic chart with length $L$ and now give the chart its **flat** metric. Write $r=|\mathbf x|$ and $\Omega=2L/(L^2+r^2)$. The unit round metric pulls back to $\Omega^2 d\mathbf x^2$. In flat space the normalized zero spinor has $|\psi|^2=\Omega^2/(4\pi^2 L)$ and $|B|=3\Omega^2$. At $L=1$, in a compatible sign convention,

$$
 \psi=\frac{(1+iz,-y+ix)^T}{\pi(1+r^2)^{3/2}},\qquad
 A=\frac{3(2(xz-y),2(yz+x),1-x^2-y^2+z^2)}{(1+r^2)^2}.
$$

The [Cartesian test](../tests/test_systems_hopf_zero.py) differentiates this spinor and potential directly. The largest radial change of $|B|$ occurs at $L/\sqrt5$ and that of $|B|^2$ at $L/3$. A differential can therefore be measured in several ways. The integrated magnetic energy is $9\pi^2 Z/L$, strictly decreasing as the field spreads. Maxwell also requires $\nabla\times B=2\Omega B+\nabla\log\Omega\times B$, with a transverse component away from the axis. The aligned Weyl bilinear alone misses it. This is a candidate field profile with a free scale. The geometry, localization and balancing currents of a particle would have to explain that scale together.
