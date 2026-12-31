# What comes back when the current is restored?

[Moving response](BHSM_MOVING_RESPONSE.md) · [Two launches](response_flight.md) · [Calculation](../src/bhsm/systems/response_recovery.py) · [Checks](../tests/test_systems_moving_response.py)

**We can cancel three responses at one instant while the pressure and field still carry the disturbance.** This test uses deliberately applied probes to find what can be restored. It gives no mechanism for the parent to choose these corrections on its own.

## A forward and backward experiment

Apply a small magnetic pulse at 1156. Relative to the unperturbed trajectory, let $y$ be the vector of changes at 1158 per unit initial pulse area. At 1157 allow a second pulse. Let $K$ be its measured response at 1158. The first two inputs are degree-zero and degree-two exchanges. The third, when allowed, is a magnetic input. Each exchange combines the two charged vertices, $u_{fk}=a_k+t_f b_k$. Each preparation initially has independent choices of the effective areas.

To first order the final change is $y+Ku$. The second response is evaluated along the unforced history. Changing the evaluation point by the first disturbance gives a second-order term. This use of superposition still includes the disturbed incoming history in $y$.

We ask first for the two scalar readings $S_0,S_2$ to return, and then also the current $J$. Take $n=2$ or 3, let $C$ be the leading $n$ by $n$ block of $K$, and $d^T$ the next output row restricted to these inputs. The unique correction and the next remaining signal are

$$
 u=-C^{-1}y_{1:n},\qquad r=y_{n+1}-d^TC^{-1}y_{1:n}.
$$

The combination $(-d^T C^{-1},1)$ annihilates every allowed late response. A nonzero $r$ excludes simultaneous restoration of all $n+1$ readings with these inputs. Dividing $|r|$ by the sum of absolute coefficients gives the least possible maximum absolute error in the stated optical coordinates. This last size depends on units. The zero test does not.

## Two scalar readings restored at 1158

| Trial | Effective uniform area | Effective degree-two area | Current before correction | Current after correction |
|---|---:|---:|---:|---:|
| Electron | +0.000246 | −0.000831 | +0.020861 | +0.020861 |
| Muon | +0.016600 | +0.038570 | +0.023917 | +0.024814 |
| Tau | +0.263274 | −0.014288 | +0.037206 | +0.045016 |

The unrounded residuals are nonzero for all three. The two scalar inputs alone cannot restore the three readings in this experiment. In the electron case the current change actually increases by about 0.00025%.

A second constraint asks for the same late auxiliary and intrinsic profiles on all three preparations. With the original weights, each effective area would have to obey

$$
 u_\mu=(1-w)u_e+w u_\tau,\qquad w=(t_\mu-t_e)/(1-t_e).
$$

The two endpoint corrections imply a muon degree-two area of **−0.001636**, while the muon calculation requires **+0.038570**. Their difference 0.040206 forces an error of at least 0.020103 in some effective area even if both endpoints move, since the absolute interpolation coefficients sum to two including the muon. This minimum is attained by shifting both endpoints by half the difference and the muon oppositely. Holding the endpoints exact leaves muon scalar residuals +0.007963 and +0.007425. The same imposed pulse is a stronger assumption than a common law responding to different states. The latter can generate different pulses.

## Restore the current as well

Allow one more magnetic pulse component, independently for each trial. Now the unique late correction cancels $S_0,S_2,J$ to first order. The remaining transverse potential $P$, the Euclidean norm of four directional load changes and the signed change in live energy are shown per unit initial impulse.

| Trial | Late magnetic area | Remaining $P$ | Fraction of uncorrected $P$ | Pressure change norm | Live energy change |
|---|---:|---:|---:|---:|---:|
| Electron | −1.803204 | $6.5251\times10^{-7}$ | +24.40% | 3.96654 | −0.74611 |
| Muon | −1.726562 | $7.8387\times10^{-7}$ | +32.68% | 3.58489 | −0.70936 |
| Tau | −0.162130 | $2.5551\times10^{-7}$ | −5.04% | 4.10924 | −1.43420 |

The fraction compares the change in the field coefficient with and without the corrective pulse, relative to the moving baseline. The negative tau fraction means a reversal. These columns have different units. The signed energy change includes the work of both applied pulses and the changed transfer to mixing. It is not a mass shift.

## Direct check and scope

In a separate evolution at initial areas $\pm 5\times10^{-5}$, transport the first pulse for one whole trip. Apply the calculated second rotation to the actual disturbed state using its own incoming data. Continue through 1158. The centered responses of the three restored quantities are below $9\times10^{-10}$. All 17 readings agree with the linear combination within $5\times10^{-9}$. The remaining potential agrees within $2\times10^{-13}$.

The linear systems have condition numbers below 40. As a sensitivity check, use the measured changes on halving the probe step as entrywise perturbations. For a matrix allowance $E$ and output allowance $e$ in maximum row sum and vector infinity norms, the correction changes by at most
$$
 \frac{\|C^{-1}\|_\infty(e+E\|u\|_\infty)}{1-\|C^{-1}\|_\infty E}.
$$
Propagating that allowance through the next row gives less than $3.4\times10^{-8}$ for current and $6.6\times10^{-11}$ for potential. This is a sensitivity check, not a certified discretization bound.

The result is local in amplitude and restricted to these input profiles and launch times. Further spatial modes, extended forcing, an independently excited Maxwell field or a different reference occupation could change the reachable responses. Matching a few readings at one time is insufficient for demonstrating encapsulation. The parent, charge separation and outgoing history also matter.
