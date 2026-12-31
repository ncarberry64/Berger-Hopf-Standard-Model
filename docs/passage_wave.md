# What the charged wave keeps when the geometry turns around

[Passage study](BHSM_PASSAGE.md) · [Exact energy and work](passage_energy.md) · [Radial basis](../src/bhsm/systems/passage_modes.py) · [Wave calculation](../src/bhsm/systems/passage_wave.py) · [Checks](../tests/test_systems_passage_wave.py)

**Returning to the initial radius can leave a wave with more or less energy than it had at launch.** The geometry does work while the field moves. The result depends on the balance of electric and magnetic energy during the motion. To isolate that exchange, start with a field already present at the early charged crossing. No further matter current acts during this test.

## One short outward and inward path

Use the [passage schedule](../src/bhsm/systems/passage_cycle.py) to select the first charged crossing and the subsequent free electron-channel equality in $A=vR$. Keep exactly those endpoints during the resolution tests. Set $d\log R/d\tau=1/48$ outward and $-1/48$ inward, with the same scalar amplitude and the same $\alpha\propto R^6$. Make the turn immediately at the second endpoint. Omit the holds and any interval beyond it. Keep both real wave coordinates and momenta through the turn. The return in this calculation is a return to the original *geometry*. There is no matter current to absorb the wave. The work is supplied or recovered by the agent driving the radius.

Use the undressed Neumann radial basis of the displacement $P$. Write $D$ for its diagonal stiffness in unit bulk mass, $c$ for its boundary trace vector, $r=R/R_{\rm start}$ and $\beta=\alpha/m$. The two physical Galerkin matrices are $(I+\beta cc^T)/(3\alpha)$ and $(D+3\beta cc^T)/(3\alpha)$. Multiply both by the same constant $3\alpha_{\rm start}$ and measure energies relative to the initially deposited field energy. The resulting system is
$$
 M=r^{-6}(I+\beta cc^T),\qquad K=r^{-6}(D+3\beta cc^T),
 \qquad \dot q=M^{-1}\pi,\quad \dot\pi=-Kq,\qquad \beta=\beta_{\rm start}r^4 .
$$
The dot uses conformal time. Every radial mode in each finite basis is present and both frequency signs evolve. The positive proper energy fraction is
$$
 E=\frac{\dot q^T M\dot q+q^T Kq}{2r}
$$
when the launch fraction equals one. The two coefficients in the kinetic and stiffness forms scale differently even though the wall mass is always positive.

Initialize the first normal mode $\phi$ of frequency $\omega_0$, with $\phi^T M(0)\phi=1$. The two columns use $(q,\dot q)=(\sqrt{2}\phi/\omega_0,0)$ and $(0,\sqrt{2}\phi)$. Any real launch phase is their linear combination with weights $\cos\theta,\sin\theta$. At a later point form the two-by-two energy matrix of these propagated columns using the displayed quadratic form. Its smallest and largest eigenvalues are the energy extrema over **every** launch phase. A purely adiabatic calculation conserving only the first mode's action gives $\omega_1(\tau)/(\omega_0 r)$ instead.

This phase describes the time quadrature of a real oscillation. It does not denote a global change of charged-field convention. Two real charged directions with equal energies in orthogonal quadratures give the mean of the two eigenvalues. This circular preparation is invariant under a common internal rotation. Neither the extrema nor their mean can be inserted as particle probabilities.

## Proper energy relative to launch

| Heavy family | Radius control | First $vR$ | Turn $vR$ | Adiabatic at turn | Wave at turn | Wave after return |
|---|---:|---:|---:|---:|---:|---:|
| Tau | 1 | 433.656 | 593.776 | 0.67650 | 0.67196–0.68113 | 0.99971–1.00055 |
| Tau | 0.1 | 586.550 | 593.776 | 0.98783 | 0.94739–1.02999 | 0.92083–1.08598 |
| Muon | 1 | 6669.634 | 9884.357 | 0.67477 | 0.65936–0.69053 | 0.95662–1.04535 |
| Muon | 0.1 | 8556.216 | 9884.357 | 0.80003 | 0.78064–0.82012 | 0.96925–1.03242 |

The radius controls enter the common path normalization. They are separate examples. The adiabatic prediction at return is one for each. The largest real-phase spread occurs in the shortest excursion. For the tau control 0.1, the circular preparation ends at about **1.00340**. A pure initial displacement returns at **1.02987**, a pure initial velocity at **0.97693**. The two-column result includes other initial phases and therefore has wider extrema.

As an explicit work check for the tau control 1, start with the pure displacement. In launch-energy units the outward bulk, trace and clock contributions are approximately $-0.096658,+0.035809,-0.258597$. This leaves $0.680554$. On contraction these contributions are $+0.094112,-0.036545,+0.261721$. The wave ends near $0.999841$. The small final difference conceals substantial work in both directions. The [calculation](../src/bhsm/systems/passage_wave.py) reports both launch quadratures separately.

## Distinguishing radial mixing from a change within the first mode

Project both propagated columns onto the instantaneous mass-orthonormal modes, with displacement and velocity rows $Q_j,V_j$. Define the two complex columns
$$
 Z_j=\sqrt{\frac{\omega_0}{2\omega_j}}\left(\omega_j Q_j+i V_j\right),\qquad
 a_j=\tfrac12(Z_{j,1}-iZ_{j,2}),\quad b_j=\tfrac12(Z_{j,1}+iZ_{j,2}).
$$
An arbitrary real launch phase gives $a_j e^{i\theta}+b_j e^{-i\theta}$. The sum of their squared magnitudes weighted by $\omega_j/(\omega_0 r)$ is the proper energy fraction. Symplectic conservation requires $\sum_j(|a_j|^2-|b_j|^2)=1$. The reported negative-frequency action is $\sum_j|b_j|^2$. At the two endpoints the greatest total proper energy outside the first radial mode is below $0.001$ across all four numerical examples and all launch phases. The change within the first mode can be larger. Reversing the expansion alone leaves the momenta intact. The [independent tests](../tests/test_systems_passage_wave.py) confirm that also reversing the field momenta retraces the states.

## Numerical checks and limits

The canonical trapezoidal step reduces to a positive diagonal solve plus one trace correction. Apply the [discrete work identity](passage_energy.md#an-exact-endpoint-check-for-time-stepping) and check the accumulated proper work at every step for both columns. Keep 24 radial modes with at least 384 steps per unit conformal time. Compare to 16 modes at the same time resolution and separately to 192 steps per unit at order 24. Across the reported energy, work and conversion entries the absolute changes are below $10^{-6}$ and $3\times10^{-5}$ respectively. The proper work defect is below $10^{-9}$ and the final and turning-point Wronskian defects at fine resolution are below $2\times10^{-6}$. Values in the record are rounded to six decimal places. A printed zero can represent a small nonzero contribution.

These are convergence checks with fixed endpoints. They do not enclose the omitted radial tail or a self-consistent moving metric. The wave tests also compare one path with an independently integrated dense canonical system. The calculation isolates work on a classical wave. A model that includes continuing interaction with matter must recompute its current work and keep all sectors on the same history.
