# What must magnetic grounding do for a growing distortion?

[Grounding study](BHSM_GROUNDING.md) · [Original balance](seed_balance.md) · [Calculation](../src/bhsm/systems/grounding_stability.py) · [Tests](../tests/test_systems_grounding_stability.py)

**Draining disturbance energy can leave the distortion growing.** The central tube has negative curvature energy in its first angular modes. A temporary connection must deliver work with the right timing to place the tube on a bounded trajectory. A permanent connection can instead retain a restoring force after motion stops. A response that relaxes completely leaves a growing mode in the passive scalar comparison below.

The main tests assume a connection acts through a projected wall acceleration $f$. One ideal control also grants access to the entire incoming sky. The [returning optical paths](forward_tube.md) and their original reflection law are unchanged. A changed topology could also prepare an incoming population, alter the paths or change the reference surface. Such changes require a new balance. The numbers are dimensionless perturbation coefficients, with no assigned magnetic field strength, material or electron scale.

## A temporary contact must deliver energy

Use one real first harmonic of either axis, initially $q=1$, $v=\dot q=0$, with zero initial radiation perturbation $F$. The result scales linearly in displacement for forces and quadratically for work. From the [saved projection](seed_balance.md#the-exact-condition-for-bounded-motion),

$$
 \mathcal E=(v^2-2q^2+\lambda\|F\|^2)/2,\qquad
 \dot{\mathcal E}=vf,\qquad
 \dot M=rM-rf,\qquad M(0)=-2.
$$

Here $r>0$ is the original growth rate, $M$ the mismatch with the decaying solution and $\lambda$ the intensity per tension. For a passive connection with storage $U\ge0$ and cumulative loss $L\ge0$ (including power radiated away), write $\dot U+\dot L=-vf$. Then

$$
 q^2=1+(v^2+\lambda\|F\|^2)/2+U-U(0)+L.
$$

An initially empty store implies $|q|\ge1$. If the added force ends at $T$, subsequent boundedness is equivalent to $M(T)=0$. On that subspace $\mathcal E(T)\ge0$, whereas $\mathcal E(0)=-1$. Thus

$$
 \int_0^T vf\,dt=1+\mathcal E(T)\ge1,\qquad
 U(0)\ge1+U(T)+L(T).
$$

These are necessary energy budgets. Radiation leaving the comparison increases the required initial store. An initially stressed magnetic field can have such a store. The sign and timing of its force remain essential.

For a force confined to $[a,a+b]$ the exact target is $r\int e^{-rt}f(t)\,dt=-2$. Thus the minimum possible peak magnitude is $2e^{ra}/(1-e^{-rb})$, attained by a constant inward force. If one additionally requires **zero signed impulse on this harmonic**, the sharp peak becomes

$$
 \frac{2e^{ra}}{(1-e^{-rb/2})^2}.
$$

Subtract the midpoint weight $e^{-r(a+b/2)}$ from the kernel. The constraint makes this subtraction free. The remaining weight is positive in the first half and negative in the second. Using the full inward force first and equal outward force second saturates the absolute integral bound. Global momentum balance alone does not impose this extra requirement on an individual Fourier component.

## Waiting cannot reduce the minimum work of one kick

Let $v_-$ be the free speed just before a single impulse at time $T$. In the ideal impulse limit $q,F$ are unchanged in the energy norm. The change of $M$ is $-r\Delta v$. Therefore the unique kick producing a bounded free trajectory and its work are

$$
 \Delta v=-2 e^{rT}/r,\qquad
 W=v_-\Delta v+\tfrac12(\Delta v)^2\ \ge\ 2/r^2 .
$$

To prove the bound let $H(t)$ denote free evolution from the unit speed state $e_v=(0,1,0)$. Its energy is $1/2$ and its mismatch is $-r e^{rt}$. The state $H(t)-e^{rt}e_v$ has zero mismatch at that instant. Its energy must be nonnegative, giving $1+e^{2rt}-2e^{rt}v_H(t)\ge0$. Hence $v_H(t)\le\cosh(rt)$. The time derivative of the free unit displacement solution starts at $2e_v$ and evolves by the same equations. Equivalently, integrate $2H$ in time and add the initial displacement state. This gives $v_-=2q_H(T)\le2\sinh(rT)/r$. Substitution proves the work bound with equality at $T=0$. The stronger bound applies to a single kick. A distributed force has the separate budget above.

## If the connection can also prepare the sky

An ideal control can jump both the velocity and the entire radiation state at fixed displacement. Write $w=(v,\sqrt\lambda F)$ and $w_D=(-r,\sqrt\lambda D)$ with the [decaying sky](seed_balance.md#the-exact-condition-for-bounded-motion) $D$. Its normalization gives $\|w_D\|^2=2$. Just before intervention at $T$, let $a=e^{rT}$. The mismatch $-2a$ and energy $-1$ give

$$
 w=(q-a)w_D+z,\qquad z\perp w_D,\qquad
 \tfrac12\|z\|^2=q^2-1-(q-a)^2=2a[q-\cosh(rT)].
$$

Thus **the free launch obeys $q(T)\ge\cosh(rT)$**. A combined jump $h=(\Delta v,\sqrt\lambda\,\Delta F)$ must satisfy $\langle h,w_D\rangle=2a$. Two optima differ.

* The smallest change in norm is $h=a w_D$ with $\|h\|=\sqrt2\,a$. This leaves $z$ intact and needs net work $1+\|z\|^2/2$.
* The least net work is exactly one, achieved by $h=q w_D-w=a w_D-z$. The resulting state $q(1,-r,D)$ decays exactly. Its required jump norm is $\sqrt{2a^2+\|z\|^2}$.

At release the two choices coincide. A unit net work budget assumes exact recovery of any removed energy. The growing norm shows how demanding a late correction becomes. Instantaneous control over rays already in flight exceeds what a local reconnection at the surface can be assumed to do. This comparison sets an ideal target for a causal preparation during formation.

## What a persistent connection must retain

Separate a spring anchored at $q=0$ from a load with memory. In Laplace variables take

$$
 \hat f=-\kappa\hat q-Z(s)\hat v,\qquad \hat v=s\hat q-1.
$$

Use a causal, linear, time-invariant passive residual initially at rest. Assume a scalar positive-real impedance $Z$, real on the positive axis, with $\lim_{s\downarrow0}sZ(s)=0$. Any retained spring has been counted in $\kappa\ge0$. Its initial energy is $\kappa/2$ on this launch. The velocity response $Y$ of the returning sky, from the two flight times $T_e$ and advances $\theta_e$, is

$$
 Y(s)=8\int_+\mu^3\sum_e
 \frac{\sinh(sT_e)}{\cosh(sT_e)-\cos\theta_e}\,d\nu,\qquad s>0 .
$$

For the first harmonics, unit return phase is a set of zero angular measure. Each summand times $s$ is bounded by $s+2/T_e$, integrable with the crossing weights at small $s$. Hence $sY(s)\to0$ even with arbitrarily many returns. The displacement must satisfy

$$
 D(s)\hat q=s+\lambda Y(s)+Z(s),\qquad
 D(s)=s^2-2+\kappa+s[\lambda Y(s)+Z(s)].
$$

* For $\kappa<2$, $D(0^+)<0$ and $D(r)=\kappa+rZ(r)\ge0$. There is a positive real zero at $s_*\le r$. The numerator there is $(2-\kappa)/s_*>0$. A bounded displacement would have a finite Laplace transform there, a contradiction.
* At $\kappa=2$ the unprepared static displacement persists exactly. This is neutral and gives no return to the reference shape.
* For $\kappa>2$, the energy including the spring and passive residual bounds $(v^2+(\kappa-2)q^2+\lambda\|F\|^2)/2$ for all times. This proves boundedness in the tested sector. It does not establish attraction or control of the size mode.

The positive real zero in the first case is unique. For any real scalar positive-real function $Z$, $|sZ'(s)|\le Z(s)$ on the positive axis. Indeed map the right half plane to the disk about $s$ by $w=(z-s)/(z+s)$, and apply the same map about $Z(s)$ to the output. The resulting disk map fixes zero, so its derivative there has modulus at most one. The identically zero case is immediate. Consequently $sZ(s)$ is nondecreasing. The same argument applies to $Y$, as its complex continuation is a positive sum of $(1+p)/(1-p)$ with $p=e^{-zT_e-i\theta_e}$ and $|p|<1$ in the right half plane. The term $s^2$ makes $D$ strictly increasing.

For reciprocal loads on several identical first harmonics the negative sign of any eigenvalue of the retained stiffness minus $2I$ similarly gives a crossing. On the real axis the symmetric dispersion matrix is positive semidefinite by $r$ and has a negative direction near zero. Choosing the initial displacement along a null vector at a positive crossing gives a nonzero numerator projection there. A stiffness strictly above $2I$ gives the same energy bound. Nonreciprocal couplings such as a gyroscopic torque require their own analysis.

## Costs from the saved launches

Read the [saved rates](../artifacts/systems/forward_pressure.json) and [pre-contact speeds](../artifacts/systems/seed_flow.json) without advancing the previous histories. The two peak columns use the full time window from 0 to 4. The last column is the required $\kappa+sZ(s)=2-s^2-\lambda sY(s)$ evaluated at $s=r/2$. It tests slowing growth to half speed, which still leaves instability.

| $\lambda$ | Peak | Peak with zero impulse | Least work of one kick | Kick work at 4 | Response at half rate |
|---:|---:|---:|---:|---:|---:|
| 1 | 2.1435 | 3.6395 | 4.3761 | 548.823 | 0.96954 |
| 4 | 4.3469 | 28.4326 | 84.2303 | 281.133 | 0.91269 |
| 16 | 15.8776 | 471.9059 | 1765.4042 | 2309.743 | 0.97718 |

The new response integral changed by less than $3.0\times10^{-6}$ between 192 and 384 polar nodes, each with four times as many azimuths. This checks resolution. The work inequalities and stiffness threshold are analytic. None of these comparisons selects a physical load or establishes that reconnection supplies it.
