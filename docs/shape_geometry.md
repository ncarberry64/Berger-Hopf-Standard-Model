# Can the parent drive an internal Berger deformation?

[Shape response](BHSM_SHAPE_RESPONSE.md) · [Calculation](../src/bhsm/systems/shape_geometry.py) · [Checks](../tests/test_systems_shape_geometry.py) · [Saved results](../artifacts/systems/shape_response.json) under `results.geometry`

**A moving parent can leave its internal fiber round.** The provisional P1 equations identify a particular difference of pressures that would drive the fiber away from equal lengths. The later diagonal quotient has a separate example of geometric backreaction with a round fiber. Neither construction identifies that fiber with the [historical family operator](../theory/ae3_c2_hopf_semigroup_transport.md).

## A pressure equation in the provisional P1 action

Use the [P1 Lorentzian action](bhsm_twistor_berger_action_normalization_v6_0_9.md) on time times the seven-sphere and the [lapse-preserving equations](bhsm_p1_lorentzian_background_constraint_v6_0_10.md). Its four-dimensional Riemannian base has length $L_4$. The vertical directions have lengths $L_2,L_2,L_1$. Define the fiber volume radius $r$ in this coframe and a signed shape $b$ by

$$
r^3=L_2^2 L_1,\quad b=\log(L_2/L_1),\quad
L_2=r e^{b/3},\qquad L_1=r e^{-2b/3}.
$$

At fixed $r,L_4$ the total volume $V_7=(128\pi^4/3)L_4^4 r^3$ is independent of $b$. Let $D=N^{-1}\partial_t$ for positive lapse $N$, $H_4=D\log L_4$, $H_r=D\log r$ and $\Theta=D\log V_7=4H_4+3H_r$. In the extrinsic curvature combination $T$, the cross terms with $Db$ cancel,

$$
T=4H_4^2+2(H_r+Db/3)^2+(H_r-2Db/3)^2-\Theta^2
=-12H_4^2-24H_4H_r-6H_r^2+\tfrac23(Db)^2.
$$

The connection curvature is already included in the spatial curvature. The derivative at fixed volume radius factors for **all positive lengths**,

$$
\begin{aligned}
R_7 &= \frac{12}{L_4^2}+\frac{2}{L_2^2}-\frac{L_1^2}{2L_2^4}
      -\frac{2L_2^2+L_1^2}{L_4^4},\\
\partial_bR_7&=-\frac43(1-e^{-2b})
                    \left(\frac{1}{L_2^2}+\frac{L_2^2}{L_4^4}\right).
\end{aligned}
$$

The geometric Lagrangian is $NV_7[\kappa_1(T+R_7)-\kappa_0]/2$. Let $p_2$ be the pressure per transverse vertical direction and $p_1$ the pressure along the selected vertical axis. Their matter variation in $b$ is $NV_7(2/3)(p_2-p_1)\delta b$. The shape equation follows by varying before fixing the clock,

$$
D^2 b+\Theta Db+(1-e^{-2b})\left(L_2^{-2}+L_2^2/L_4^4\right)
=\frac{p_2-p_1}{\kappa_1}.
$$

This projection also follows by subtracting the two vertical rate equations. The shape inertia is positive for $\kappa_1>0$. The bracket multiplying $1-e^{-2b}$ is strictly positive. In the absence of anisotropic stress the geometric term accelerates a shape at rest toward zero and can hold only $b=0$ fixed. If $b=Db=0$ initially, equal vertical pressures there and regular evolution keep $b=0$ for arbitrary motion of $r,L_4$ consistent with the other equations. A sustained offset requires the pressure difference on the right to match the geometric term, including its time dependence. Changing the total volume alone gives no driving term at equal lengths.

For the dimensionless check $L_4=r=1$, the required $(p_2-p_1)/\kappa_1$ is $-0.992406$, $0$ and $0.665230$ at $b=-0.2,0,0.2$. These are tests of a single equation. A static vacuum would also have to satisfy the lapse and remaining gravitational equations. No specific source has been supplied.

## Independent moving checks

Without pressure feedback the linear restoring coefficient at $b=0$ is $2(r^{-2}+r^2/L_4^4)$. The [stored Lorentzian branches](../src/bhsm/interface/p1_lorentzian_background_constraint.py) give two useful checks.

| Moving solution | $r/L_4$ | Coefficient times $L_4^2$ | Other homogeneous shape eigenvalue times $L_4^2$ |
|---|---:|---:|---:|
| Round | 1 | 4 | 4 |
| Jensen | $1/\sqrt5$ | $52/5$ | $-4$ |

Both have round **vertical** fibers. Jensen squashes the fiber relative to the base. Its other shape is unstable. The audit checks the original lapse constraint and both vertical accelerations on the contracting half, at the minimum and on the expanding half, with $\kappa_0/\kappa_1=42$ in test units. Expansion damps the shape velocity and contraction reverses that sign. A positive instantaneous restoring coefficient alone offers no guarantee of asymptotic recovery. This homogeneous test does not establish stability of a localized excitation.

## Two ways to separate the spatial and vertical geometries

In the [later diagonal quotient](BHSM_AETHER_DIAGONAL_SP1_M4_ATTACHMENT_V15_50.md) use $A,B$ for the two original sphere radii. The mechanical connection $\omega=(A^2\theta_u+B^2\theta_v)/(A^2+B^2)$ completes the square,

$$
 A^2|\theta_u|^2+B^2|\theta_v|^2
 =L_F^2|\omega|^2+R_4^2|\theta_u-\theta_v|^2,\qquad
 L_F^2=A^2+B^2,\qquad R_4=\frac{L_F}{2\cosh x},\quad x=\log(B/A).
$$

The [vertical metric](BHSM_AETHER_DIAGONAL_FIBER_DIRAC_LIFT_V15_55.md) is $L_F^2 I_3$. Every vertical Dirac block scales by $1/L_F$. At $L_F=2$, the choices $(A,B)=(\sqrt2,\sqrt2)$ and $(6/5,8/5)$ give different spatial radii $1$ and $0.96$. They have identical vertical lengths. The [free conformal contribution](BHSM_AETHER_M4_STANDARD_MODEL_ZETA_BACKREACTION_V15_51.md) is $E=(59/30)/R_4$. At fixed $L_F$, $\partial_x^2 E=E>0$. This is one explicit response of the attached fields to a geometric change. Its coefficient belongs to that cap comparison.

Even a change of **spatial shape** can preserve the vertical metric kinematically. In the [horizontal lift](parent_enclosure.md#a-conditional-lift-of-the-axial-geometry) let $A,A,C$ now denote the spatial lengths and $F=2(A^2C)^{1/3}$ the round fiber radius. For $A=2,C=1/4$, the rates $D\log A=1/5$ and $D\log C=-2/5$ leave $F=2$ stationary. Integrated spatial pressures $3,3,5$ give nonzero work $-2(3)/5+2(5)/5=4/5$. This is a smooth trial geometry. The discarded parent equations may constrain its evolution.

The P1 vertical pressure, the cap radius response, the horizontal work and the two [spatial Hopf projections](BHSM_BERGER_HOPF.md) have different domains and measures. A physical identification requires a variation of the same action that maps the charged spatial state into the appropriate vertical stress and fixes which internal length ratio enters the family operator. None of the numerical controls supplies that identification.
