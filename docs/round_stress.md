# Can one circulating current preserve a round geometry?

**If the initially unexcited spatial gauge field responds to a net polarized current, an exactly round solution needs compensating directional stress.** This test allows any finite number of positively normalized radial coordinates in the specified spatial sector. It also identifies a second neutral current that a purely electromagnetic calculation can miss.

[Exact calculation](../src/bhsm/systems/round_stress.py) · [Independent checks](../tests/test_systems_round_stress.py) · [Axisymmetric gravity](axis_gravity.md) · [Saved photon diagnostic](../artifacts/action_extension/BHSM_AE3_C2_PHOTON_SYMBOL_AUDIT.json)

## Keep the same spinor and spatial direction

Use proper time and a spatial metric $A^2(\omega_1^2+\omega_2^2)+C^2\omega_3^2$ with $d\omega_3=2\omega_1\wedge\omega_2$ and cyclic permutations. Here $V=2\pi^2 A^2 C$ and $R=(A^2C)^{1/3}$. This is a conditional variation of the **spatial** metric. No squashing ratio or scale is imported from the internal families. A physical deformation of the round parent still needs an allowed [enclosure attachment](parent_enclosure.md).

On the invariant spinor doublet the [homogeneous Dirac block](BHSM_EXACT_BERGER_DIRAC_CAP_OBSTRUCTION_V14_59.md) gives

$$
p=\frac{C}{2A^2}+\frac1C,\qquad
\operatorname{curl}(C\omega_3)=\frac{2C}{A^2}(C\omega_3).
$$

Indeed, in the orthonormal invariant frame $\nabla_i^{(3)}\chi=i d_i\sigma_i\chi$ with $d_1=d_2=C/(2A^2)$ and $d_3=1/C-C/(2A^2)$. Their sum is $p$. The tests compute these derivatives from the frame brackets. The doublet continues the positive round $n=0$ modes. Its ordering among all eigenvalues at arbitrary squashing is unnecessary.

Fix spin up along the axis. The neutral connections are $w\omega_3$ and $b\omega_3$ in the [hatted connection convention](../theory/ae31_c2_neutral_connection_hessian.md). Write $d=(w+3b)/4$ and $u=(w-b)/4$. With the [same Pauli convention](slice_current.md), $T_3=(Z-I)/4$, $Y=-(3I+Z)/4$ and the Hamiltonian shift is $-Z(wT_3+bY)/C$. Thus

$$
H=H_{\rm mass}+(p+d/C)Z-(u/C)I .
$$

The identity term drops from the equation for a projector and from the matched occupation difference. It remains in the phase of a single spinor. The axial Pauli matrix is diagonal on this spinor. Neither this coupling nor a homogeneous neutral scalar excites the opposite spin or a higher spatial harmonic within the truncation.

Write $S=\sum_f z_f$ for the positive legs of the [complementary pairs](paired_source.md) on this spinor. The spatial currents integrated against the unit axial vector are $J_3=-S/2$, $J_Y=-3S/2$, and $J_Q=-2S$. They follow from the saved weak and hypercharge contractions, or from minus the derivatives of $E_{\rm int}=2Sd/C$ with respect to the physical connection components. The electric charge difference vanishes. For the opposite spin orientation the sign of the spatial coupling and current reverses.

The longitudinal mechanical momentum also matters. In the symmetric [Dirac stress](slice_stress.md), the spatial derivative contributes $(d_3+d/C-uz/C)/2$ per unit occupation and the time derivative contributes $(p+d/C-uz/C)/2$. Since $d_3+p=2/C$, the net coefficient per unit occupation is $(1+d-uz)/C$. Complementary subtraction leaves $-2uS/C$. If the neutral Higgs angular momentum in the [common scalar convention](shared_higgs.md) is $L_H$, its covariant derivative adds $-2uL_H/C$. The total vanishes when $S+L_H=0$, the homogeneous weak Gauss condition in this sector. Collinear electric and magnetic fields have zero Poynting flux. This check assumes no other momentum source.

## Compute the missing stress

Let $P_\perp$ be the **integrated** stress along either transverse axis and $P_\parallel$ the axial one. Divide by volume before using them as densities. The Dirac contribution at fixed occupation is

$$
 P_\perp=S\,C/A^2,\qquad
 P_\parallel=2S(1+d)/C-S\,C/A^2.
$$

This follows by varying the lengths in $2S(p+d/C)$ while holding the canonical data fixed. Equivalently, evaluate the directional Dirac bilinears. At $A=C=R$ their difference is $E_{\rm int}$, even though the free stress was isotropic.

For the field test let $a$ be any finite real vector of spatial amplitudes in this one polarization. Write $w=\ell_3^T a$, $b=\ell_Y^T a$, $c=(\ell_3+3\ell_Y)/4$, so $d=c^T a$. Assume a regular canonical form with energy

$$
T+U_++U_-+E_{\rm int},\qquad
T=\tfrac12\pi^T K^{-1}\pi,\quad
K=\frac{V}{C^2}K_0(R),\quad
E_{\rm int}=\frac{2S}{C}c^T a .
$$

Here $\pi=K\dot a$, $K_0$ is positive definite, $U_+$ is nonnegative magnetic energy proportional to $V/A^4$, and $U_-$ collects quadratic gradients proportional to $V/C^2$. Both potentials are homogeneous quadratic in $a$ and may have time-dependent coefficients. For example, the neutral Higgs spatial gradient costs $V|H^0|^2(w-b)^2/(4C^2)$. All trace maps and remaining factors are fixed under a volume-preserving shape variation. The field test assumes these weights. An independent shape dependence of the interface or of any kinetic or trace operator contributes its own stress.

At fixed $R$ vary $A=R e^{-\xi/2}$ and $C=R e^\xi$. The negative shape derivative of the energy at fixed momenta gives the stress difference. At the round point, if the remaining sectors are isotropic,

$$
\Delta P=P_\parallel-P_\perp=-2T-2U_++2U_-+E_{\rm int}.
$$

Hamilton's equations give a second identity including all radial mixing,

$$
\frac{d}{dt}(a^T\pi)=2T-2U_+-2U_--E_{\rm int},
\qquad
\Delta P=-\frac{d}{dt}(a^T\pi)-4U_+ .
$$

**A full interval test.** Suppose $\Delta P=0$ throughout a round interval, $a(0)=0$, and $K$ is smooth and positive definite there. Then $a^T\pi\le0$. For $D=a^T K a$,

$$
\dot D=2a^T\pi+a^T\dot K a
\le\|K^{-1/2}\dot K K^{-1/2}\|D .
$$

Integrating this inequality gives $D=0$ and hence $a=\pi=0$. Hamilton's equation now requires $Sc=0$ throughout. This argument also covers a source turning on with every initial derivative zero. It allows a cancelling net current, an extra directional stress, or a geometry that departs from roundness in a more complete problem. It gives no general prohibition on electromagnetic fields.

## Forecast the first mismatch

Start with $a=\pi=0$ and write $G=c^T K^{-1}c$ at the initial round metric. The force fixes $\ddot a=-2S K^{-1}c/R$. For $S\ne0$ and $c\ne0$,

$$
T=\frac{2S^2G}{R^2}t^2+O(t^3),\qquad
E_{\rm int}=-\frac{2S^2G}{R^2}t^2+O(t^3),\qquad
\Delta P=-\frac{6S^2G}{R^2}t^2+O(t^3).
$$

The energy terms cancel to leading order while their directional stresses add. The gradient energies start at fourth order. To maintain a round metric a further sector must supply the opposite stress. More generally, if $S=s_n t^n+O(t^{n+1})$, integrating the initial force twice gives a leading stress coefficient $-4s_n^2G(2n+3)/(R^2(n+1)^2(n+2))$ at order $2n+2$, under the same hypotheses.

## Why the neutral directions cannot be conflated

The [weak trace](../theory/ae3_c2_coexact_su2l_neutral_source_jet.md) and [hypercharge trace](../theory/ae3_c2_coexact_hypercharge_source_jet.md) give $\operatorname{tr}_{48}(T_3^2,T_3Y,Y^2)=(6,0,10)$. For a common transfer multiplying these traces, and identical radial incidence on the two connections, $\ddot w/\ddot b=5/9$. The pure electromagnetic direction $w=b$ would require equal accelerations. The orthogonal broken direction is therefore excited at launch in this comparison. This is conditional on common transfer. Different physical incidence or kinetic operators require their own test.

For the dimensionless control $R=S=1$, $K=\operatorname{diag}(6,10)$, the gain is $1/15$ and the missing stress coefficient is $-2/5$. Using two radial coordinates per connection with common matrix $((2,1),(1,3))$ and endpoint sum gives $G=1/25$ and coefficient $-6/25$. These are arithmetic checks with illustrative scales.

The [saved photon audit](../theory/ae3_c2_photon_symbol_audit.md) keeps the frozen isolated trace distinct. At level two its static quotient ratio is approximately $0.59061$ and its derivative ratio is approximately $0.90893$. Its reference-shell value $N(4,4)\simeq0.42828$ is strictly positive in the earlier analytic argument. These binary64 witnesses supply no physical photon normalization, no propagation law on a deformed slice and no universal test of Lorentz symmetry. No photon pole, gauge coupling or physical gravitational coefficient is inferred here.
