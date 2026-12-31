# Which paths exchange reference energy?

[Moving association](BHSM_MOVING_ASSOCIATION.md) · [Optical variables](moving_momentum.md) · [Orbital harmonics](timing_orbits.md) · [Computation](../src/bhsm/systems/association_exchange.py) · [Results](../artifacts/systems/association_exchange.json)

## Keep the same paths in the sum

The pressure at the stationary charge zero is supplied entirely by crossing paths. Does their reference energy rise or fall during the growing motion? To follow one population on the retarded growing solution, label the paths by their unperturbed orbit in the remote past. The crossing group occupies $p^2+q^2<1$ at that limit. The complement stays to either side in the background. This differs from the finite-time tag used in the [return calculation](association_slip.md), which selects the positive side at one particular release. Neither tag assigns a clock to the seed.

Use the original dimensionless optical variables $E=\int P f\,d\Gamma=\langle I\rangle$ and $J=\int PX f\,d\Gamma$. Here $d\Gamma$ is the canonical measure before magnitude integration. Their perturbed coefficients multiply $|a|^2$ and their rates per optical time multiply $2\sigma|a|^2$. $E$ is the reference energy of the modeled passing population. The full constrained Hamiltonian also has interaction, metric, electromagnetic and charged terms. A change in $E$ alone cannot identify the work on a physical seed or the sign of a restoring force.

For the Hamiltonian $PW$ the canonical rates are $\dot P=-P\partial_\tau W$, $\dot{(PX)}=-P\partial_\alpha W$. The azimuthal derivative for $PY$ vanishes on this axis. For any stationary intensity $F(p,q)$ on the orbit square, set

$$
 D_kF=4kF+(kp-1)F_p+(kq-1)F_q .
$$

The induced brightness at harmonic $k$ is $(D_kF)V_k/(\omega-k)$. This is the same transport operator for an arbitrary tag and for the full population, in the common field $V$ sourced by **all** sectors. The term with the background intensity times a derivative of the second-order Hamiltonian integrates to zero by periodicity on the orbit angles. The two products of first-order terms give $-2\Re[i(k,1)\overline{\delta I_k}V_k]$. Integrating from the remote past removes the factor $2\sigma$. Thus

$$
 (\Delta E,\Delta J)[F]=
 \int_{[-1,1]^2}\frac{dp\,dq}{4}
 \sum_k (k,1)\frac{|V_k|^2}{|\omega-k|^2}\,D_k F .
$$

These coefficients require only the linear mode and the smooth past limit. They are conditional on a consistent extension through second order. They do not use the problematic higher-order spin and gravity response near $-3$.

## The sign changes when labels move

For all paths use $F=I$. For paths originally crossing use $F=IC$, $C=\mathbf 1_{p^2+q^2<1}$. In the distributional limit of smooth tags,

$$
 D_k(IC)=C D_k I -2I(k-p-q)\delta(1-p^2-q^2).
$$

The first term bins the instantaneous canonical power by the reference orbit disk. The second follows the change of membership of that disk. The delta integrates with measure $d\theta/8$ on its circumference. Its appearance represents a derivative of a label, with no concentrated material force. The complementary tag carries the opposite edge term. Large terms in this partition can cancel even when the net energy change is small.

An independent check uses integration by parts over the disk. For $H_k=|V_k/(\omega-k)|^2$ replace the integrand $H_k D_k(IC)$ by
$I C[2kH_k-(kp-1)\partial_p H_k-(kq-1)\partial_q H_k]$ under the integral. The disk touches the outer square only on a set of vanishing arc length. Use radial Gauss differentiation and angular Fourier differentiation on the summed powers. At order 20 near $-3$, the direct interior and edge contributions to $\Delta E$ are $+1351.788659$ and $-1862.786360$. Their sum agrees with the integrated derivative calculation to $3\times10^{-11}$ before rounding. Near $+1$ the corresponding values are $+0.1854952$ and $-0.1727415$.

## Checks and scope

The full square uses independent Gauss integration in both variables. The disk uses radial Gauss integration and uniform angles. Increase the quadratures and Fourier length together at each fixed linear cutoff. At cutoff 16 near $-1$ the total reproduces the earlier axial mean energy and angular change obtained by explicitly evolving second-order brightness. A separate polynomial test checks the edge term with $V=Z$, $I=1+b(p+q)$. The two harmonics $k=\pm1$ give $\pi b(k,1)/(32|\omega-k|^2)$ at the edge.

The difference between an instantaneous bin and a transported group is real in these coordinates. It is sensitive to the purpose and definition of the tag. The large cancellation is a feature of this sharp classification. It does not establish an energetic threshold for a particle. A physical restoring test needs the forces or the work on the same deformation, including all coupled sectors, at common events.
