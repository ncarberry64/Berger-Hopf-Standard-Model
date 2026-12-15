# A local twist of the geometry acts on electric flux

[Surface flow](BHSM_SURFACE_FLOW.md) · [Implementation](../src/bhsm/systems/compact_twist.py) · [Four-dimensional check](../tests/test_systems_axial_metric.py) · [Spectral check](../tests/test_systems_compact_twist.py)

**A charged surface can have a magnetic response at a fixed center.** The relevant bend in this stationary axisymmetric comparison is a change in local inertial rotation with distance. A rigid rotation of the coordinates drops out. The sign of the magnetic response follows both the enclosed charge and the orientation of the flow.

Use the [local Maxwell normalization](coupled.md) and the [conditional Einstein equation](axis_gravity.md) on the regular spacetime side. This calculation adds the momentum constraint to the earlier diagonal test. Related examples of an induced magnetic field in rotating geometries include [Ehlers and Rindler's electromagnetic Thirring problem](https://doi.org/10.1103/PhysRevD.4.3543) and [Pfister and King’s rotating charged shell](https://doi.org/10.1103/PhysRevD.65.084033). The profiles and boundary conditions here are different. All formulas below follow by varying the fields or projecting their equations in the stated metric.

## What the observer measures

With signature $(-+++)$ and $c=\hbar=1$, use

$$
 ds^2=-N^2dt^2+D^2dr^2+s^2[d\theta^2+\sin^2\theta(d\phi-\omega dt)^2],
 \qquad A=-\Phi\,dt+a\sin^2\theta\,d\phi .
$$

The static coefficients $N,D,s$ depend on $r$. Retain first order in the oriented perturbation $(\omega,a)$ and let prime denote $d/dr$. The observer normal to the time slice is $n=(\partial_t+\omega\partial_\phi)/N$. In this frame

$$
 E=-\Phi'/(DN),\quad Q=4\pi Zs^2E,\qquad
 B_{\hat r}=2a\cos\theta/s^2,\qquad B_{\hat\theta}=-a'\sin\theta/(Ds).
$$

Here $Z$ is the positive coefficient of the Maxwell action. The magnetic flux through a polar hemisphere is $2\pi a$. Also $\mathbf E\cdot\mathbf B=2Ea\cos\theta/s^2$. This invariant can be nonzero, which excludes just viewing a purely electric field from a boosted frame. The proper separation and the azimuthal orientation still have to be defined before comparing two probes.

Write the four-current as $j=\rho n+j_\perp\partial_\phi$. In the radial flux term of $Z\nabla_\mu F^{\nu\mu}=j^\nu$, the $\phi$ equation contains $(ZNa'/D-\omega Q/(4\pi))'$. The charge equation $Q'=4\pi Ds^2\rho$ cancels the convected term $\omega Q'$ against the charge part of $j^\phi$. The result is

$$
 \boxed{\quad Z\left[-(Na'/D)'+2NDa/s^2\right]
         = ND s^2 j_\perp - Q\omega'/(4\pi) .\quad} \tag{1}
$$

This gives two physically distinguishable sources. Specifying $j_\perp=0$ means charge comoving with the normal observers, who can move relative to distant coordinates. Fixing the charges at coordinate rest instead sets $j^\phi=0$, replacing the right side by $-(Q\omega)'/(4\pi)$ in that chosen frame. No center translation is required in either case. With $j_\perp=0$ and $\omega'=0$, multiplying by $a$ and integrating with regular, source-free endpoints forces $a=0$ for any positive static lapse and radial metric. Purely radial static curvature is insufficient here.

## How the surface creates a differential rotation

Write the non-Maxwell momentum seen by $n$ as $P^m_\phi=s^2\sin^2\theta M$. The electromagnetic contribution is $-ZEa'\sin^2\theta/D$. The only independent extrinsic shear is $K_{r\phi}=-s^2\sin^2\theta\,\omega'/(2N)$ with $K=-\mathcal L_n g_{\rm spatial}/2$. The normal-azimuthal Einstein equation, $\kappa=8\pi G$, reads

$$
 (s^4\omega'/(ND))'=-2\kappa[Ds^4 M-Qa'/(4\pi)] .
$$

This is the missing local equation suggested by the [relative rotor](BHSM_AETHER_PARENT_CHILD_RELATIVE_ROTOR_V15_36.md), now in a specified four-dimensional control. Integrate over the angles, using $\int\sin^2\theta\,d\Omega=8\pi/3$. Let $J$ include all enclosed momentum and $J_c$ be the canonical source,

$$
 J=-\frac{4\pi s^4}{3\kappa ND}\omega',
 \quad J_c'=\frac{8\pi}{3}Ds^4M+\frac23 Q'a,\qquad
 J=J_c-\frac23 Qa .
$$

The integration constants vanish at the first regular pole. The second pole requires zero total charge and angular momentum. Fixing $J_c$ lets the mechanical flow adjust when the field carries momentum. Fixing $M$ instead changes the problem. The expression for $J$ at $\kappa=0$ is understood through the source integral.

Eliminating $\omega'$ in (1) adds $\kappa ND Q^2a/(8\pi^2 Zs^4)$ to the left side after division by $Z$, and gives a source $3\kappa ND QJ_c/(16\pi^2 Zs^4)$ alongside the direct current. The positive term is the feedback of electromagnetic momentum. Omitting that term would retain the first metric action but lose its return to the source.

## A closed example with no direct normal-frame current

Choose $r=\chi\in[0,\pi]$, $N=1$, $D=R$, $s=R u$, $u=\sin\chi$. This polar chart describes one entire round three-sphere. The two chart endpoints are unrelated to the normal coordinate of the higher-dimensional parent. Prescribe

$$
 Q=q u^3,\quad J_c=S u^5,\quad j_\perp=0 .
$$

The northern charge and angular source have opposite partners in the south. The powers give smooth densities $\rho=3q\cos\chi/(4\pi R^3)$ and $M=3[J_c'-(2/3)Q'a]/(8\pi R^5u^4)$. The latter has the $\cos\chi$ angular flow in the [obstacle control](obstacle_flow.md) plus the canonical adjustment. No ordinary spin is inserted as a net rotation of the universe. The free sign of $S$ labels orientation.

The electric field alone has unequal pressures. At zeroth order, the chosen ultrastatic round metric would require total density $3/(\kappa R^2)$ and isotropic pressure $-1/(\kappa R^2)$ at zero cosmological constant. Subtracting the field with density $e=ZE^2/2$ leaves the required nonfield density $3/(\kappa R^2)-e$ and pressures $-1/(\kappa R^2)+e$ radial and $-1/(\kappa R^2)-e$ transverse. Their radial equilibrium is $p_r'+2\cot\chi(p_r-p_t)=R\rho E$. This specifies the necessary support. Deriving it from a BHSM material state remains open.

The remaining equation is

$$
 (L+\lambda u^2)a=f u^4,\qquad L=-\partial_\chi^2+2/u^2,\quad
 \lambda=\kappa q^2/(8\pi^2 ZR^2),\qquad f=3\kappa q S/(16\pi^2 ZR^2).
$$

Regular solutions have $a=O(u^2)$. Positivity of the integrated quadratic form gives uniqueness. Since $L u^{2j}=4j^2 u^{2j}-(2j-2)(2j+1)u^{2j-2}$, $v=L^{-1}u^4=5u^2/32+u^4/16$. For $f\ne0$ comparison at a negative minimum yields
$ v/(1+7\lambda/32)\le a/f\le v$.
This bounds the sign at every interior point for all $\lambda\ge0$. The series for $a$ iterates $-\lambda L^{-1}u^2$ starting at $fv$. In the norm $\sup |a|/u^2$ the contraction factor is at most $b=7\lambda/32$. For $b<1$, truncating at $n$ terms has error at most $(7|f|/32)b^n/(1-b)$ in exact arithmetic.

The stored local $R\simeq0.994917$, $Z=16$, $\kappa=8$ and test coefficients $q=-1$, $S=1/2$ give $\lambda=0.00639745$. At the equator $a$ changes from $-0.0010495814$ without feedback to $-0.0010481545$ with feedback. At $\theta=\pi/3$ the invariant $\mathbf E\cdot\mathbf B$ is $5.32045\times10^{-6}$ in the comparison units. The nine-term truncation bound is $2.17\times10^{-29}$ or smaller. A separate Gegenbauer basis reproduces the field.

Read $S$ as the coefficient of a small orientation parameter. The quoted fields are linear coefficients, not extrapolations to a strongly rotating physical state. The exact sign change and the distinct vanishing cases are the main results. The surface must still supply the electric profile, the oriented flow and all supporting stresses together.
