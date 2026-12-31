# The field remembers a displaced contact

[Restoration study](BHSM_RESTORATION.md) · [Original displacement](parent_support.md) · [Calculation](../src/bhsm/systems/induction_normal.py) · [Checks](../tests/test_systems_induction_normal.py)

**A displaced contact changes the field, and the field returns a delayed force.** In the fixed-cap linear model the return reduces the static restoring force by less than 6%. Its kinetic energy supplies positive inertia for slow changes. If the contact itself is treated as an algebraic constraint, a disturbance leaves a bounded oscillation of the field and the contact reading. There is no damping in this model.

## Which part is geometry?

Use the earlier signed depth $x$ from the median, $c=\cos x$, $s=\sin x$, with measure $dx/2$ on the reflected interval. The contact stays closed. The probability and the electric reading move together under $\partial_\epsilon x_\epsilon=\cos x_\epsilon$. For an even initial probability, $\langle\sec x_\epsilon\rangle=\langle\sec x\rangle\cosh\epsilon$. Hence the effective radius changes to $r\,\mathrm{sech}\,\epsilon$. At fixed canonical matter coordinates the curvature from the radius alone is the pressure trace $\Pi=-\partial_{\log r} H_m$.

This gives an instantaneous comparison for the [antipodal launch](BHSM_INDUCTION.md) **if** its entire intrinsic energy follows this same angular ruler. The archived trace gives $R_0 K_{\rm geom}=R_0\Pi_0=8.002110646$. This includes the intrinsic Gauss energy once. There is no extra electric force added to this number. The antipodal launch has zero spatial current initially and a nonzero spatial charge dipole. The next calculation concerns different compensated occupations with nonzero axial loads. Their field response cannot be assigned to that launch.

## The even background and the odd field

Continue the [stationary cap controls](joint_caps.md). Use the inherited $\Lambda=1-F^2$, $F=(2x+\sin 2x)/\pi$, $p=\Lambda c$, $\beta=15c\Lambda^2/(2\pi\zeta)$ and the [existing radial kinetic energy](electron_stability.md). The first change in the reading density is $\dot\beta=2s\beta-c\beta'$, odd by reflection. Put $f=\dot\beta/p$. In $L^2(p\,dx/2)$ use the positive odd operator
$$
 T=-p^{-1}\partial_x p\,\partial_x+4/c^2
$$
with zero median value and the finite-energy endpoint domain. There is no first-order coupling to even field, scalar or occupation changes. The old equilibrium field changes the curvature to $K=\Pi-\gamma H_2$, where $H_2\le0$ is the earlier second reading variation and $\gamma=\sum_i D_i^2/C_i$ uses the two neutral derivatives and their actual kinetic coefficients.

In time $\tau=t_{\rm proper}/R$, normalize the odd field perturbations by $\sqrt{C_i}$ and resolve them along the vector $D_i/\sqrt{C_i}$. Its unit direction selects a field $y$. The perpendicular component is a free positive wave. The quadratic energy in the coupled part is
$$
 2E_2=K\epsilon^2+2\sqrt\gamma\,\epsilon\langle f,y\rangle_p
       +\langle y,Ty\rangle_p+\|y'\|_p^2 .
$$
The prime on $y$ here denotes conformal time. The mixed derivative follows by varying the same projected reading in both arguments. Its sign is fixed by the matter coupling. The field therefore obeys $y''+Ty=-\sqrt\gamma f\epsilon$. The force required to maintain the displacement is $h=K\epsilon+\sqrt\gamma\langle f,y\rangle_p$, giving $E_2'=h\epsilon'$.

This mixed derivative is the mobile contact comparison from the earlier static test. It assumes this reading continues to hold during a perturbation. The underlying normal motion of the charged constituents, its kinetic law and any other induced current still need derivation.

## The causal response

For zero initial perturbation the force is
$$
 h(\tau)=K\epsilon(\tau)-\gamma\int_0^\tau
 \langle f,T^{-1/2}\sin((\tau-v)\sqrt T)f\rangle_p\,\epsilon(v)\,dv .
$$
Initial data add the ordinary free wave term. For squared frequency $z$ below the spectrum,
$$
 K(z)=K-\gamma\langle f,(T-z)^{-1}f\rangle_p,\qquad
 K(0)=K-\gamma H_1,\quad -K'(0)=\gamma\|T^{-1}f\|_p^2 ,
$$
where $H_1=\langle f,T^{-1}f\rangle_p$. Thus the static readjustment agrees with the saved result. The slow-response inertia is positive. In proper time its coefficient is multiplied by $R^2$. It measures the kinetic energy of the adjusting field alone.

The [earlier weight transformation](family_caps.md#why-the-radial-spectrum-needs-a-stronger-estimate) is even. On the odd subspace the same comparison polynomials have odd indices, starting at $n=1$ with eigenvalue $(n+1)(n+5)=12$. The bounded potential is greater than $-0.122$, hence $T\ge11.878$. The spectral theorem gives $0<-K'(0)\le\gamma H_1/11.878$ and, for $|z|<11.878$, a Taylor remainder bounded by $|z|^2[-K'(0)]/(11.878-|z|)$. A frequency obtained by extrapolating this expansion through a field resonance would be unjustified.

## Release a disturbance without adding a spring or a mass

If the contact has no independent kinetic term in this variation, set $h=0$ algebraically after release. The wave then has operator
$$
 A=T-(\gamma/K)|f\rangle\langle f|,\qquad
 A\ge(1-\alpha)T,\qquad \alpha=\gamma H_1/K.
$$
Indeed $|\langle f,y\rangle_p|^2\le H_1\langle y,Ty\rangle_p$. The [saved bounds](parent_support.md#a-positive-restoring-force-with-a-remaining-load) give $H_1<2.9$, $\gamma<0.0206 S^2$, $K\ge\Pi>2.99S$ and $0<S<3$. Consequently $\alpha<0.06$ and $A>11.16$. Every finite-energy odd perturbation stays bounded. Even with a separate positive normal kinetic term, the positive potential form would remain coercive in this sector. Its spectrum and release history would then differ.

Initially hold a static infinitesimal displacement $\epsilon_0$ until the field has the equilibrium data $y_0=-\sqrt\gamma T^{-1}f\,\epsilon_0$, $y'_0=0$. This is an initial preparation. Undamped propagation from arbitrary data need not settle there. After release, $T^{-1}f=(1-\alpha)A^{-1}f$ gives
$$
 \frac{\epsilon(\tau)}{\epsilon_0}
 =(1-\alpha)\frac{\gamma}{K}
 \langle f,\cos(\tau\sqrt A)A^{-1} f\rangle_p .
$$
Every spectral weight is positive. Their sum is $\alpha$, so the absolute response never exceeds $\alpha$. At zero plus it equals $\alpha$. The instantaneous change in the algebraically determined contact is a limitation of this constrained model. The field itself stays continuous. This is no claim of instantaneous particle motion.

| Saved cap load | Initial residual fraction | Fraction at $\tau=0.5$ | First squared frequency | Field inertia in cap time |
|---|---:|---:|---:|---:|
| Electron pair | 0.006653 | −0.001243 | 12.0252 | 0.001626 |
| Muon pair | 0.006641 | −0.001240 | 12.0253 | 0.001621 |
| Tau pair | 0.004701 | −0.000886 | 12.0481 | 0.000812 |
| Joint | 0.017955 | −0.003179 | 11.8925 | 0.011883 |

The rows use 16 odd functions and are numerical illustrations. The continuum lower bound and release ceiling precede that approximation. Independent integration of the reduced time equations checks energy and the spectral solution.

## Does the normal profile itself favor this displacement?

For either normalized half-density $g$ of the [oriented squared comparison](flow_normal.md), the inverse Jacobian along the displacement is $j=\cosh\epsilon+s\sinh\epsilon$. Transport gives $g_\epsilon(x_\epsilon)=\sqrt j\,g(x)$. The squared normal cost therefore changes by
$$
 N_\epsilon-N_0=\sinh^2\epsilon\int
 [\,g'^2+(s g'+c g/2)^2\,]\,dx/2 .
$$
The mixed term vanishes by parity. The dressed curvature is about $5.77113$. A positive energy derivative with respect to this normal cost would increase odd stiffness. No such coefficient was added. Normal broadening, the location of winding within the charge, and the missing pole stress remain independent tests. The constrained bound does not resolve them.
