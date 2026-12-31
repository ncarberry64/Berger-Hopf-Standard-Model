# Can the parent width carry the polar load?

[Main result](BHSM_AXIAL_RESPONSE.md) · [Polar variation](depth_force.md) · [Material action](return_material.md) · [Calculation](../src/bhsm/systems/axial_material.py) · [Tests](../tests/test_systems_axial_material.py)

**A freely reversing field adds a positive mean polar moment on any fixed broadened profile.** Letting the width move at the expense of the saved disturbance still requires a much faster wave than the earlier rotations for a nonpositive mean reaction. A separate inverse test constructs a smooth reversing field at the smaller saved energy that adds no leading polar load. It needs an active drive. The drive exchanges equal and opposite powers between the two existing field directions. The example shows how little of the disturbance initially goes into width motion even with that support.

## Test the field against the moving material

Use the [projected charged preparation](return_contact.md), energy $rE$, clock $\tau=t_{\rm proper}/r$, depth $-b_0\le x\le b_0=\pi/2$, $c=\cos x$, $s=\sin x$, and $\zeta=R/r$. At fixed cap metric consider a prescribed reflected material history of log width $w$, with $0\le w<\log(2)/2$. Use the [transported label](return_material.md)
$$
 d=e^{-w},\quad h=c^2+d^2s^2,\quad \tan y=d\tan x,\quad
 F=(2y+\sin 2y)/\pi,\quad \Lambda=1-F^2,\quad p=\Lambda c .
$$
Take the **odd** part $U$ of the canonical angular potentials, $V=\partial_\tau U$. Squares and inner products sum over components in the common and neutral difference fields. Their even projected charged source sees no odd mode. Any additional source $S$ needed for the odd wave must obey
$$
 \partial_\tau(p V)=\zeta^{-2}\big[(p U_x)_x-4p U/c^2\big]+p S .
$$
The electromagnetic coefficient is the same scalar weight in both directions. Width motion alone from $U=V=0$ leaves this subsystem at zero by uniqueness. This is a symmetry test for a symmetric width, fixed metric and reflected preparation. Other geometry changes or an independently moving charge could enter $S$.

On $0\le x\le b_0$, after averaging over the two sides, write
$$
 D=\int F^2 c\big[(|U_x|^2+4|U|^2/c^2)/\zeta^2-|V|^2\big]\,dx .
$$
The [normalized material variation](depth_force.md) gives the increment $16D/(\pi d)$ in the coefficient of pole distance in the material gradient. The even and odd cross terms cancel only in this reflected variation. The bare resting join at identity has positive moment $2r V_0\int F^2 c^3(U_{\rm join}-K/(8I^2))\,dx$ using the [join notation](return_material.md). A positive odd moment increases that contribution. A negative *increment* from an electric kick could instead call for a positive correction. Keep the pre-existing force separate from the disturbance. A necessary test for an added field to avoid worsening an uncompensated positive baseline is a nonpositive mean of $D/d$.

### The sign at fixed width

Put $W=F^2/\Lambda$, $J=c F F_x/\Lambda$ and $I_v=\int pW U\cdot V\,dx$. Multiply the wave equation by $WU$ and integrate by parts twice. Since $pW_x=2J$,
$$
 D=\zeta^{-2}\int J_x|U|^2\,dx-\partial_\tau I_v
    +\int pW U\cdot S\,dx+\int pW_\tau U\cdot V\,dx .
$$
At the median $F=0$. At the tip the boundary terms vanish for $U=O(c)$ with bounded slope. The expression applies to sufficiently regular solutions for which the weighted moments exist. A negative electric impulse at a single instant can be supplied by the time derivative term.

To prove strict positivity of $J_x$, first take $w=0$, $F_x=4c^2/\pi$. Then
$$
 \frac{J_x}{J}=\frac{F_x(1+F^2)}{F(1-F^2)}-3\tan x
 \ \ge\ \frac{F_x}{1-F}-3\tan x
 =\frac{3}{c}\frac{\int_x^{b_0}(\sin u-s)\cos^2 u\,du}
                     {\int_x^{b_0}\cos^2 u\,du}
 \ \ge\ \frac{3c}{8}.
$$
For the last inequality use $\sin u-s\ge(c^2-\cos^2u)/2$. The weighted average of $\cos^2u$ is at most $3c^2/4$. Indeed, set $\cos u=cz$. The density is proportional to $z^2/\sqrt{1-c^2z^2}$ on $[0,1]$. The ratio of the densities at higher and lower $c$ increases in $z$, so the largest expectation of $z^2$ is its value $3/4$ at $c=1$. For a broadened profile,
$$
 J(x,w)=\frac{d}{\sqrt h}J(y,0),\qquad
 J_x/J\ge\frac{3cd}{8h^{3/2}}\ge\frac{3c}{8\sqrt 2}.
$$
The prefactor increases with $x$ and $y_x=d/h$. Thus at **any** of these fixed widths the mean $D$ of a nontrivial free odd periodic wave is positive. A free normal mode has the indicial equation $\nu_{\rm tip}(\nu_{\rm tip}+3)=4$ from $p\sim{\rm const}\,c^4$. Its finite-energy branch starts as $A c$. For a free wave with a nonzero slope coefficient at identity, even subtracting the linear polar term leaves a material gradient $-40|A|^2\rho^3/(\pi\zeta^2)$ to leading order, $\rho=b_0-x$, from the tail integral of $H_F\sim-5|A|^2\rho/\zeta^2$. This is larger near the pole than the direct join gradient of order $\rho^5$.

### The price of using a moving width

Use $I_v/d$ to test the actual linear gradient. The extra time term in the identity for $D/d$ now has coefficient
$$
 p\,\partial_\tau(W/d)=\frac{\dot w}{d}\,c(F^2-2sJ).
$$
On the positive half, $F^2\le 2J$. To see this, use $F(y)\le4\sin y/\pi$ and $\cos y\,F_y\ge 3\sin y(1-F)$ in $J(y,0)$, so $J\ge3\pi F^2/(8\sqrt2)$. Hence $|F^2-2sJ|\le2J$. Average over any interval with matching $I_v/d$ endpoints. For $S=0$, if the added mean $D/d$ is nonpositive then Cauchy gives
$$
 \boxed{\quad\max|\dot w|\,\nu_J\ \ge\ \frac{3}{16\sqrt2\,\zeta^2}=0.1177199\ldots,\qquad
 \nu_J^2=\frac{\int d\tau\,dx\,J_x |V|^2/d}
                {\int d\tau\,dx\,J_x |U|^2/d}.\quad}
$$
This is a weighted rate for a nonzero field. It equals the ordinary angular frequency for a pair of identical shapes in phase quadrature at fixed width. In fact if $U\cdot V=0$ pointwise, both time terms vanish and width change alone cannot remove the sign at any rate.

Use the [round lift](parent_enclosure.md) at the saved radius. Its full join radius is $R_F=2\zeta r$ and $V_0=\pi^4 R_F^7/2$. The separate reset radius and clock have different values. The following budget test assumes the same $\kappa_1=1$ join normalization on this lift and the quadratic velocity term of the existing material action. It does not supply the gravitational constraint or the missing physical conversion. For $f$ the join angle,
$$
 m_w=\frac{V_0}{r}\int c^3\Lambda
 \left(1+X^3-\frac{3X^2}{4I^2}\right) f_w^2\,dx,\qquad
 I=V_0\int c^3\Lambda(1+X^3)\,dx.
$$
Here $f_w=csd^2/(h\sqrt{2d^2-1+(1-d^2)^2s^2})\ge cs$. At fixed positive depth $\Lambda\ge\Lambda_0$, the identity weight. On the principal branch $f\ge\chi=\pi/4-x/2$, so the angular part $3(\cos^2 f/\cos^2\chi+\sin^2 f/\sin^2\chi)/R_F^2$ gives $X\ge6/R_F^2$. Since $X^2\le 1+X^3$, use
$$
 I_0=V_0\int c^3\Lambda_0\,dx=V_0\frac{22528}{4725\pi^2},\qquad
 m_w\ge\frac{V_0}{r}\left(1+\frac{216}{R_F^6}\right)
 \left(1-\frac{3}{4I_0^2}\right)\frac{15675392}{38201625\pi^2}>1300.
$$
The last fraction is $\int c^5s^2\Lambda_0\,dx$. Both integrals follow by expanding $F^2$ and integrating by parts. Even if the entire larger excess $0.00040389329$ could be kinetic at any one time, $|\dot w|<0.000789$ and the necessary rate exceeds **149** in the $t/r$ clock. This excludes low-rate periodic compensation by that width channel under the kinetic budget. Releasing previously stored parent energy, changing the metric or supplying a genuine odd source changes the problem. The number is not a frequency prediction.

## Invert the required axial drive and enforce both pole conditions

Return to identity and use the two existing canonical field directions with the same odd axial profile,
$$
 (U_{Q,z},U_{d,z})=a b(x)(\cos\nu\tau,\sin\nu\tau),\quad
 H_b=(b_x^2+4b^2/c^2)/\zeta^2 .
$$
They are aligned with the rotation axis in space and a quarter turn apart in field phase. This specified pair has zero additional angular generator. Its own angular momentum vanishes and the even background's cross term integrates to zero by reflection. Its odd projections onto the charged state also vanish. To maintain $D=0$ and use exactly the smaller excess $E_*=0.00039589208$, require
$$
 \nu^2=\frac{\int F^2 c H_b\,dx}{\int F^2 c b^2\,dx},\qquad
 a^2=\frac{2E_*}{\int p(H_b+\nu^2 b^2)\,dx}.
$$
These are *alternative* allocations of the same disturbance energy. Each trial uses it once. The wave equation requires an odd source equal to
$$
 a\left[\frac{4b/c^2-b_{xx}-(\log p)_x b_x}{\zeta^2}-\nu^2 b\right]
 (\cos\nu\tau,\sin\nu\tau).
$$
At every depth $S\cdot V=0$ after summing the two channels. Each separately exchanges work. The virial requires a nonzero source despite that power cancellation,
$$
 \int pW U\cdot S\,dx=-\zeta^{-2}\int J_x |U|^2\,dx,\qquad
 \|S\|_p\ge\frac{\int J_x|U|^2\,dx}{\zeta^2\|WU\|_p}.
$$
This is an inverse test for a geometry acting on the existing fields. The missing source has not been added as a physical current.

The normalized material label has two ends. On the signed interval $\delta F(x)=\int F_y(y)[\mathbf 1_{y<x}-(1+F(x))/2]\,\delta\log v(y)\,dy$ where $v$ is the unnormalized material density. Consequently each polar coefficient must vanish separately for an increment to avoid adding a linear term,
$$
 -\frac12\int_{-b_0}^{b_0}(1+F)H_F\,dx=0,\qquad
 \frac12\int_{-b_0}^{b_0}(1-F)H_F\,dx=0 .
$$
Here $H_F$ is the incremental energy derivative per unit folded depth, also used with measure $dx/2$ on the full signed interval. The self contribution $F c a^2(\nu^2 b^2-H_b)$ is odd and gives the condition $D=0$. The cross term from the old static axial component $U_0$ is even. Its independent condition in each gauge direction is
$$
 {\cal C}[b]=-\frac{2a}{\zeta^2}\int_0^{b_0}
 F c\left(b_x U_{0x}+4 b U_0/c^2\right)\,dx=0 .
$$
This tests the direct gauge contribution including the material normalization. A full asymmetric variation could also move the scalar reading, matter profiles and the median. Those additional terms are outside the gauge test. To recover $U_0$ use the [old neutral projection](return_contact.md) $b_z=-2.29381456\times10^{-6}$ and the saved 32-mode prescription. The static axial coefficients are $(h_i/d_i)b_z/(\sum_j h_j^2/d_j)$ in the old notation. The common static component is proportional to the same column because the two overlaps differ by a constant. No evolution or nonlinear background solve is repeated.

The first smooth trial $b=s c^4$ clears the reflected condition. Its difference-field cross coefficient $6.3781\times10^{-7}$ leaves opposite axial loads at the two tips as the phase evolves. For a second trial take
$$
 b=s c^6(1-\alpha s^2),\qquad
 \alpha={\cal C}[s c^6]/{\cal C}[s^3 c^6]=4.00615379\ldots .
$$
The extra factor $c^2$ also suppresses the first residual tail when $U_0$ vanishes linearly. The self part of $H_F$ is now $O(\rho^{11})$ and the cross part $O(\rho^6)$. After the two integrals vanish, the material gradient increments are $O(\rho^{13})$ and $O(\rho^8)$ respectively. Both admit bounded instantaneous acceleration in the retained inertia. This is an endpoint test, with the old background held fixed. The old background's own material force remains unresolved.

| Quantity in the angular clock | First trial | Two-sided trial |
|---|---:|---:|
| Frequency required | 3.171668 | 5.776827 |
| Amplitude | 0.037325 | 0.044186 |
| Integrated direct radial pressure increase | 0.00024085 | 0.00034919 |
| Lower bound on the source norm | 0.015723 | 0.008912 |
| Required source norm | 0.038884 | 0.054684 |
| Peak opposite power in either channel | 0.00015728 | 0.00008942 |

The pressure increase is $a^2\int p[\nu^2 b^2+(b_x^2-4b^2/c^2)/\zeta^2]dx/2$. It need not vanish when the polar coefficient vanishes. In the exact quadrature pattern the odd pair has zero net radial power $-pV\cdot U_x/\zeta^2$. A sustained standing pattern alone cannot demonstrate removal of pressure or energy.

## How quickly would the material start to respond?

Consider only the symmetric incremental forcing, at initially identical resting material data. On the positive cap let
$$
 \delta h_f=4\tan x\,F_x\int_x^{b_0} H_F^{\rm self}\,du,\quad
 \delta{\cal F}=-\int cs\,\delta h_f\,dx .
$$
Use $m_f$ equal to the inertia density above without $f_w^2$, evaluated at the identity $X=7/R_F^2$. At fixed supports, the initial curvatures of the relative kinetic energies are
$$
 E_{\rm width}''(0)=(\delta{\cal F})^2/m_w,\qquad
 E_{\rm local}''(0)=\int(\delta h_f)^2/m_f\,dx .
$$
The first is at most the second by Cauchy. They describe alternative resolutions of the same response. The second allows unconstrained symmetric material acceleration in this fixed metric. Any actual metric constraint and all remaining forces would still have to be included. For the second trial $m_w=1855.30$, $\delta{\cal F}=-3.3411\times10^{-6}$, $E_{\rm width}''(0)/E_*=1.52\times10^{-11}$ and $E_{\rm local}''(0)/E_*=4.46\times10^{-10}$. The force is finite and very weak in this initialization. These initial curvatures give no long-time absorption fraction.

[Independent checks](../tests/test_systems_axial_material.py) evaluate both signs of depth, differentiate the flux and moving-width multipliers, vary width at fixed electric momentum, reconstruct the two-pole interference, and check the inertia bound and the separate work terms. The calculation identifies a necessary odd source and a limit on what an isolated width can do. It does not establish that the geometry generates either inverse trial or that the physical knot has recovered.
