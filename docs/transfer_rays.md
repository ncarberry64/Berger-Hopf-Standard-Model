# How an uneven shape transfers a pattern to passing flow

[Study](BHSM_PATTERN_TRANSFER.md) · [Previous test](BHSM_SEED_INDUCTION.md) · [Calculation](../src/bhsm/systems/transfer_rays.py) · [Checks](../tests/test_systems_transfer_rays.py)

**A displacement of the surrounding geometry can leave energy moving between the passing population and the shape.** In this calculation the signed motion keeps reversing. The pressure has a positive average on every interval as long as one undisturbed ray return. A separate preparation shows what would be needed for the differential to retain a particular sign as well.

## Open the missing direction

Keep the [optical parent equations](directional_flow_equations.md), including the previously reconstructed [passing population](circulation_streams.md) on the unit reference. Here we test the part of the response that changes sign under exchange of the angular planes accompanied by reversal of their angles. This extends the retained directions of motion. The seed itself has no assigned shape in this calculation. We freeze the charged and scalar sectors. The passing population is a model of transport in the surroundings. Its identification with BHSM spacetime is conditional.

The old paired shifts give reflection-even motion along $R=\partial_\phi-\partial_\psi$. They leave the [odd neutral lepton difference](seed_beats.md#can-the-earlier-paired-current-compensate-it) unchanged. Use the complementary sign in the first differential shift,
$$
 K=\sqrt{2}[(3y-2)\partial_\phi+(1-3y)\partial_\psi],\qquad
 R\cdot K=\sqrt{2}(2y-1),\qquad S=6 .
$$
The integrated projections onto the two rigid angular directions vanish. The remaining four rigid directions average away by angular symmetry. Substituting $w=\omega R\cdot K$ in the previous odd test gives
$$
 16\int_0^1 w y(1-y)(1-2y)\,dy=-\frac{8\sqrt{2}}{15}\omega .
$$
This checks access to a missing response. It does not fix its required strength or match the other family moments. In particular this drift is visible after the phase average.

For shape motion use both $j=1$ transverse trace-free tensors of the same equations. The diagonal and shear shapes use $P_1^{(1,1)}(2y-1)=2(2y-1)$ with respective normalization divisors $\sqrt{20/3}$ and $\sqrt{4/15}$. Both have squared frequency $24.8$ before coupling to the passing flow.

## Derive the exchange from geometry

Write $p=L_1+L_2$, $m=L_1-L_2$, $\sigma=\sqrt{(1-p^2)(1-m^2)}$ with uniform measure on $[-1,1]^2$. Each ray obeys $2y-1=pm+\sigma\cos 2\theta$ with $\dot\theta=1$. The phase-dependent parts of the shift and both strains act only at frequency two. Taking their complex Fourier coefficients in that order gives
$$
 a_2=\sigma\left(\frac{3\sqrt{2}m}4,\
 -\frac{2-5(p^2+m^2)}{2\sqrt{20/3}},\
 -\frac{p^2-m^2}{2\sqrt{4/15}}\right)^T .
$$
For intensity $I$ put $Z=4I+L_1 I_1+L_2 I_2$. Its angular coefficients are absent from the saved sampled pressures. We use the existing stationary reconstruction for just these coefficients. No release trajectory is repeated. The new work matrix is
$$
 CC^T=8\langle Z a_2 a_2^T\rangle \simeq
 \begin{pmatrix}
 4499.1351&-64.5495&4.2797\\
 -64.5495&1671.6917&9.6082\\
 4.2797&9.6082&1722.8665
 \end{pmatrix}.
$$
The smallest eigenvalue exceeds 1668. As an independent check, integration by parts in the two conserved ratios gives the first diagonal entry as
$$
 18\langle I m^2[p^2(1-m^2)+m^2(1-p^2)]\rangle .
$$
The boundary term vanishes because of $\sigma^2$. Averaging the existing intensity with its image under $m\mapsto-m$ eliminates both rotation to strain entries. Thus the orientation of the passing population matters. An initial strain on that symmetrized control cannot start this angular motion.

Let $c$ be the first row of $C$ and $T$ the last two. Let $r$ be the three ray oscillator coordinates. Scale the physical strain coefficients as $\sqrt\gamma\,s$, where $\gamma=1/(96\pi^2)$. Write $A=\gamma/6$, $q=(r,s)$, and initially set $b=0$. A separate constant label imbalance $b$ will be tested below. The parent constraint and energy become
$$
 \omega=A(b+cr),\qquad
 E=\frac{|\dot q|^2+4|r|^2+24.8|s|^2}{2}
 +\sqrt\gamma\,s^TTr+\frac A2(b+cr)^2 .
$$
In particular $\ddot r+4r=-c^T\omega-\sqrt\gamma\,T^Ts$ and $\ddot s+24.8s=-\sqrt\gamma\,Tr$. Differentiating $E$ gives zero. Each coupling supplies its own return force. The signed rate of work on the free ray energy is $-\dot r^T(c^T\omega+\sqrt\gamma\,T^Ts)$. The work can vanish instantaneously while the population continues along its paths.

Equivalently $\ddot q+Hq=-b v$ with
$$
 H=\begin{pmatrix}
 4\mathbf1+A c^Tc & \sqrt\gamma\,T^T\\
 \sqrt\gamma\,T & 24.8\mathbf1
 \end{pmatrix},\qquad v=A(c,0,0)^T .
$$
The shape to ray interaction is bounded in absolute value by $\epsilon=\sqrt{\gamma/24.8}\,\|T\|_2/2\simeq0.13546$ times the sum of their free potential energies. This follows by bounding their product by half the sum of squares. The energy therefore controls the state and $H$ is positive. This is conservative stability in a five-coordinate projection.

## Release the shape and follow its memory

Take zero ray perturbation and zero velocities. Put $s=(1/\sqrt{24.8},0)$ for energy $1/2$. This normalizes the comparison. All rates and displacements scale linearly with the launch amplitude and the pressure scales quadratically. The initially zero rotation has $\dot\omega(0)=0$ and
$$
 \ddot\omega(0)=-A\sqrt{\gamma/24.8}\,(CC^T)_{12}\simeq7.40729\times10^{-5}.
$$
No time-dependent forcing is supplied. In the basis of normal vibrations the solution is $\omega=\sum_i a_i\cos(\nu_i\tau)$.

| Frequency $\nu_i$ | Signed coefficient $a_i$ |
|---:|---:|
| 1.97809398 | $6.92573\times10^{-9}$ |
| 1.97879966 | $3.33534\times10^{-7}$ |
| 2.18892107 | $3.33119\times10^{-6}$ |
| 4.98842615 | $-3.59720\times10^{-6}$ |
| 4.98870171 | $-7.44473\times10^{-8}$ |

Since the frequencies are positive and distinct, the long-time mean of $\omega$ vanishes and its root mean square is $\sqrt{\sum a_i^2/2}\simeq3.47516\times10^{-6}$. For the [conditional split](seed_pressure.md) the spatial mean pressure is $2\eta\omega^2/3$, since $\int_0^1(R\cdot K)^2dy=2/3$. Its long-time mean is $6.79413\times10^{-12}$ at the archived unit conversion. These numbers do not resolve the pressure shortage.

**A bound independent of the start time.** The return interval for the undisturbed orbit symbols is $D=\pi$. Use $\operatorname{sinc}(z)=\sin(z)/z$ and its continuous value at zero. For each wave the interval mean square of its cosine is between $l_i=(1-|\operatorname{sinc}(\nu_iD)|)/2$ and $1-l_i$. The absolute interval mean of the product of the two largest cosines in amplitude, rows 3 and 4, is at most
$$
 c_*=\tfrac12\sum_{\pm}|\operatorname{sinc}((\nu_3\pm\nu_4)D/2)|.
$$
The triangle inequality gives
$$
 \operatorname{RMS}_D(\omega)\ge
 \sqrt{a_3^2 l_3+a_4^2 l_4-2|a_3a_4|c_*}
 -\sum_{i=1,2,5}|a_i|\sqrt{1-l_i}
 >2.5\times10^{-6}.
$$
The inequality uses no relative phase condition. It holds on every such interval for the computed amplitudes. It allows instantaneous zeros. The spectral estimates are numerical for the retained model and carry no enclosure of omitted modes.

## What would keep one sign?

An independent, orbit-phase-constant perturbation of the passing population offers a different test. On the fixed optical paths take
$$
 \Delta I=\sqrt2\, b\,[L_1(15L_1^2-6)+L_2(15L_2^2-6)] .
$$
It is odd under velocity reversal. The changes in local energy density and the second velocity moments vanish on the reference. Using $\langle v_i^2\rangle=1/3$ and $\langle v_i^4\rangle=1/5$ gives the current $bK$ at every latitude. Both integrated angular momenta remain balanced. This is the lowest-order example from the [stream moment inversion](circulation_streams.md) for this shift. The metric and oscillator energies must still be included. The linear transport source for the axisymmetric patterns is a path derivative and has zero orbit mean. Consequently it cannot create $b$ from zero. We specify $b$ as initial data and keep the response matrix at the original population as required at linear order.

Complete the square in the energy. Define $\chi=v^TH^{-1}v\simeq2.90552\times10^{-5}$. At equilibrium $q_*=-bH^{-1}v$ and $\omega_*=(A-\chi)b$. The conserved excess
$$
 E_{\rm rel}=E-\tfrac12(A-\chi)b^2
 =\tfrac12\left(|\dot q|^2+(q-q_*)^TH(q-q_*)\right)
$$
bounds $|\omega-\omega_*|\le\sqrt{2\chi E_{\rm rel}}$ by Cauchy–Schwarz. The sharp condition that the **whole energy ellipsoid** stay on one side of zero is
$$
 E_{\rm rel}<\frac{(A-\chi)^2}{2\chi} b^2
 \simeq 0.000371101\, b^2 .
$$
At equality the direction $H^{-1}v$ reaches zero on that ellipsoid. This is an accessibility threshold. It does not say a particular trajectory visits that direction.

With $b=1$ and initially zero oscillator coordinates and rates, $E_{\rm rel}=\chi/2$. The initial shift is $A$ and $\omega\ge A-2\chi\simeq0.000117794$ for all time. The mean split pressure stays above $7.8060\times10^{-9}$ in the same convention. Reversing $b$ reverses the differential and preserves its energy. This is an example of retaining direction with a prepared pattern. A mechanism for populating the conserved imbalance is still required.

## Check intensity and scope

For $|b|\le1$, $|\Delta I|\le9\sqrt2$ since $|L_1|+|L_2|\le1$. In both examples with $E\le1/2$ the free ray energy is at most $E/(1-\epsilon)<0.58$. Apply the [transported intensity bound](directional_flow_return.md) with the single retained frequency and column $B=C^{-1}a_2$. The sufficient margin is
$$
 (I-9\sqrt2)^2-32(0.58) Z^2|B|^2 .
$$
The initial lower intensity exceeds the amount subtracted. The remaining margin exceeds $10^5$ in the numerical check using 449 cosine nodes per axis. For intensity degree at most 34 the squared expression has degree at most 74 per axis. As in the earlier grid estimate, subtract $\rho/(1-\rho)$ times the maximum absolute sample with $\rho=(74\pi/896)^2$. This includes the loss between nodes under the stated polynomial and floating-point assumptions.

No particle source responds in this projection. The omitted scalar, tensor and matter equations can change the exchange. This calculation supplies neither damping toward equilibrium nor a lifetime. It distinguishes renewal of a quadratic pressure from retention of the sign of an already prepared current.
