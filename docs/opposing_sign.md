# What selects the sign of the first-plane source?

[Opposing current](BHSM_OPPOSING_CURRENT.md) · [Closed loop](recirc_loop.md) · [Angular vertex](directional_flow_equations.md) · [Calculation](../src/bhsm/systems/opposing_sign.py) · [Tests](../tests/test_systems_opposing_sign.py)

**The same total angular momentum allows either sign.** In the reflected charge model, perfect local overlap forces one sign of the first-plane projection. The known circulating state has the opposite sign. The distribution of the two charge contributions matters even with their angular numbers held fixed.

## Ask what a given source would sustain

Hold an instantaneous normalized $n=5$ pair fixed. Ask only for its first-plane contribution to the stationary angular readout at [the previous checkpoint](BHSM_RETURNING_FLOW.md). Call this $D_\phi$. Its evaluation on a changing column is a diagnostic of the source. The actual differential depends on flight history and both planes. We omit the second plane's current, all independent incoming moments and any response of the support's own stress from this particular reading.

In the reflection sector the paired vertex $J_j$ for $F_j=\sqrt{j+1}P_j^{(0,1)}(2y-1)$ and $G_j(y)=-F_j(1-y)$ is $\sqrt2$ times the normalized first-plane projection. In the notation of the closed loop the opposing source is therefore $p_j=-J_j/\sqrt{2Z}$, $Z=6/\gamma$. The stationary filter is $A_j/(1+A_j/3)=3/(j+1)^2$. With the earlier three readout coefficients $d_j$, the entire linear combination
$$
 R=ZD_\phi=\sum_{j=1}^3 \frac{3d_jJ_j}{\sqrt2(j+1)^2}
$$
is just the paired [angular vertex](directional_flow_equations.md#differential-rotation-from-local-angular-momentum) with
$$
 F(y)=\sum_{j=1}^3\frac{3d_jF_j(y)}{\sqrt2(j+1)^2}
      =3y^3-4y^2+4/5,\qquad G(y)=-F(1-y).
$$
The projection identity uses the symmetry of the source. Driving just one angular plane need not preserve that symmetry in an unconstrained evolution.

## A condition on charge separation

Set $z=1-y$, $t=yz$, and use the normalized density $f$ and spin bilinears $s_2,s_3$ of the [two spin rows](circulation_moving.md). Let $a(y)$ denote the vector-potential polynomial and $V$ the Gauss potential. Substitution gives
$$
\begin{aligned}
 m&=\int (2y-1)(1+3t)f\,dy
    =\tfrac12\int (2y-1)(1+3t)[f(y)-f(z)]\,dy,\\
 R&=3-5\int t f\,dy-6m+
       \int [t(2y-1)s_3+\sqrt t(1-11t)s_2]\,dy+R_{\rm field},\\
 R_{\rm field}&=-\frac1\lambda\int 4t V'[yF'a(y)+zG'a(z)]\,dy .
\end{aligned}
$$
The weighted contrast $m$ is a smooth measurement of the charge difference. The field term is the residual after the explicit potential in the mechanical momentum combines with the electromagnetic momentum using Gauss.

The squared norm of the spin coefficients is
$$
 b^2=t(1-21t+117t^2),\qquad
 \frac{49}{64}-b^2=\frac{(1-4t)(1872t^2+132t+49)}{64}\ge0.
$$
Since $s_2^2+s_3^2\le f^2$, the spin integral has magnitude at most $7/8$. For the field, $4t(yF'^2+zG'^2)=4b^2$. The longitudinal electric energy is $U_E=\int4t(V')^2dy/(2\lambda)$. The magnetic energy satisfies $\int[ya(y)^2+za(z)^2]dy\le\lambda U_B/2$ by the lowest vector eigenvalue 4 in the [Maxwell inverse](circulation_moving.md). Cauchy–Schwarz then gives $|R_{\rm field}|\le e=(7/4)\sqrt{U_E U_B}$. Thus
$$
 \boxed{\quad 7/8-6m-e \ \le R\le\ 31/8-6m+e.\quad}
$$

* Perfect local overlap $f(y)=f(z)$ gives $m=0$ and $V'=0$. Hence $R\ge7/8$ for every admissible spin texture, even with transverse fields. A negative first-plane reading requires $6m+e>7/8$.
* The free circulating column $f=6y^5$, $s_3=f$, $s_2=0$, $a=0$ gives $m=25/28$ and upper bound $-83/56$. Its exact $R=-17/6$ follows by integrating $(34y^3-46y^2+9)6y^5$. The column has the same rigid angular numbers $(5,-5)$.
* More generally $6m-e>31/8$ guarantees a negative held reading. The interval between the two tests requires the actual spin and field terms. Neither inequality assigns the sign of charge.

## A source that starts in local balance

Use the [saved overlapping launch](loop_charge_cycle.md), with upper and lower radial coefficients proportional to $(1-y)^3$ and $e^{i\theta}(1-y)^2$. The normalization is $\sqrt{2772}$. Direct integration gives $R(0)=(119-47\cos\theta)/65$. Choose the existing real release with $\theta=\pi$, zero charge density, zero initial electric current and zero Maxwell data. Follow the **massless free** equation to isolate the motion provided by this preparation. Its seven occupied frequencies were identified in the [radial study](radial_induction_feedback.md). They include negative frequencies. The physical preparation and its selection remain unresolved.

On polynomial rows $u,d$ of degrees at most three and two the spatial operator is
$$
 H(u,d)=\left(\tfrac{13}2u-2[(6z-y)d+t d'],\ 2u'-\tfrac{11}2d\right).
$$
The space closes exactly. For each doubled frequency $q$ in $(-23,-19,-15,13,17,21,25)$, apply the projector $\prod_{p\ne q}(2H-p)/(q-p)$ to the real initial polynomial. Integrating the products with the displayed matter weights and combining both orders of each pair gives an exact cosine polynomial $\sum_{k=0}^{12} r_k\cos(2k\tau)$ in optical time. The [record](../artifacts/systems/opposing_current.json) stores the rational coefficients.

| Free release | $R$ |
|---|---:|
| Launch | $166/65$ |
| Halfway through the period | $-1537366/495495$ |
| Full period $\pi$ | $166/65$ |
| Period mean | $-8735887/19819800$ |

At launch $\dot R=0$ and $\ddot R=5424/65>0$. These two derivatives also hold in the [fixed optical Maxwell evolution](../src/bhsm/systems/selection_radial.py) at the original mass. The real initial column has imaginary first derivative, so the first density derivative vanishes. The potential and its first time derivative vanish for both Maxwell components. The mass mixes the two mass legs, acts identically on the spin rows and anticommutes with the massless free Hamiltonian. In the second derivative the two mass-squared terms cancel by normalization and the mixed terms vanish by orthogonality of the legs. This argument covers the initial derivatives only.

The source can start with zero electric current and develop the other sign during free propagation. It also comes back. A nonzero average of a held-source reading cannot by itself establish persistent circulation, an energy supply or attraction in the coupled system.
