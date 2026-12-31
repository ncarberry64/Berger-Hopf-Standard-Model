# Where the directional pressure goes during a disturbance

[Parent response](BHSM_PARENT_RETURN.md) · [Prepared rotation](mixed_induction.md) · [Earlier tensor equation](induction_shear.md) · [Calculation](../src/bhsm/systems/return_shear.py) · [Tests](../tests/test_systems_return_shear.py)

**The directional pressure can move the supporting geometry and transfer energy to it. The deformation then gives most of that energy back.** At six rotations, allowing the parent shape to respond improves both field strengths to first order relative to replaying the undisturbed shape. At that same instant the fields deviate further from their original right angle. Shape response alone gives no evidence for permanent absorption.

This is the invariant trace-free part of the [four-dimensional metric comparison](axis_gravity.md). Its spatial metric describes the spacetime differential. The parent’s underlying pure-energy geometry has no metric assigned here. Hold the radius, scalar and other stress increments fixed. Use the extended relative occupation, time $\tau$ and units of [the saved rotation](mixed_induction.md). No value is assigned to $\gamma=\kappa R/V$. All response coefficients below are derivatives at zero coupling.

## Start from the support needed before disturbance

Let the metric change by $2h$ in fractional units and write $h=\gamma X$. The [linearized shape equation](induction_shear.md#the-angular-stress-selects-the-deformation) is
$$
 X''+8X=\Pi,\qquad \Pi=(VR\,T^{ij})^{\rm TF}.
$$
The axial result extends to all invariant traceless symmetric matrices by rotating the axis and taking linear combinations. They are divergence-free on the comparison slice. Use the fixed frame, with $Q=zz^T-I/3$, $D=xx^T-yy^T$ and $S=xy^T+yx^T$. Write $D(t)=D\cos(2\Omega t)+S\sin(2\Omega t)$. These axes are spatial and $Q$ here is a tensor. The charge matrices below have indices $Q_i$.

For the undisturbed rotating field the exact trace-free pressure at order zero and a particular periodic shape are
$$
 \Pi_*=A Q+C D(\tau),\qquad
 X_*=\frac{A}{8}Q+\frac{C}{8-4\Omega^2}D(\tau),\quad
 A=4Nr^2,\quad C=Nr^2(\Omega^2-4),
$$
where $r,\Omega$ are the stored orbit amplitude and frequency, $N=32\pi^2$. The coefficient of $Q$ in $X_*$ is **0.24960577**. The coefficient of $D(\tau)$ is **−0.00039330**. Curvature carries the mean directional load. The small rotating load also involves acceleration. Since $X_*':\Pi_*=0$, this particular motion takes no power. Omitting the free shape oscillation specifies the preparation. Releasing a shape initially held at zero would add a different transient.

## Predict the transfer time and test it with the responding current

At launch use exactly the same shear and rate as in the preparation. Apply the saved reciprocal change $a\to k a,\ p\to p/k$, $k=1\pm0.01$, to the connection and its scaled canonical momentum. Keep the occupied states fixed at launch. Write $Y=X-X_*$ and $\delta\Pi=\Pi-\Pi_*$. The response is
$$
 Y(t)=\int_0^t\frac{\sin[\sqrt8(t-s)]}{\sqrt8}\delta\Pi(s)\,ds .
$$
A useful check sets the current to zero and the free frequency to 2, for timing only. Then $a=r(k\cos2t,k^{-1}\sin2t,0)$ and $p=a'$. The transverse load stands still in the fixed frame even though the fields rotate. The free pressure increment is
$$
 \delta\Pi=2Nr^2[(k^2+k^{-2}-2)Q-(k^2-k^{-2})D].
$$
The transverse part starts at first order in the disturbance and the axial change starts at second order. For this constant load the energy of the change in shape divided by $\gamma$ is $\|\delta\Pi\|^2(1-\cos\sqrt8t)/8$. It peaks at $\pi/\sqrt8=1.110721$ and vanishes at $2\pi/\sqrt8=2.221441$. These times fix the windows to test with the live current. No timing or damping is fitted.

For the charged state evaluate
$$
 \Pi=\left[-a_{(i}J_{j)}-N(p_i p_j+4a_i a_j)\right]^{\rm TF}
$$
with the evolving current and the same charged Hamiltonian as at the checkpoint. Parent energy to this order is $\gamma F(X)$ with $F(X)=(X':X'+8X:X)/2$. The two relevant quantities obey
$$
 F(Y)'=Y':\delta\Pi,\qquad
 F(X)-F(X_*)=F(Y)+X_*':Y'+8X_*:Y.
$$
The first energy is nonnegative. The second includes interference with the prepared motion and is the actual change in the tensor energy relative to that preparation. Its derivative is $Y':\Pi+X_*':\delta\Pi$. The first term measures the work due to the change in shape at the disturbed source. The second term accounts for the changed pressure acting on the original shape motion.

| Launch change | Event in $F(Y)$ | Time | $F(Y)/\delta{\cal H}$ | $[F(X)-F(X_*)]/\delta{\cal H}$ |
|---|---|---:|---:|---:|
| +1% | First peak | 1.111198 | 1.999170 | 2.274933 |
| +1% | First low | 2.222014 | 0.000052 | 0.050343 |
| −1% | First peak | 1.111190 | 1.999222 | 2.388353 |
| −1% | First low | 2.222004 | 0.000052 | −0.049217 |

**Multiply the last two columns by $\gamma$** for the leading fractions of the saved initial excess $\delta{\cal H}$ transferred. These numbers cannot be extrapolated to large coupling. The axial share of $F(Y)$ at the first peak is below 0.004% for both disturbances. The negative entry signifies a small net loss from the prepared tensor sector. The total tensor energy stays positive. At the six-turn endpoint, the net coefficients are back up to 2.389077 and 2.235273. A single observation of energy in the parent would miss this repeated exchange.

## Check the return of work to the charged state

Compare a shape driven by the actual pressure with a replay of $X_*$ at the same disturbed launch. Both evolutions keep the electric source live. The difference in first variations depends only on $Y$. In canonical coordinates the Hamiltonian change at fixed data is $-Y:\Pi$ per unit $\gamma$. In the symmetric orthonormal frame the spin connection scalar has zero first variation for this traceless strain, and a frame rotation from noncommuting strain rates begins at quadratic order. The electric momentum agrees with $a'$ at zero coupling. With $u,v,L$ denoting differences of first variations of $a,p,\Delta$, one obtains
$$
 \begin{aligned}
 u'&=v+2Yp,\qquad v'=-4u-8Ya+(\delta J-YJ)/N,\quad \delta J_i=-\mathrm{Tr}(LQ_i),\\
 iL'&=[H,L]+[(u-Ya)\cdot\mathbf Q,\Delta].
 \end{aligned}
$$
All three start at zero. The matter and electromagnetic response must satisfy
$$
 \mathrm{Tr}(LH)-J\cdot u+N(4a\cdot u+p\cdot v)-Y:\Pi
 =-\int_0^t Y':\Pi\,ds .
$$
The pressure term enters once. The checks verify this identity separately from the total parent energy change. No extra dissipative force enters the variation.

In the orthonormal frame the differences of first variations of $B/2$ and $-E$ are $u+Ya$ and $v+Yp$ in the positive handedness sector. The plus signs arise because a volume-preserving change of metric multiplies the magnetic flux vector and the canonical electric displacement by the spatial frame matrix. Compare lengths relative to $2r,\Omega r$ and use $\psi=\arcsin(-\widehat E\cdot\widehat B)$ to measure the departure from quadrature in radians.

| Quantity at six turns | +1% initial change, fixed support | Live minus replay per $\gamma$ | −1% initial change, fixed support | Live minus replay per $\gamma$ |
|---|---:|---:|---:|---:|
| Relative magnetic error | 0.009983 | −0.032217 | −0.009982 | 0.032732 |
| Relative electric error | −0.009883 | 0.032273 | 0.010083 | −0.032416 |
| $\psi$ | 0.001188 | 0.746691 | −0.001200 | −0.754219 |

The slopes isolate **feedback**. A full first-order history would also include the effect of the replayed shape on the disturbance. The errors in the table use zero coupling as the common reference. Matching the lengths would still leave the angle to correct.

## What happens to the twist

For any invariant electric one-form $U=u_i\omega^i$, irrespective of the positive spatial metric, $U\wedge d_{\rm space}U=2s\sum_i u_i^2\,\mathrm{vol}_0$. The sign is unchanged as long as the invariant field remains nonzero. The [six-turn lower bound](mixed_induction.md#continuous-bounds-between-samples) at zero coupling and continuous dependence on finite time give a nonzero neighborhood for smooth small deformations in this sector. No physical size of that neighborhood is claimed. Metric changes can alter twist density and the angle between fields while preserving handedness. Other spatial modes, material contact, localization, scalar and neutral responses and the remaining gravitational constraints require separate checks.

The first-order integration uses DOP853 with relative tolerance $2\times10^{-11}$, absolute tolerance $2\times10^{-14}$ and root bracketing within $0.2\pi/\sqrt8$ of the first two free extrema. The [tests](../tests/test_systems_return_shear.py) repeat at tighter tolerance, integrate the retarded kernel independently from the full stress, and compare the feedback with centered metric variations using two independent spinors. The reported extrema are numerical, with no claim of an interval enclosure.
