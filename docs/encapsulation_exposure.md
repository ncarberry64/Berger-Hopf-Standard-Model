# Can changing contact during encapsulation correct the mass ratios?

[Encapsulation response](BHSM_ENCAPSULATION_RESPONSE.md) · [Earlier mass work](parent_mass_reference.md) · [Calculation](../src/bhsm/systems/encapsulation_exposure.py) · [Tests](../tests/test_systems_encapsulation_exposure.py)

**With the historical mean strength, fluctuations alone cannot reproduce both archived ratios.** Even allowing the mean to change, the original equal weighting of the internal directions would require some histories with at least 8.847 times the historical exposure. These bounds constrain a proposed response. They provide no physical pulse duration or probability law.

## Specify what is averaged

For a history let $U\ge0$ be its integrated exposure. In the earlier scalar suppression model, successive contacts with costs $N_f$ multiply, giving $\prod_i e^{-N_f U_i}=e^{-N_f\sum_i U_i}$. Simply subdividing one history leaves the [single-strength test](parent_mass_reference.md) unchanged. Here allow a positive average over histories with common probability weights, applied to the mass factors before comparison. Different phases, signed interference, different weights by family and kinetic effects fall outside this calculation.

For $N_f=q_H^2+j^2$, the electron, muon and tau costs are 18, 5 and 0. Write $z_e=E[e^{-18U}]$, $z_\mu=E[e^{-5U}]$ and $z_\tau=1$. Dividing the [Operation Muon comparison ratios](../artifacts/systems/operation_muon_family_pauli_20261215.json) by their corresponding tree ratios gives the required factors $e=0.96735290630$ and $m=0.98983034466$. These numbers enter only the tests below.

## Historical mean

Use the [archived candidate](BHSM_COMPLETION_GAP_CLOSURE_V2.json) $\eta_0=0.0020647284140193063$ as the mean. The [later projection audit](bhsm_eta_projection_no_overfit.md) downgraded its $8/9$ interpretation to a historical comparison. No projection or electromagnetic strength is inferred here.

For $c=(18/5)^2$, the function $c e^{-5u}-e^{-18u}$ has second derivative $324(e^{-5u}-e^{-18u})\ge0$. Jensen's inequality gives

$$
z_e-e^{-18\eta_0}\le c(z_\mu-e^{-5\eta_0}).
$$

Both target differences are positive. Their ratio is **38.02379**, above the ceiling **12.96**. At $z_\mu=m$ the largest allowed electron factor under this inequality is 0.96482445021, leaving at least **0.26137%** relative error. More generally, set $D=e-e^{-18\eta_0}-c(m-e^{-5\eta_0})$. If both fractional errors are bounded by $\epsilon$, then $D\le(e+cm)\epsilon$. Thus at least one relative error is at least **0.01832%**.

## Sharp bounds when the mean is free

The ratio $(1-e)/(1-m)$ is a weighted average of $R(u)=(1-e^{-18u})/(1-e^{-5u})$ with weights proportional to $1-e^{-5u}$. This function decreases strictly from $18/5$ to 1. In terms of $y=e^{-5u}$ it is the secant slope of the strictly convex function $y^{18/5}$ between $y$ and 1. Therefore the essential supremum of $U$ is at least the unique positive $r$ satisfying $R(r)=(1-e)/(1-m)$.

Define $p=(1-m)/(1-e^{-5r})$. The saved comparison gives $0<p<1$. Placing weight $p$ at $r$ and the rest at zero attains the peak bound and reproduces both factors by construction. It also minimizes the mean. To see this, choose $A,B$ so that

$$
F(u)=u-A(1-e^{-5u})-B(1-e^{-18u}),\qquad F(r)=F'(r)=0.
$$

The two equations are independent because $R'(r)<0$. The second derivative is a nontrivial sum of two exponentials with distinct rates and has at most one zero. Since $F(0)=0$ and $r$ is a double zero, Rolle's theorem counting multiplicities excludes another zero or a higher multiplicity. The function is positive for large $u$ and keeps its sign across $r$. Hence $F(u)\ge0$ for $u\ge0$. Taking expectations gives $E[U]\ge A(1-m)+B(1-e)=pr$.

| Quantity | Extremal value | Relative to historical mean |
|---|---:|---:|
| Minimum peak $r$ | 0.01826765133 | 8.847484 |
| Minimum mean $pr$ | 0.00212823277 | 1.030757 |

The extremal weight $p=0.11650281$ describes equality in this mathematical bound. The moving parent has yet to supply a distribution. The calculation brackets $x=e^{-r}$ by rational bisection of $1-x^{18}=(1-e)(1-x^5)/(1-m)$ on the interior of $(0,1)$. It bounds $-\log x$ with 24 terms in $1-x$ and a geometric remainder. Decimal intervals cover arithmetic on the recorded inputs. They exclude experimental and model uncertainties.

## A different weighting of internal directions

The [charged stiffness audit](charged_stiffness_action_selector_v1.md) also considers $N_f=q_H^2+\rho j^2$. At $\rho\ge2$ the cost ratio $(9+9\rho)/(1+4\rho)$ is at most three. On every history the electron factor is then at least the cube of the muon factor. Averaging and convexity imply $z_e\ge z_\mu^3$ even for varying $\rho\ge2$. At the archived muon ratio this requires $z_e\ge0.96980024788$, exceeding the target by **0.25299%**. The tangent to the cube at $m$ gives a lower bound $(m^3-e)/(e+3m^3)$ on the larger relative error, at least **0.06312%**. This excludes that range for the assumed positive average without selecting any alternative stiffness.
