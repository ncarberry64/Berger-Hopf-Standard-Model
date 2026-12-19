# Can the responding background bind a detached charged state?

[Study](BHSM_KNOT_RESPONSE.md) · [Earlier support inequality](detached_surface.md) · [Numerical bounds](../src/bhsm/systems/knot_binding.py) · [Independent checks](../tests/test_systems_knot_binding.py)

**Even complete cancellation of electric repulsion is insufficient in the saved radial scalar comparison.** The following test permits arbitrary spatial shapes, spin directions and both Dirac components. It requires no sign for the denominator used in the old upper-spinor calculation. It concerns a flat static reduction with direct classical sources. It neither treats a physical vacuum subtraction nor excludes a host that supplies attraction or additional stress.

## A common law with the original couplings

Take the real radial part $H^0=H/\sqrt2$ of the [intrinsic scalar and charged action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) on its nonnegative branch, with $H\to v>0$. Fix one occupied family at a time with $g=Y_f/\sqrt2$, $m=gv$. Let $\psi=(u,w)$ be a normalized stationary spinor in $H^1(\mathbb R^3)$, $n=\psi^\dagger\psi$, $s=\psi^\dagger\beta\psi$ and $\mathbf j=\psi^\dagger\boldsymbol\alpha\psi$. The natural-unit equations for the retained fields are

$$
 [\boldsymbol\alpha\cdot(-i\nabla-\mathbf b)+\beta gH+V]\psi=E\psi,\qquad
 [-\Delta+\lambda_H H(H+v)]\,(v-H)=g s .
$$

Here $V=q\Phi$, $\mathbf b=q\mathbf A$ vanish at infinity. With $G=1/(4\pi|X|)$, $U=G*n$, $A=q^2/Z$, static direct Maxwell response gives $V=A U$, $\mathbf b=A G*\mathbf j$ in Coulomb gauge for stationary conserved current. Since $|\mathbf j|\le n$, both are bounded in magnitude by $A U$. We allow **any** fields satisfying those two bounds, including zero residual electric field. Only this one spinor drives the scalar equation. Compensation that also sources the scalar, a different kinetic map or a rotating neutral phase needs its own analysis.

## A shape-independent necessary condition

Put $P=\|\nabla\psi\|_2$, $d=g(v-H)$. Positivity of the scalar potential in the equation for $v-H$ gives $|d|\le g^2 U$ by comparison with $\pm g U$. Also $4\pi\sup U\le P$. To see this, integrate $\nabla\cdot\widehat r=2/r$ against $n$ about any center and use Cauchy–Schwarz with $\|\psi\|_2=1$. Smooth cutoff and approximation extend the bound to $H^1$.

For $0\le E\le m$, let $P_0=\|(E-m\beta)\psi\|_2$. The free spatial Dirac operator has norm $P$ on $\psi$. The triangle inequality and the three field bounds give

$$
 (1-b)P\le P_0\le 2m,\qquad b=\frac{2A+g^2}{4\pi}.
$$

Write $r=A/[2\pi(1-b)]$ and $\eta=g^2/[2\pi(1-b)]$. Then $\|V\|_\infty\le rm$, $|H/v-1|\le\eta$. Use $b<1$, $2r<1$, $\eta<1$ below. Taking the real part against $\beta\psi$ eliminates the entire magnetic and derivative term by anticommutation. This yields

$$
 L=(m-E)\|u\|^2+(m+E)\|w\|^2
   =\int(d n-Vs),\qquad L\ge P_0^2/(2m).
$$

**With residual repulsion.** If $V\ge f A U$ for a constant $f\ge0$, then $s=n-2|w|^2$ implies
$(1-2r)L\le(g^2-f A)\int nU$. A normalized localized state has $P>0$ and $L>0$. Thus $f<g^2/A$ is necessary for every positive scalar quartic. It is a condition on a pointwise lower bound, not an estimate of how much charge is missing.

**Even with perfect neutralization.** The scalar operator now dominates $-\Delta+\mu^2$ with $\mu=v\sqrt{\lambda_H(1-\eta)(2-\eta)}$. Comparison gives $|d|\le g^2 G_\mu*n$ with $G_\mu=e^{-\mu|X|}G$. The maximum of $t e^{-t}$ is $1/\mathrm e$. Integration of $\nabla\cdot(\widehat r/r)=1/r^2$ against $n$ gives $\int n/r^2\le4P^2$ by the same Cauchy argument. Hence $\sup |d|\le g^2 P^2/(\pi\mathrm e\mu)$.

For $V_-=\max(-V,0)$ the electric term is at most $\int n V_-+rm\|w\|^2$. The resulting bound is

$$
 \boxed{\int n V_-\ \ge\
 \left[(1-r)(1-b)^2-
 \frac{2g^3}{\pi\mathrm e\sqrt{\lambda_H(1-\eta)(2-\eta)}}\right]
 \frac{P^2}{2m}.}
$$

This applies to the relativistic equation. $P^2/(2m)$ is just the unit used to report the requirement. Whenever the bracket is positive, $V\ge0$ is impossible. The derivative and magnetic estimates use the same state as the scalar.

## Apply only the saved controls

Use $A=1/16$ from the [structural comparison](hopf_zero.md) and $\lambda_H=1/8$ from the [shared scalar study](shared_higgs.md). The coefficients were not fitted to bind a state.

| Slot | Necessary upper threshold on $f$ | Quartic above which the bracket is positive | Required attraction in units of $P^2/(2m)$ at the control |
|---|---:|---:|---:|
| Electron | $7.220\times10^{-11}$ | $2.676\times10^{-36}$ | 0.97036 |
| Muon | $2.948\times10^{-6}$ | $1.822\times10^{-22}$ | 0.97036 |
| Tau | $8.169\times10^{-4}$ | $3.876\times10^{-15}$ | 0.97035 |

The [record](../artifacts/systems/knot_response.json) also uses the previous ordinary electromagnetic comparison $A=0.09170123683$. For both choices a rational outer check with $g<0.0072$, $1/16\le A<0.092$ gives a bracket above 0.95 at the quartic control. The sign exclusion holds throughout those boxes for $\lambda_H>5\times10^{-15}$. A lower quartic makes this estimate less decisive. It does not itself establish binding.

The necessary attraction could come from surrounding charge or a different response outside this comparison. Any such contribution must be solved with the support carrying the compensating momentum. The [orientation test](knot_stability.md) asks what still has to be stabilized even if the density can be held.
