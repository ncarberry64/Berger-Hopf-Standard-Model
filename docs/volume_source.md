# Varying one projected particle energy

[Interpretation](BHSM_DISTRIBUTION.md) · [Calculation](../src/bhsm/systems/volume_source.py) · [Independent variations](../tests/test_systems_volume_variation.py) · [Fixed-geometry inverse test](source_inverse.md)

## What the archived boundary action implies

If an intrinsic action reads a bulk connection only by its restriction $T u=u(0)$, then $\delta H=D\,T\delta u$. Its source in the bulk is $T^* D=D\delta_0$. The metric variation gives the same concentration for its tangential stress, with the appropriate pullback and measure. A volume function cannot agree with this functional on all smooth tests. Tests supported away from the median would force it to vanish almost everywhere, and the median value would be lost. See the [stress pullback](bhsm_common_domain_stress_pullback_v10_3.md) and [earlier jump calculation](parent_launch.md).

Replacing the source therefore requires changing what the reduced state **reads**. The following is a conditional reduction. It uses the same normalized normal mode for both partners and both neutral directions. It asks how far one can get by applying the [existing intrinsic Hamiltonian](coupled.md) once to projected Dirac coefficients. The historical [kinetic projection](BHSM_AETHER_RESET_HESSIAN_MATTER_CONES_V15_93.md) motivates the inverse lengths. A full reduction of every scalar or normal operator is still missing.

## Which geometry and field enter the state

Use proper lapse $n(x)$, radial scale $B(x)$, horizontal lengths $a(x),a(x),c(x)$ and the hatted weak and hypercharge amplitudes $u=(u_3,u_Y)$, in a common temporal frame. Let $P\,dx$ be the unit probability on depths folded over the two caps. Denote its average by brackets. Project the mass, spin connection, axial inverse length and two gauge coefficients separately,

$$
 L=\langle n\rangle,\quad X=\langle nc/a^2\rangle,\quad
 Y=\langle n/c\rangle,\quad U_i=\langle n u_i/c\rangle .
$$

If each of these coefficients must have the [axial intrinsic form](round_stress.md), their positive solution is

$$
 A_*=\frac L{\sqrt{XY}},\qquad C_*=\frac L Y,\qquad q_i=\frac{U_i}{Y}.
$$

Indeed the spatial coefficient in the Dirac equation is $X/2+Y+(U_3+3U_Y)/4$. One eigenvalue alone does not determine five moments. Matching the separate operator coefficients and using the same resulting metric for the scalar are assumptions. This prescription also fixes how the potential difference enters the scalar gradient. It uses the square of the projected difference. Averaging the local square would require additional moments and would define another reduced action. Radial spin energy, normal-mode mixing and changes of the projected basis are outside this test.

## Current and stress from the same variation

Write $H=L E(A_*,C_*,q)$ at fixed canonical state. Use the [saved matter routine](../src/bhsm/systems/coupled.py) to get $P_t=-\tfrac12\partial_{\log A_*}E$, $P_l=-\partial_{\log C_*}E$ and $D_i=\partial_{q_i}E$. Define local terms with $\mathcal X=nc/a^2,\mathcal Y=n/c$,

$$
 e_0=n(E-2P_t-P_l),\quad e_t=L P_t\mathcal X/X,\quad
 e_l=L[P_t+P_l+D\cdot(u-q)]\mathcal Y/Y,\qquad \xi=e_0+e_t+e_l.
$$

Then $\langle\xi\rangle=H$. Differentiating all five moments gives the following densities per $dx$, summed over the reflected pair.

| Variation | Coefficient in $\delta H$ |
|---|---|
| $\delta\log n$ | $P\xi$ |
| $\delta\log a$ | $-2P e_t$ |
| $\delta\log c$ | $-P(e_l-e_t)$ |
| $\delta u_i$ | $P L(\mathcal Y/Y)D_i$ |
| $\delta\log m$ for unnormalized probability $m$ | $P(\xi-H)$ |

The gauge force in the Hamilton equation has the opposite sign. The $-H$ in the last row is forced by unit normalization. The integrated coefficients recover $H,-2LP_t,-LP_l,LD_i,0$. At each depth the sum of the two intrinsic gauge derivatives is $-J_Q/C_*$ before multiplication by the common factor. The difference includes the shared mass background. No term adds a second electric charge.

For $m=B\,w(\eta)\Lambda^{2d}$ the radial pressure is $p_x=P(H-\xi)$. The direct material derivative is $-p_x\,\partial_\eta\log w$ and the derivative through the carrier is $16d\,\sigma p_x/\Lambda$. The bare case has $d=0$ and $w=\sin^2\eta$. The [transported case](carried_wall.md) has $d=1$ with the same $w$. In the [oriented comparison](normal_domain.md), $d=1$ and $w=\sin^2\eta\cos^2\eta$ tests continued transport on material labels. The latter extension beyond the identity geometry is explicit. The [material adjoint](material_reaction.md) includes the remaining nonlocal variation of $\sigma$.

A radial relabeling checks these signs. With $p_t=P e_t,\ p_l=P(e_l-e_t)$, force derivatives $j_i$, logarithmic lapse coefficient $\epsilon$, and direct material and carrier derivatives $h_\eta,h_\sigma$,

$$
 p_x'-p_x(\log B)'+\epsilon(\log n)'-2p_t(\log a)'-p_l(\log c)'
 + j\cdot u'+h_\eta\eta'+h_\sigma\sigma'=0 .
$$

This is a chain rule identity. Balancing the field equations also requires the material and metric terms that receive those forces. The implementation checks angular derivatives, radial normalization, lapse and material variation independently on an asymmetric test with nonunit lapse.

## Inverting a specified family of parent metrics

On the [exponential lift](retarded_caps.md), $f=\cos^2 x$, $a=R\cos x\,e^{-sf/3}$ and $c=R\cos x\,e^{2sf/3}$. The lapse is one, $B=R$, $\eta=\pi/4-x/2$. Put $G_j(z)=\langle\sec x\, f^j e^{zf}\rangle$. Then

$$
 \log(C_*/A_*)=\tfrac12\log[G_0(4s/3)/G_0(-2s/3)],\qquad
 R=C_*G_0(-2s/3).
$$

The derivative of the first right-hand side is the sum of $2/3$ and $1/3$ times the corresponding positive means of $f$, so the inverse is unique in the tested chart. For a regular lowest trial connection $u_i=\alpha_i f$, $\alpha_i=q_iG_0(-2s/3)/G_1(-2s/3)$. More general fields sharing that one average are not identified. The inverse is checked by direct quadrature on the two archived **intrinsic** endpoint readings. It reproduces their matter energies and variations. It does not turn the reconstructed test fields into a solution of the old parent history. The normalization change is measured in the parent geometry and does not retune the family weights or the coupling.

## Why the old outgoing wave cannot be reused

On the old interval the wave vanishes beyond the front $x=\ell$ and $u_i(\ell)=0$. Let $E_N$ be the saved total radial gradient energy. If $Z_i\ge Z_{\min}$ on the cone, then

$$
 |u_i(x)|\le\sqrt{2R E_N/Z_{\min}}\,\sqrt{\ell-x},\qquad
 |q_i|\le\max_{[0,\ell]}(P\mathcal Y/Y)\sqrt{2R E_N/Z_{\min}}\frac{2\ell^{3/2}}3 .
$$

The code uses the minimum of the monotone round factors at the front and bounds shape factors by exponentials of $|s|$. The probability bound $2/(\pi-2)$ before multiplication also exceeds $4/\pi$ for the oriented profile. We divide by the appropriate squared norm and allow an additional factor of two on the amplitude. The recorded ceilings use the saved short-interval numerical energy and front, not a certified continuum error enclosure. They exclude reuse by a large margin without interpolating sparse samples or repeating the old evolution.
