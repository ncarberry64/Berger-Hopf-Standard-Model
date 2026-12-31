# How the disturbance exchanges energy with the moving parent

[Joint recovery](BHSM_SUSTAINED_MOTION.md) · [Propagation law](preparation_dynamics.md) · [Calculation](../src/bhsm/systems/sustain_balance.py) · [Checks](../tests/test_systems_sustain_balance.py)

**The pressure doing work on a disturbance decides whether the diagonal part can relax.** The reflected part has a second way to shrink. At each encounter the surface mixes the incoming shear difference with its reflected counterpart. There is no equivalent mixing of the diagonal difference in the retained model.

## Measure the energy of the difference

Compare two freely evolving preparations at the same optical time. In this note $q,u,P,m,H$ denote **differences**, respectively in the four unscaled displacements, their velocities, the actual pressure loads, the tensor sky moments and the full tensor intensity. The norm on $H$ averages over ray labels and age. The tensor subsystem is linear in these variables for given $P$, even when the pressure itself changes nonlinearly with both preparations. The work law below therefore holds for finite differences and needs no tangent approximation.

Take the tensor equations from the [moving layer](../src/bhsm/systems/preparation_history.py) with $s=\sqrt 6/\text{scale}$. In ray notation put $K=K(r)$, with age $r$ and period $T=2\pi$. Use $\langle K H\rangle$ for the four projections obtained from $m$.

$$
 \dot q=u,\qquad \dot u=-\Omega^2q-sP-\langle K H\rangle,
 \qquad (\partial_t+\partial_r)H=-K'(r)^Tq .
$$

The conjugate intensity $L=H+K^Tq$ satisfies $(\partial_t+\partial_r)L=K^Tu$. Its diagonal part crosses the face unchanged. For shear the outgoing value equals $(1-2\epsilon)$ times the incoming one. The incident value includes all prior departures. The angular variables, excitation and Maxwell field enter this balance through the actual pressure. The differences of their own energies are separate.

Orthogonality of the two parity sectors and $\langle KK^T\rangle=0.8I$ allow the same completion of squares for each sector $B$ separately,

$$
 \begin{aligned}
 E_B &= \tfrac12(\|u_B\|^2+q_B^T\Omega_B^2q_B)
       +\tfrac12\|H_B\|^2+q_B^T\langle K H\rangle_B \\
     &= \tfrac12(\|u_B\|^2+q_B^T(\Omega_B^2-0.8I)q_B+\|L_B\|^2).
 \end{aligned}
$$

The two stiffnesses in the last line are 8 and 48. Thus $E_B$ is positive definite and measures the size of the disturbance in this subsystem. Subtracting two scalar energy budgets would miss the correlations of the two histories.

## Track recovery and work independently

Multiplying the wave equation by $u_B$ gives the change in mechanical energy $M_B$ alone. Multiplying the transport equation by $L_B$ and integrating in age gives the change of the completed square. Over any interval,

$$
 \begin{aligned}
 W_{P,B} &=-s\int u_B^TP_B\,dt,\qquad
 W_{H,B}=-\int u_B^T\langle K H\rangle_B\,dt,\\
 \Delta M_B &= W_{P,B}+W_{H,B},\\
 \Delta E_{\rm diagonal} &=W_{P,\rm diagonal},\\
 \Delta E_{\rm shear} &=W_{P,\rm shear}-D,\qquad
 D=\frac{4\epsilon(1-\epsilon)}{2T}\int\|L_{{\rm in},\rm shear}\|_\nu^2\,dt .
 \end{aligned}
$$

Here $\nu$ is the face measure. Positive $W_H$ means motion of the rays supplies mechanical energy to the difference. This transfer cancels in the larger balance once the ray energy and its coupling are included. At $\epsilon=1/4$ the outgoing shear difference has one quarter of the incident conjugate energy. The other three quarters drop out of this resolved difference in the mixing law. This fraction applies to each encounter. Only some of the disturbance is incident shear at any given time.

If both tensor states converge to each other, the cumulative diagonal pressure work must approach $-E_{\rm diagonal}(0)$ and the cumulative shear pressure work minus $D$ must approach $-E_{\rm shear}(0)$. Conversely, these two limits imply convergence in the tensor norm by positivity. The test concerns synchronous recovery. Stability up to a shift of time and persistence of a particle are separate questions.

## What happens immediately after trip 1174?

The following uses the first sixteen additional trips, ending at 1190. The units are $10^{-9}$ times the optical energy unit. Each row compares a disturbed history with the undisturbed electron history. The direction names refer to the initial test at 1158. All forces continue in every preparation.

| Initial turn | Diagonal energy at 1174 | Diagonal work | Shear energy at 1174 | Shear work | Mixing $D$ | Total energy at 1190 |
|---|---:|---:|---:|---:|---:|---:|
| Full acceleration + | 0.81560 | +0.01800 | 5.83725 | −0.06080 | 0.04440 | 6.56565 |
| Full acceleration − | 0.84844 | +0.01829 | 5.80745 | −0.06019 | 0.04328 | 6.57072 |
| Returning force + | 3.18351 | −0.00391 | 3.36446 | +0.02132 | 0.23061 | 6.33477 |
| Returning force − | 3.13911 | −0.00462 | 3.40409 | +0.02152 | 0.23330 | 6.32680 |

The two full acceleration turns gained about 2.2% in diagonal disturbance energy even as the sum fell. For the returning-force turns the pressure fed the shear difference, and mixing removed more than it received. A smaller sum alone would hide both effects.

## Numerical checks

For each pair the [saved incoming histories](../artifacts/systems/parent_patterns_history.json) at 1174 already differ. On each flight the incoming raw intensity equals the previous departure at that phase minus the stored transport memory. Apply the face rule to obtain the next departure. At every cut reconstruct the full intensity with the [age integral](../src/bhsm/systems/equilibrium_memory.py) using quintic interpolation and six Gauss nodes per cell. Compare its moments and memory with the saved states. The shear cost can exceed the minimum compatible with its moments because the returning rays retain more information than their projections.

Compute $W_P$, $W_H$ and $D$ from the sampled motion independently of the energy endpoints, integrating degree 11 splines over each trip and checking against degree 9. The first block has a maximum sector balance residual below $2.4\times10^{-10}$ of peak total tensor difference energy, and the maximum moment or memory discrepancy is below $7.6\times10^{-13}$ in unscaled coordinates. These are consistency checks at the retained resolution. The [tests](../tests/test_systems_sustain_balance.py) include a manufactured pressure history, a statically balanced shear, a nonzero incident shear with analytically known decay and an archived case with unresolved energy in its ray distribution.
