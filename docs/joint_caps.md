# Three families responding to the same enclosure at once

[Main result](BHSM_KNOT_RESPONSE.md) · [Separate occupations and field bounds](family_caps.md) · [Calculation](../src/bhsm/systems/joint_caps.py) · [Independent checks](../tests/test_systems_joint_caps.py)

The existing fixed enclosure permits a simultaneous relative equilibrium with three bounded internal oscillations. It requires an additional opposing stress and fails the smooth pole condition. Below, “family” denotes the retained mass projector. Each is populated by a charged leg and its compensating reference deficit. This is a collective state in a test enclosure. Its oscillations are neither three rest masses nor conversions between families.

## The shared response law

Use the [constrained Hamiltonian](electron_stability.md) with three pairs and one common neutral phase removed. Write $r$ for the round carrier radius, $R=\zeta r$ for the parent radius, $W=2\pi^2r^3 v_0^2$, $k=v_0^2/8$, $m_i=Y_i v_0/\sqrt2$. For family latitudes $z_i$, define $S=\sum_i z_i$, $X_i=\sqrt{1-z_i^2}$. The common scalar angular momentum is $-S$. With scalar amplitude $a$, conjugate momentum $P_a$, relative phases $\phi_i$, projected gauge fields $w,b$ and $\delta=w-b$ the matter energy is

$$
 H_m=2a\sum_i m_i X_i\cos\phi_i+
 \frac{3+(w+3b)/2}{r}S+
 \frac{P_a^2+S^2/a^2}{2W}+
 \frac{Wk}4(a^2-1)^2+\frac{Wa^2\delta^2}{8r^2}.
$$

In particular the angular energy contains cross terms. One scalar cannot pay the angular cost of each family independently. Add the two [radial field energies](electron_equilibrium.md) once. Their static response is

$$
 \frac{3w+5b}{8}=-\frac{3\chi S}{32\pi^2r},\qquad
 \delta=\frac{\chi S}{r(20\pi^2+\chi Wa^2/r^2)}.
$$

Here $\chi=\langle f,T^{-1} f\rangle_p$ is the common radial compliance. Eliminating the static fields replaces the $S$ terms and field costs by $3S/r+J(a)S^2/2$ with

$$
 J(a)=\frac1{Wa^2}-\frac{3\chi}{16\pi^2 r^2}
      -\frac{\chi}{4r^2(20\pi^2+\chi Wa^2/r^2)} .
$$

The one steady response law on the positive branch $P_a=\phi_i=0$ is therefore

$$
 \boxed{\quad B=\frac3r+J(a)S,\quad
 E_i=\sqrt{B^2+(2m_i a)^2},\quad (X_i,z_i)=\frac{(2m_i a,B)}{E_i},\quad
 Wk a(a^2-1)+2\sum_i m_iX_i+\tfrac12 J'(a)S^2=0.\quad}
$$

$B$ is a common momentum coefficient here, distinct from magnetic flux density. The neutral field and the charge current $-2S$ are returned by the same occupancies. The radius, charge convention, material and units are inherited. The joint solve adds no parameter. Time evolution uses the propagating gauge fields below.

## Existence and numbers

On $1-10^{-9}\le a\le1$, the [continuum bounds](family_caps.md) $1/\pi\le\chi<0.39$ and the saved controls give $-0.0076<J<-0.006$. As $B$ increases, $S=\sum B/E_i$ increases. The right side of the first equation decreases. At $B=2.99$ it exceeds $2.99$ since $S\le3$. At $B=3$ it is below 3 since $S>2.68$. This proves a unique continuous $B(a)$ in that interval. The scalar equation is negative at the lower end of the $a$ interval and positive at one. Indeed $|J'|<3\times10^{-6}$, the mass term lies between 2 and 4, and the first term goes from below $-8$ to zero. A common root exists. We do not need global uniqueness of the scalar branch.

The reported values use the archived 16-dimensional radial approximation per field for the static transfer and the same basis for oscillations. The inequalities above and below apply on the stated continuum branch. They do not certify every decimal of the finite calculation.

| Quantity | Joint result |
|---|---:|
| Scalar shift $a-1$ | $-2.23168\times10^{-10}$ |
| Common momentum coefficient | 2.99599992 |
| Total current | −5.40601349 |
| Total current minus sum of separate runs | +0.00339754 |
| Matter and field energy | 10.27426534 |
| Pressure trace | 8.09821116 |
| Other moment needed for bounded pole stress | −1.55779844 |

The [independent tests](../tests/test_systems_joint_caps.py) insert this state into the original Cartesian equations. The scalar and all three Bloch vectors rotate at $-S/(Wa^2)$, and the neutral charge and axial momentum constraints vanish. The reported current change is due to solving for the common field. It is dimensionless.

## Why the three oscillations stay bounded

Retain all radial perturbations with finite weighted energy. Use time $t_{\rm proper}/R$ and $u_i=\delta z_i/\sqrt{2m_i a X_i}$. Set $v_i=R\sqrt{2m_i a X_i}$ and $D=\operatorname{diag}(R^2 E_i^2)$. For the scalar and two gauge directions use the operator $\mathcal B$ called $B$ in the [single occupation tangent calculation](electron_stability.md#a-single-negative-energy-oscillator). In $P,t_1,\ell,d_1,d_2$ of [the separate proof](family_caps.md#bounded-internal-motion) replace the scalar angular load $z$ by $S$ and use the joint $\delta$. Crucially $2m_i z_i/X_i=B/a$ for **every** family. The total cross term is thus one functional with

$$
 d_0=-R(B/a+2S/(Wa^3))/\sqrt W,\quad
 g=(d_0,d_1 f,d_2 f),\quad
 \mathcal A=
 \begin{pmatrix}
 D-vv^*/(Wa^2)&-vg^*\\
 gv^*&\mathcal B
 \end{pmatrix}.
$$

Here $\ddot\xi+\mathcal A\xi=0$. The angular Hessian has the full outer product $vv^*$. The mixed signs follow from the negative phase curvature. Eliminating the fields at squared frequency $\lambda$, rather than freezing them at zero frequency, gives a rank-one matter equation

$$
 [D+C(\lambda)vv^*]u=\lambda u,\qquad
 C=-1/(Wa^2)+d_2^2G+d_1^2 H_g+
 \frac{(d_0-t_1H_g d_1)^2}{P-\lambda-t_1^2 H_g}
$$

with $G=\langle f,(T-\lambda)^{-1}f\rangle_p$ and $H_g=G/(1+\ell G)$. The normalized coupling is common even when the masses differ.

In $9.8\le\lambda\le20.26$ the field resolvent exists and $-1.90/3.5\le G<-1/100$, $0<G'<1.04$ by the [loaded field estimate](family_caps.md#the-loaded-field-also-stays-clear). The same bounds $|d_0|<0.004$, $|t_1|<0.001$, $P>10000$, $\ell>4000$ hold by substitution with $S<3$. Since $\|v\|^2<2.5$, the separate estimates give

$$
 -0.028<\|v\|^2 C<0,\qquad
 0\le\|v\|^2 C'<0.06,\qquad 9.96<D_i<20.19.
$$

The three ordered eigenvalues of the matter matrix are Lipschitz with slope at most 0.06. Each crosses $\lambda$ exactly once by the endpoint inequalities. The negative rank-one perturbation strictly interlaces the three distinct diagonals since every $v_i$ is nonzero.

| Dominant component | Diagonal $D_i$ | Collective $\lambda$ |
|---|---:|---:|
| Electron | 10.006759505 | 10.006759503 |
| Muon | 10.043339880 | 10.043256416 |
| Tau | 20.143045195 | 20.140152780 |

An independent test differentiates all six unrotated variables $(z_\tau,z_\mu,z_e,a,w,b)$ in the previous matter Hamiltonian. It restores both dynamic field responses by direct quadrature and verifies each root and its matter weights.

To bound the remaining evolution, normalize each matter column to one. Its field column has norm squared at most $\|v\|^2 C'<0.06$ by differentiating the resolvent. Let $U,Y$ contain those matter and field columns. Distinct eigenvectors are orthogonal in the metric $\operatorname{diag}(-I_3,I)$. Thus $U^*U\ge0.94I+Y^*Y$ and $\|Y\|^2<0.18$. In particular $U$ is invertible and $\|YU^{-1}\|^2<0.18/(0.94+0.18)<0.161$. The three negative directions exhaust the negative index. On their invariant orthogonal complement $\|u\|^2\le0.161\|y\|^2$. There $\mathcal B\ge4$ and $\|gv^*\|^2<0.11$. The adverse terms in the potential energy cost at most $[20.19(0.161)+2\sqrt{0.11(0.161)}]\|y\|^2<3.52\|y\|^2$. The positive kinetic and potential forms control the complement. Reversing the three isolated energy signs controls their oscillations. This proves bounded linear evolution on the constrained quotient. It implies neither relaxation to equilibrium nor a minimum of the energy.

## Why balancing the currents cannot by itself fix the poles

The [saved static radial solution](electron_equilibrium.md#solve-the-radial-field-instead-of-imposing-it) has a nonzero linear term at the pole for any nonzero projected load. Smoothness requires both loads to vanish. In this common spatial profile that enforces $S=0$ by their sum, then $w=b=0$. Positive occupations on the branch above have $S>2.68$.

Even if signed occupations were permitted, vanishing total load removes the field and material moments. The pressure trace then reduces to $-3Wk(a^2-1)^2/4$. With no additional support, bounded incremental pole stress requires $a=1$ on the positive branch. The scalar equation now forces the signed mass sum $\sum m_iX_i\cos\phi_i=0$, with the same occupation factors as in the energy. All terms in the relative energy vanish. Thus smooth tips and bounded stress cannot coexist with **nonzero stationary energy** in this restricted common-profile construction without additional response. The conclusion leaves open redistributed sources, material motion and other boundary work.
