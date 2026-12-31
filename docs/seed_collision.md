# When does an enclosure disappear, and what receives its energy?

[Pattern map](BHSM_SEED_PATTERNS.md) · [Previous joint return](BHSM_CARRIED_SUPPORT.md) · [Numerical comparison](../src/bhsm/systems/seed_collision.py) · [Tests](../tests/test_systems_seed_patterns.py)

## Work backward from a missing return

Norman P. Carberry's clarification gives priority to growth of existing daughters and formation of new ones. De-encapsulation is the loss of the seed's own returning arrangement. The continuous skin can remain connected. Only the spacetime between the features at that moment participates. Replacing individual elements of spacetime inside an open region does not establish stripping.

Let $G$ be that particular seed's available enclosure and $P$ the spacetime present. The [saved checkpoint](../artifacts/systems/carried_support.json) distinguishes current occupancy from retention of old labels. Under a common invertible motion $F$, $F(G)\cap F(P)=F(G\cap P)$. Merely shearing both together cannot remove a nonempty overlap. An impact must change relative access, change which features enclose a region or remove the old seed's identity. If the available region disappears during the required return and the carried amount has bounded density there, its amount goes to zero. That route cannot deliver positive support on that step. This leaves other gaps, possible recapture, and the dynamical definition of the seed to check.

## Close an actual gap in the previous comparison

Reuse the two [screens](BHSM_SPIKES.md) on $x=0$, $a\le |y|\le b$ and the [saved circulation response](../src/bhsm/systems/spike_period.py). The initial central gap has $a=1/4$, $b=5/8$. At zero signed passage it still carries 0.06177368 in **each** direction. A balance of opposing flows leaves spacetime present. To remove the geometric opening, take $a$ to zero.

Put $k=\pi/2$, $A=\sin^2 ka$, $B=\sin^2 kb$. At zero signed passage $C$ is a positive weighted mean of $A\sin^2(kt)$ over $0<t<1$ with weights $[(1-A\sin^2 kt)(B-A\sin^2 kt)]^{-1/2}$. Thus $0<C<A$ and $C/A\to1/2$. The two through magnitudes each vanish as $ka^2/(2\sqrt B)$ by integrating the leading positive or negative part of $\cos(2kt)$. Bypass remains available. The saved tip work gives

$$
 dE=2\pi(D_b\,db-D_a\,da),\qquad
 \frac{D_a}{D_b}=\left(\frac{A-C}{B-C}\right)^2\sqrt{\frac{B(1-B)}{A(1-A)}}
 < (A/B)^{3/2}\sqrt{(1-B)/(1-A)}<1.
$$

At fixed $b$ closing costs work. With the same lengths of both screens, $db=da<0$ and closing releases energy throughout. The [joined-screen integral](../src/bhsm/systems/spike_flow.py) at $a=C=0$ reduces to $E=-2\log(\cos kb)/k$. From initial excess 0.7453614902 the dimensionless changes are

| Motion during closure | Final $b$ | Change in excess energy |
|---|---:|---:|
| Hold the outer tips in place | 5/8 | +0.002998098 |
| Translate both pieces toward the center | 3/8 | −0.510371729 |

Integrating the two forces independently gives the same changes. This is a stationary comparison along specified paths. It provides neither an impact rate nor the work of moving the seed itself. Direction can change the sign of the field contribution.

## Let the field decide which loops persist

For a separate forward comparison use the planar loop allowed in Norman's account. Take the simplest test here of two peaks separated by a saddle, made from three standing waves on a periodic square $[-\pi,\pi]^2$. Each is a pair of oppositely traveling waves. Their phases specify the impact data. In dimensionless vacuum units per unit transverse length put
$$
 \psi=\cos t(\cos x+2\cos y)-\tfrac14(2\cos2t+\sigma\sin2t)\cos2x,\quad
 E=(\psi_y,-\psi_x,0),\quad B=(0,0,\psi_t),\qquad \sigma=\pm1.
$$
The wave equation $\psi_{tt}=\Delta\psi$ gives source-free Maxwell evolution. The electric lines are level curves of $\psi$. At $t=0$ the two signs give the same $E$, energy density, stress and circulation curves, with opposite magnetic fields and energy currents $S=-\psi_t\nabla\psi$. Each has total energy $25\pi^2/4$ by Fourier orthogonality, zero net momentum and zero angular integral about the square's center by reflection. There is no electric charge in this comparison. These curves are a candidate diagnostic of available enclosure, not a solution for a charged excitation.

For $0\le t\le\pi/6$ set $r=(2\cos2t+\sigma\sin2t)/\cos t$. The derivative along $x$ is $\cos t\sin x(r\cos x-1)$. For $r>1$ there are two peaks at $(\pm\arccos(1/r),0)$ and a saddle at the origin. At $r<1$ a single peak remains there. For the minus sign $r=4\cos t-2\sec t-2\sin t$ decreases through one at $t=0.3356034456$. For the other sign the numerator stays above one on the interval. Individual circulation regions persist. The local index $1+1-1=1$ accommodates either description.

Take the two separate regions down to their common saddle level. Write $H=(1-\cos x)[r(1+\cos x)/2-1]$. They satisfy $2(1-\cos y)<H$, with $0<|x|<\arccos(2/r-1)$ when $r>1$ and no interior for $r\le1$. The larger surrounding region above the level at $(\pi,0)$ instead has $2(1-\cos y)<H+2$ and survives in both histories. For $\delta=r-1\downarrow0$, $H\simeq x^2(\delta-x^2/4)/2$. Each separate area falls as $8\delta^{3/2}/(3\sqrt2)$. Hence every bounded area density loses its individual enclosure even without a singular field.

The symmetric case has a useful perturbation. Add $\epsilon\cos t\sin x$ to $\psi$, still an exact wave. A double critical point satisfies $r\cos^3 x=1$ and $\epsilon=-r\sin^3 x$, so the threshold moves to $r=(1+|\epsilon|^{2/3})^{3/2}$. For $\epsilon=1/8$ one peak and the saddle disappear at $t=0.2261179871$ on the minus branch. The other peak persists. Reversing the wave history gives creation of an additional region. This distinguishes addition to a survivor from creation of a separate candidate daughter. It does not count particles.

## Account for what moved

For the top boundary $Y(x,t)$ on the positive half of either region, $2(1-\cos Y)=H$ or $H+2$. Use $Y_x=H_x/(2\sin Y)$ and $Y_t=r'\sin^2x/(4\sin Y)$. With $u=(|E|^2+|B|^2)/2$ the energy balance is
$$
 U(T)-U(0)=\int_0^T4\int_0^{x_{\max}}\{uY_t-(S_y-Y_x S_x)\}\,dx\,dt .
$$
The field flux and the moving boundary are integrated independently of the endpoint energies. The result below ends at $\pi/6$. The individual row is the sum over the two distinct regions, extended by zero after their loss. Each common row already includes its individual row.

| History and cut | Start | End | Net field energy entering | Change due to boundary motion |
|---|---:|---:|---:|---:|
| Merge, individual | 0.494429 | 0 | +0.364159 | −0.858589 |
| Merge, common | 22.140515 | 18.768891 | +3.874633 | −7.246257 |
| Retain, individual | 0.494429 | 2.916016 | +2.447527 | −0.025940 |
| Retain, common | 22.140515 | 24.404826 | +1.516616 | +0.747695 |

The disappearing regions receive net inward field energy. Losing a boundary assigns the energy still there to a different region. It does not convert that energy automatically to radiation. For the merger the separate, remaining inner and outer changes are −0.494429, −2.877195 and +3.371624. The total is unchanged. Two quadrature orders, 56 and 96, agree within $2\times10^{-9}$ with an independent differential check. The field repeats after $2\pi$. An individual enclosure cannot be followed continuously across its disappearance, but a later reappearance is possible. Permanent loss of identity requires a physical history rule.

## Existing daughters, new daughters and the horizon

In a consistent domain and frame split each conserved quantity after accounting for incident flux as
$$
 L_{\rm old}=\Delta Q_{\rm existing}+Q_{\rm new}+\Delta Q_{\rm parent}+Q_{\rm outward}.
$$
Here $L_{\rm old}$ is what was lost by the original excitation after incoming corrections. Count only the increment of an existing daughter. Use disjoint recipients, assign any interaction energy once, and keep external work explicit. Apply local stress balance and the available symmetry currents for energy and angular momentum, and the charge current for charge. A general evolving spacetime need not supply a globally conserved energy. Use the [particle channels](seed_labels.md) for internal compatibility. The field example fixes energy on specified cuts but supplies no particle identities or branching fractions. Norman's preference for daughters remains a hypothesis about outcomes.

Norman now identifies passage at a black hole event horizon with de-encapsulation. This adds a proposed event location to the [earlier transfer hypothesis](BHSM_BLACK_HOLE_DE_ENVELOPMENT_HYPOTHESIS_v11_2.md) and [daughter account](BHSM_NORMAN_CORE_SURFACE_AMENDMENT_20261022.md). For an inward current through a spherical cut $r=R(v)$ in regular ingoing coordinates, the oriented flux per $dv$ is
$$
 \int \sqrt{-g}\,[\dot R J^v-J^r]\,d\theta\,d\phi .
$$
This follows by differentiating the enclosed current integral. It uses no unit normal at a null surface. An intact infaller and converted daughters can have exactly the same total crossing flux. One must track the original returning geometry and the recipients on the infalling side. There is no implied outward signal across the horizon.

There is a sharp consistency check if the horizon means the usual global event horizon of general relativity. An event horizon can extend into flat spacetime before a collapse, as in [Ashtekar and Krishnan, figure 4](https://arxiv.org/pdf/gr-qc/0407042#page=18). In the ideal ingoing thin-shell limit at $v=0$ with final Schwarzschild mass $M$ in geometrized units, match $R(0)=2M$ onto outgoing flat null rays $dR/dv=1/2$. The horizon follows $R=2M+v/2$ for $-4M<v<0$. A local curvature threshold cannot distinguish this portion from empty flat space. BHSM must specify what additional parent information fixes the event, or whether its physical transition surface has another definition. The [earlier horizon flux constraints](BHSM_DRIVEN_HYPERSPHERE_BLACK_HOLE_FLUX_GATE_V14_81.md) and the [unset transfer rate](../artifacts/BHSM_black_hole_de_envelopment_transfer_v11_2.json) remain intact.
