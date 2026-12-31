# One interaction in six experiments

[System result](BHSM_WEAK.md) · [Weak matching](weak_matching.md) · [Finite surface](weak_levels.md) · [Calculation](../src/bhsm/systems/weak_rates.py) · [Spin tests](../tests/test_systems_weak_rates.py)

Take the [intrinsic doublet](../theory/ae31_c2_intrinsic_m4_lepton_action.md), canonical external states, two massless distinguishable neutral species and a local tree contact interaction. Here the external particles move freely in a flat continuum. Momentum transfers must be small enough for the coefficient of the contact to be constant. The error in that physical approximation is unknown. The compact history and the actual charged propagator need separate tests.

## From the action to a pair of measurements

Let the heavy and light charged states have masses $M=Y_h v/\sqrt{2}$ and $m=Y_l v/\sqrt{2}$. Use $P_L=(1-\gamma_5)/2$ and a real pair coefficient $C$. At the retained single-doublet value $Cv^2=2$, so $CM^2=Y_h^2$. A common change of $v$ changes the mass and weak strength together. Their product in this expression stays fixed. The historical shape in the [saved baseline](../artifacts/systems/baseline.json) carries a charge anchor. No measured lepton masses, widths, mixing entries or new calibration enter here.

Take $h(P)\to l(k)+\nu_h(n)+\bar\nu_l(a)$. The current product is
$$
 C[\bar u_n\gamma^\alpha P_L u_P][\bar u_k\gamma_\alpha P_L v_a].
$$
Average the charged parent spin and sum the final spins. With signature $(+---)$, contracting the two chiral traces gives
$$
 \overline{|\mathcal M|^2}=8C^2(P\cdot a)(k\cdot n)
   = 2 C^2(M^2-s_{12})(s_{12}-m^2),\qquad s_{12}=(k+n)^2 .
$$
The calculation tests the traces with explicit four by four matrices. Chiral projections remove the explicit mass products. The charged masses remain in the allowed energies. The two neutrino spin sums each contribute one helicity after projection. If one replaces the two weak flavors by complete orthonormal massless neutrino triplets with unitary mixing, each inclusive squared row sums to one. In the collision the incident neutrino is prepared as the specified weak flavor. Incomplete triplets, propagation between source and collision or a nonunitary map require separate factors.

Set $r=m^2/M^2$ and $x=s_{12}/M^2$. The [three-body integrator](../src/bhsm/interface/universal_decay_collision.py) supplies the factor $(1-x)(x-r)/x$ after extracting the dimensional scale. The spin trace is independent of the pair angle. Hence
$$
 f(r)=12\int_r^1 \frac{(1-x)^2(x-r)^2}{x}\,dx
     =1-8r+8r^3-r^4-12r^2\log r,\qquad
 \frac{\Gamma_{hl}}{M}=\frac{(CM^2)^2}{1536\pi^3}f(r).
$$
At zero daughter mass $f=1$. Near threshold, expanding $1/x$ about one gives the positive series $\sum_{n\ge0}24(1-r)^{n+5}/[(n+3)(n+4)(n+5)]$. These are partial widths. Other channels, radiative terms, binding effects and unstable-particle definitions remain outside the approximation.

Cross to $\nu_h(n)+l(k)\to h(P)+\nu_l(a)$. Average only the initial charged spin. The same trace now gives $2C^2(s-M^2)(s-m^2)$ at $s=(n+k)^2>M^2$. The ratio of outgoing to incoming momenta is $(s-M^2)/(s-m^2)$. For $u=s/M^2$ the angular integral gives
$$
 M^2\sigma=\frac{(CM^2)^2}{8\pi}\frac{(u-1)^2}{u},\qquad
 \frac{M^2\sigma}{\Gamma_{hl}/M}=\frac{192\pi^2(u-1)^2}{u f(r)} .
$$
This last relation survives an unknown common coefficient for that pair. A failure could signify momentum dependence, different external preparation, other channels contributing to the selected final state or a breakdown of the assumed current structure. It does not isolate which one.

## Outputs of the retained family weights

The probe $u=2$ keeps the same dimensionless kinematics. The incoming energy changes between parents. The outputs use the printed twelve-significant-digit weights as inputs.

| Transition | $f(r)$ | $\Gamma_{hl}/M$ | $M^2\sigma$ at $u=2$ |
|---|---:|---:|---:|
| Muon to electron | 0.999804159 | $2.850685\times10^{-18}$ | $2.701502\times10^{-15}$ |
| Tau to electron | 0.999999293 | $2.189143\times10^{-13}$ | $2.074175\times10^{-10}$ |
| Tau to muon | 0.972007888 | $2.127866\times10^{-13}$ | $2.074175\times10^{-10}$ |

The tau partial-width ratio, muon channel over electron channel, is **0.972008575**. The corresponding crossed cross sections agree exactly in this limit. The daughter mass enters the two calculations differently. For the common electron channel the tau-to-muon partial-width ratio is about $1.27830645\times10^6$. This includes the extra parent mass factor when comparing widths. A lifetime ratio requires total widths.

Independent phase space quadrature agrees with the closed forms to relative discrepancies below $10^{-8}$ for widths and $10^{-12}$ for collisions on these inputs. These are numerical checks. There is no estimate of physical uncertainty and no comparison with observations.

## What six matches would leave undetermined

Under the positive real static assumptions of [the matching calculation](weak_matching.md), write $v^2P=2\mathbf1\mathbf1^T+D$, with $D$ positive semidefinite. Every measured pair above has different family indices. The three inverse reactions repeat those entries. Even exact agreement with all six rates leaves all three self-couplings untested.

The [explicit example](../src/bhsm/systems/weak_inverse.py) takes the reduced Hessian $\operatorname{diag}(1/4,1,1,1)$ and appends three orthogonal unit rows to the common unit source column. Then $D=I/2$. All six rates agree with the single-doublet values while each normalized self-coupling is $5/2$ instead of $2$. Even one extra direction can hide a change of one self-coupling. Conversely, knowing all three self-couplings are exactly $2$ forces $D=0$ by the Gram inequality.

If all three **signed** transitions fall below $2$ by the same $\delta>0$, evaluating the quadratic form on the ones vector gives $\operatorname{tr}D\ge 6\delta$. The three residual source rows $(1,-1,0),(0,1,-1),(-1,0,1)$ saturate it at $\delta=1/2$. Absolute rates alone do not determine these signs. The witnesses test identifiability and introduce no new BHSM modes. A physical calculation must supply the source rows, propagator and all direct terms before using any such inference.
