# Can density support preserve a linked spin direction?

[Main study](BHSM_KNOT_RESPONSE.md) · [Electric contact](electric_contact.md) · [Calculation](../src/bhsm/systems/knot_stability.py) · [Checks](../tests/test_systems_knot_stability.py)

Holding the density in place still leaves the direction of a spinor free. This test looks for a **static energy minimum** under a particular class of changes that preserve both the density and the linking number. A dynamically maintained pattern can survive even when a static energy test fails. The [joint enclosure](joint_caps.md) illustrates that distinction.

## Four allowed variations

Use the leading slow Pauli energy on a flat spatial chart with constant mass $m$. Write the normalized occupied state as $\sqrt n\,z$, a unit complex two-spinor $z$ viewed as a real unit vector in four dimensions. Define $a=\operatorname{Im}z^\dagger\nabla z$, $\mathbf s=z^\dagger\boldsymbol\sigma z$, $\mathbf b=q\mathbf A$ and $\mathbf B_q=\nabla\times\mathbf b$. The Pauli identity gives the orientation-dependent energy at fixed density and fixed field, including the quadratic potential term,

$$
 2mE_z=\int n\left(|\nabla z|^2-2\mathbf b\cdot a+|\mathbf b|^2
                  -\mathbf B_q\cdot\mathbf s\right).
$$

We omit the independent amplitude gradient and density energies from this variation. Electric contact is maintained. The test permits changes of angular momentum and assumes no orientation-dependent external drive. It does not apply to arbitrary relativistic speeds or a prescribed rotating spin frame.

Project the four constant real basis vectors onto the tangent space, $p_j=e_j-z_j z$. For each variation move along the unit sphere with first derivative $p_j$ and second derivative $-|p_j|^2 z$. Multiply the tangent by a smooth cutoff at large radius to hold the exterior fixed. This preserves the homotopy class. For finite weighted gradient norm $K=\int n|\nabla z|^2$ and integrable interaction terms the error from the cutoff tends to zero, by Cauchy–Schwarz and a cutoff gradient of order inverse radius.

The sums of the four second derivatives are

$$
 \sum_j (|\nabla z|^2)''_j=-2|\nabla z|^2,\qquad
 \sum_j a''_j=-4a,\qquad
 \sum_j \mathbf s''_j=-8\mathbf s .
$$

Indeed $\sum p_jp_j^T=I-zz^T$, $\sum |p_j|^2=3$ and $\sum|\nabla p_j|^2=2|\nabla z|^2$. In the phase term $\sum\operatorname{Im}p_j^\dagger\nabla p_j=a$. Each Pauli quadratic form is traceless on the four real components. These identities give

$$
 m\sum_j E_j''=-K+4\int n(\mathbf b\cdot a+\mathbf B_q\cdot\mathbf s).
$$

With density-only support and zero magnetic coupling a nonconstant critical spinor has a negative direction. The topology can stay intact while the energy falls. Allowing the vector field to minimize as well can only decrease the reduced curvature relative to this fixed-field variation.

## How much can the self field help?

With no external magnetic source the stationary transverse equation in Coulomb gauge gives, after testing against $\mathbf b$,

$$
 \|\nabla\mathbf b\|_2^2+\kappa\int n|\mathbf b|^2
 =\kappa\int n(\mathbf b\cdot a+\tfrac12\mathbf B_q\cdot\mathbf s),
 \qquad \kappa=\frac{q^2}{Zm}.
$$

Set $C=\sup(G*n)$ for $G=1/(4\pi r)$ and $N=\|n\|_2$. Then $\int n|\mathbf b|^2\le C\|\nabla\mathbf b\|_2^2$. To verify this, the positive kernel $\sqrt n\,G\,\sqrt n$ acting on $\sqrt n$ is bounded by $C\sqrt n$. Equivalently, use $2|f(x)f(y)|\sqrt{n(x)n(y)}\le |f(x)|^2 n(y)+|f(y)|^2 n(x)$ under the symmetric integral, then duality for $(-\Delta)^{-1/2}$. Since $|a|\le|\nabla z|$ and $\|\mathbf B_q\|_2=\|\nabla\mathbf b\|_2$, the field gradient is bounded by $\kappa(\sqrt{CK}+N/2)$. A negative curvature is guaranteed whenever

$$
 K>4\kappa(\sqrt{CK}+N)(\sqrt{CK}+N/2).
$$

## Test a smooth exterior from the existing lift

Use the [previous compact map](knot_lift.md) $W$ at scale $cR$ and the normalized flat density $n_R=R/[\pi^2(R^2+r^2)^2]$. The spinor orientation is the column $W\xi$ with arbitrary smooth phase. It approaches a constant smoothly in the compact chart for the representative phase. This control has no artificial constant-spin collar. Here $C=1/(2\pi^2 R)$ and $N^2=1/(8\pi^2R^3)$ by radial integration. For the representative, $|\nabla z|^2=12(cR)^2/((cR)^2+r^2)^2$ gives $R^2K=12c/(1+c)^3$. The phase accounts for one third of the representative cost pointwise. Thus any phase leaves at least $8c/(1+c)^3$, bounded below by $16/27$ for $1/4\le c\le2$.

The right side of the inequality divided by $K$ decreases as $K$ increases. With the lower bound just obtained, a sufficient condition for descent is $q^2/(ZmR)<2.25826$. At $mR=10$ the structural coupling permits at most 0.277% of the orientation curvature needed in this trace, and the earlier ordinary electromagnetic control at most 0.407%. The [record](../artifacts/systems/knot_response.json) also includes the formal $mR=1$ sensitivity, outside a controlled slow limit.

The calculation leaves open angular constraints, a sustained differential in the parent, currents of the support and time-dependent transport. These can change the orientation equations. It would be incorrect to infer a dynamical lifetime from this static negative direction.
