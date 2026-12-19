# The knot stays in contact with the electric surface

[Study](BHSM_KNOT_RESPONSE.md) · [Calculation](../src/bhsm/systems/electric_contact.py) · [Independent tests](../tests/test_systems_electric_contact.py)

Norman specifies continuing electric contact. The excitation can move relative to the topology, but both remain coupled to the electric field. Here the knot and its surroundings share a normal position and an electric potential. They can slip tangentially, change their distributions and exchange momentum. Their normal gap stays zero throughout. The empty interval in the [earlier separation comparison](detached_surface.md) is excluded from the contact dynamics.

**Contact produces a restoring force for relative motion.** The common center remains free. Keeping contact during a change of size is a separate test. If both profiles dilate together, their electrical energy alone cannot select a finite size.

## Use one field and vary both sides

Denote the knot and environmental positions by $X_k,X_s$ in a local rest frame. Enforce $(X_k-X_s)\cdot\nu=0$ at a planar contact with normal $\nu$. The constraint force is $p\nu$ on one and $-p\nu$ on the other. Its total work is zero for equal normal velocities. On a moving curved surface use the normal velocity of the contact point and include the geometric variations. If contact is supported only by compression, the required reaction must have the allowed sign. The constraint alone cannot supply arbitrary tension.

Use the existing charged occupation and an opposite reference deficit as a particular compensation. The local occupation keeps charge $q$, the deficit has charge $-q$ and the total in this example is neutral. Other compensation laws need separate calculations. With unit densities $n_R,n_L$, the same potential solves

$$
 -Z\Delta\Phi=q(n_R-n_L),\qquad
 U_E=\tfrac12\int Z|\nabla\Phi|^2
     =\tfrac12\int q(n_R-n_L)\Phi .
$$

The two functional derivatives are $q\Phi$ and $-q\Phi$. Using a separate field energy for each side in addition to $U_E$ would double count it. Joint translation leaves the energy unchanged, so the relative forces are equal and opposite. A shared potential can have a nonzero gradient at zero normal separation.

## A literal surface trace

In a local three-dimensional Maxwell comparison first project the saved [flat density](knot_inverse.md) onto a plane. The occupied and compensating sheets are both at $z=0$. With $\rho$ a radial distance in that plane,

$$
 n_R(\mathbf x)=\frac{R}{\pi^2(R^2+|\mathbf x|^2)^2},
 \qquad p_R(\rho)=\int n_R(\rho,z)\,dz
 =\frac{R}{2\pi(R^2+\rho^2)^{3/2}} .
$$

For one sheet the potential is $q/[4\pi Z\sqrt{\rho^2+(R+|z|)^2}]$. It is continuous, harmonic away from the sheet and has $Z(E_n^+-E_n^-)=q p_R$. Subtract the corresponding displaced environmental term with width $L$. $R$ and $L$ represent lateral widths. Neither is a height. For concentric sheets the shared tangential field is

$$
 E_\rho=\frac{q\rho}{4\pi Z}
 [(R^2+\rho^2)^{-3/2}-(L^2+\rho^2)^{-3/2}].
$$

In a reflection-symmetric medium the mean normal electric field at the sheet vanishes. The normal stress on each side need not vanish. Integrating the divergence of the electrostatic stress $Z(E E^T-I|E|^2/2)$ gives force per area $\sigma E_{\rm avg}$ at the trace, with $\sigma=q(p_R-p_L)$ at alignment. Tangential motion exchanges power with the common field through $\mathbf K\cdot\mathbf E_\parallel$ for surface current $\mathbf K$. There is no extra normal support from a net electric jump in stress in the symmetric example.

For tangential separation $d$, define $A=q^2/Z$ and $K_2=A/(4\pi)$. The Fourier transform of $p_R$ is $e^{-R|k|}$, also obtained by solving the harmonic extension above. Multiplying the two transforms adds their widths. The energy including both self terms is

$$
 U_2=K_2\left[\frac1{4R}+\frac1{4L}-
 \frac{1}{\sqrt{(R+L)^2+d^2}}\right].
$$

Thus $\partial_d^2 U_2|_0=K_2/(R+L)^3>0$. For $R=L$ the total field cancels at alignment, but the restoring derivative still exists. For $R\ne L$ the electric field persists even at alignment.

This plane is an illustrative local trace. It does not replace the three-dimensional electromagnetic surface of BHSM by a carbon sheet or put a second source on the parent median.

## Three spatial directions on the electromagnetic surface

Keep the full spatial density $n_R$ on the local three-dimensional chart of the intrinsic theory. Translation is within that chart, with no normal motion relative to its support. The transform is $e^{-R|k|}$ by spherical integration. For $K_3=A/(2\pi^2)$, $s=R+L$, angular averaging of the Fourier kernel gives

$$
 U_3=K_3\left[\frac1{4R}+\frac1{4L}-\frac{\arctan(d/s)}{d}\right],
 \qquad \partial_d^2 U_3|_0=\frac{2K_3}{3s^3}.
$$

Indeed the cross integral is $\int_0^\infty e^{-sk}\sin(kd)/(kd)\,dk$. The tests check both energies by direct real-space integration. The two dimensions are distinct realizations of the response. Their energies are never added.

## What stabilizes and what can still move?

On the aligned three-dimensional chart take the upper Pauli trial $\sqrt{n_R} W_R\chi$ with the [smooth compact lift](knot_lift.md). In the electrostatic, slow limit the kinetic cost is $T/(2mR^2)$. The amplitude contributes $1/2$ to $T$ by radial integration and the orientation contributes $3/2$ from the [orientation calculation](knot_stability.md), giving $T=2$. The normalized charge remains in contact through every variation. This test allows two widths and relative displacement. It holds the internal orientation profile fixed and omits magnetic and scalar energy corrections.

For fixed environmental width $L$, stationarity of $T/(2mR^2)+U_3$ requires

$$
 m K_3 R\left[\left(\frac{R}{R+L}\right)^2-\frac14\right]=T.
$$

There is exactly one root $R>L$. The left side increases strictly there from zero to infinity. With $t=R/(R+L)$, the radial curvature at the root is $K_3(3t^2-2t^3-1/4)/R^3>0$. The mixed slip and width derivatives vanish by evenness. This gives a strict minimum in those **relative coordinates**. Translating the entire pair is a zero mode.

As a single common control set $m_\tau L=1$, use the archived tree ratios and $A=1/16$. Neither the length nor a material coefficient was selected from a measured mass or magnetic moment. The binding comparison subtracts the energy of the unchanged support $K_3/(4L)$ only when $L$ is fixed.

| Branch | $m_fR_f$ | Binding divided by tree mass | Slip stiffness divided by $m_f^3$ |
|---|---:|---:|---:|
| Electron | 842.207 | $1.40982\times10^{-6}$ | $3.53347\times10^{-12}$ |
| Muon | 842.366 | $1.40955\times10^{-6}$ | $3.53072\times10^{-12}$ |
| Tau | 844.868 | $1.40537\times10^{-6}$ | $3.48779\times10^{-12}$ |

The widths are large dimensionless trial widths. They are not physical electron radii. At the wider occupied profile the narrower opposite source makes $q\Phi$ attractive near the center. This is outside the residual-repulsion hypothesis of the [binding test](knot_binding.md). The magnetic gain $A/(mR)$ is below $7.5\times10^{-5}$ in all three rows. The [fixed-density orientation test](knot_stability.md) still finds that extra orientation support is necessary in its Pauli regime.

When $L$ also responds, the field drives an outward generalized force $K_3[1/(4L^2)-1/(R+L)^2]>0$ on this width. Its conjugate is a change in distribution, distinct from the normal contact force. Under $(R,L)\mapsto e^\epsilon(R,L)$,

$$
 \frac{d}{d\epsilon}\left[\frac{T}{2mR^2}+U_3\right]_{\epsilon=0}
 =-\frac{T}{mR^2}-U_3<0 .
$$

Consequently the pair lowers its energy by spreading **while staying in contact**. The same dilation sign holds for co-scaled normalized profiles of any shape with positive kinetic energy and this direct electrostatic field. For a parent contribution $H_s(L)$, at the radial solution one needs $H_s'=K_3[1/(4L^2)-1/(R+L)^2]$ and $H_s''+U_{3,LL}>(U_{3,LR})^2/[\partial_R^2(T/(2mR^2)+U_3)]$ for positive width curvature after relaxation. These are requirements on the parent response. No surface spring was inserted.

## How much of the family discrepancy could binding explain?

Independently of either profile shape, for one normalized opposite density the magnitude of the attraction is bounded by $A\|\nabla\psi\|_2/(4\pi)$ by the elementary [Newton estimate](knot_binding.md). At fixed support, subtract its constant self energy, keep the nonnegative occupied self energy, and minimize the kinetic term minus that bound. A bound level of this electrostatic comparison therefore loses at most $b m$, $b=(A/(4\pi))^2/2$. The bound is independent of the chosen widths. It assumes no vector potential in the trial kinetic energy.

Even allowing each mass its own fractional reduction in $[0,b]$, the combination $\log Z_e-9\log Z_\mu+8\log Z_\tau$ would change by at most $-9\log(1-b)=0.00011132$ for the structural control. The [archived target](knot_families.md) is $0.05880358$. The direct electrostatic contribution alone covers at most **0.19%** of that log difference in this comparison. Neither the measured mass nor the anomalous moment has been inserted into the response. The bound places no such ceiling on a fully interacting pole with dynamical transverse currents, other charges or moving material.
