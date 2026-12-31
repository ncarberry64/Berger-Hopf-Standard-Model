# What the saved nonround cap actually balances

[Nonround study](BHSM_NONROUND.md) · [Previous round constraint](parent_clock.md) · [Calculation](../src/bhsm/systems/nonround_history.py) · [Tests](../tests/test_systems_nonround_history.py)

**One angular radius grows while the other shrinks.** Their quotient grows slowly. At the same time the radial flow, expansion and shear vary across the parent. Together they balance the interior equation that the single round radius failed. The balance is precise in the retained 12-mode calculation and depends on how the material is distributed.

## Use the outgoing half of the saved event

The [direct certificate](../artifacts/n12_direct_checkpoint/BHSM_N12_COMPLETE_PERSISTENT_CHILD_CERTIFICATE.json) encloses a unique finite-resolution event solution in an action-coordinate ball of radius $10^{-11}$. Its [stored center](../artifacts/n12_direct_checkpoint/BHSM_N12_COMPLETE_PERSISTENT_CHILD_STATE.npz) is approximate. The joint array contains 196 numbers. The [original evolution](../scripts/certify_n12_candidate_positive_duration_persistence.py) starts from the **last 98**, the outgoing child. The incoming half has the same two angular radii at the cut but a different lapse and velocity.

Reuse the [positive-duration witness](../artifacts/n12_direct_checkpoint/BHSM_N12_POSITIVE_DURATION_PERSISTENCE_WITNESS.json) through its fine endpoint. It contains a full final state from each of two resolutions. Its intermediate rows store diagnostics and displacement norms from birth. They do not store all the intermediate fields. The recorded trapezoidal sum of the boundary lapse over 20 steps gives $1.1294294576\times10^{-7}$ proper time for $10^{-7}$ coordinate time. The maximum reported constraint residual is $7.63\times10^{-14}$ and the coarse-to-fine relative difference is $6.37\times10^{-9}$. The evolution matrix condition number reaches $7.91\times10^{11}$. Small residuals alone cannot certify all the velocities at this conditioning.

| Boundary value | Outgoing center | Fine endpoint |
|---|---:|---:|
| $N$ | 1.129413813 | 1.129445102 |
| $A$ | 1.420505847 | 1.420505949 |
| $B$ | 1.414542266 | 1.414542200 |
| $R_4$ | 1.002334220109 | 1.002334232287 |
| $dA/d\tau$ | +0.8975260 | +0.8975256 |
| $dB/d\tau$ | −0.5832196 | −0.5832191 |
| $dR_4/d\tau$ | +0.10782115 | +0.10782107 |

These are two states of the original cap with its retained [vacuum energy](BHSM_AETHER_M4_STANDARD_MODEL_ZETA_BACKREACTION_V15_51.md). The new charged source requires a separate constraint correction. The short witness supplies neither an incoming particle preparation nor a full recovery cycle.

## Coordinate and clock conventions

Each half contains 37 geometry coefficients $q$, 37 coordinate velocities $v$ and 24 multipliers. For $0\le\chi\le\pi/4$ use $\theta=4\chi$, $k=1,\ldots,12$ and $j=0,\ldots,11$. Zero-based array indices give
$$
 u=q_0+\sum_k q_k\cos k\theta,\qquad
 (w,b)=\sin^2(2\chi)\sum_j(q_{13+j},q_{25+j})\cos j\theta ,
$$
$$
 (C,A,B)=(343/5)^{1/6}e^u(e^w,e^b\cos\chi,e^{-b}\sin\chi),\qquad
 \log N=\sum_k m_{k-1}\cos k\theta,\qquad
 \beta=\sin\theta\sum_j m_{12+j}\cos j\theta .
$$
The [quotient](parent_enclosure.md) has fiber length scale $L=\sqrt{A^2+B^2}$ and $R_4=AB/L$ at the attached end. There $\beta=0$, the fixed end has zero normal speed, $d\tau=N\,dt$ and $d\log R_4/d\tau=(\dot u-\tanh(2b)\dot b)/N$.

Inside, the radial metric is $-N^2dt^2+C^2(d\chi+\beta dt)^2$. At $\chi=\pi/8$ on the initial slice, $C=2.1430$, $N=0.64324$ and $\beta=-0.83999$. Both future radial light directions have positive coordinate rates $-\beta\pm N/C$, approximately $0.540$ and $1.140$. The constant-coordinate line is spacelike there. This is a coordinate effect and gives no superluminal matter speed. Transport must include the shift. An interior clock taken to follow fixed $\chi$ everywhere would fail this test.

## Where the local balance comes from

Use the [retained action](../src/bhsm/interface/aether_n3_exact_full_local_action_jet_v17_60.py) at its original 96 Gauss points. Write $a=(\log A)'$, $d=(\log B)'$, $c=(\log C)'$, $V=CA^3B^3$. The three normal expansion rates are
$$
 H_C=\frac{\partial_t\log C-\beta c-\beta'}N,\quad
 H_A=\frac{\partial_t\log A-\beta a}N,\quad
 H_B=\frac{\partial_t\log B-\beta d}N.
$$
Let $H=(H_C+3H_A+3H_B)/7$ and $T_i=H_i-H$. At birth the sampled mean rates span $-0.180$ to $+0.727$ and the maximum sampled shear norm is $4.20$. For a lapse variation $\delta\log N=p$ the kinetic part contributes
$NVp(21H^2-\|T\|^2/2)$ with angular multiplicities three. For $\delta\beta=z$ its contribution is
$$
 V\left[6H\big(z'+(c+3a+3d)z\big)-T_C z'
 -(T_C c+3T_A a+3T_B d)z\right].
$$

The [round test](parent_clock.md) used $p=(5\cos\theta+32\cos2\theta+27\cos3\theta)/64$. This still removes the endpoint energy exactly. The changed volume and lapse allow a nonzero cosmological term. In the table the first column varies the common log lapse, the second uses $p$, and the third varies shift by $\sin\theta$. Entries use the orbit-normalized cap action at birth.

| Term | Common lapse | Interior lapse | First shift |
|---|---:|---:|---:|
| Spatial curvature | +25.375617 | +0.365369 | 0 |
| Cosmological | −15.460285 | −0.202299 | 0 |
| Expansion | +18.398518 | +0.942849 | −29.442602 |
| Shear | −18.388964 | −0.421226 | +32.504869 |
| Local material | −7.708879 | −0.684692 | −3.062267 |
| Inverse inertia | −2.63e−8 | −1.65e−9 | +2.74e−8 |
| Vacuum trace | −2.216008 | 0 | 0 |

All three sums before rounding have magnitude below $10^{-12}$. A check away from a constraint solution requires care. Under a common rescaling of $N,\beta,v$, the Lagrangian has degree one. Therefore the canonical energy is the negative common lapse derivative **minus** the contraction of the shift coefficients with their derivatives.

Two additional tests outside the retained space give $+0.7230$ for $\delta\log N=\cos(13\theta)$ and $+0.7190$ for $\delta\beta=\sin\theta\cos(12\theta)$ at birth. These results use the uncorrected finite state with the additional coefficients set to zero. They show why a projected balance cannot directly establish a pointwise balance. They do not test a continuum solution with its own high-mode corrections.

## Would the same state work with the proper-length material response?

Keep the velocity, multipliers, geometry and identity field $f=\chi$ fixed. The historical action uses $\sigma_0=-1/2+(2\chi-\sin(4\chi)/2)/\pi$. The [AE3 spatial response](../theory/ae3_reciprocal_join_localization_enclosure.md) weights the cumulative measure by proper length. If the attached end remains the median, put
$$
 U(\chi)=\frac{\int_0^\chi C\sin^2(2x)\,dx}{\int_0^{\pi/4} C\sin^2(2x)\,dx},
 \qquad \sigma=-1/2+U/2,\qquad \Lambda=1-4\sigma^2 .
$$
At fixed spatial data this response is independent of lapse and shift. Its slope divided by the stored slope is $C/\langle C\rangle_{\sin^2(2\chi)}$, about 1.03990 at $\pi/8$. Replacing the weight once in the local and inverse-inertia terms gives a **separate fixed-state test**. At birth the canonical energy changes to $+0.02834$, the interior lapse equation to $-0.005197$ and the first shift equation to $-0.04669$. An energy confined to the same fixed endpoint cannot change either of those last two rows.

There is a stronger check that leaves the normalizing integral of the other half free. With a common pole value and arbitrary normalization, $\Lambda=2kU-k^2U^2$. Write
$$
 h=-\beta/N,\quad X=C^{-2}+3\cos^2\chi/A^2+3\sin^2\chi/B^2-h^2,\qquad G=1+X^3 .
$$
Since $\partial_\beta X=2h/N$, the shift derivatives of the material terms are the projections of $-VGh\Lambda$ and $6VX^2h\Lambda/N^2$ times their respective constant factors. In the second term this factor includes the common inverse inertia squared. For all $k$, their sum lies in the span of four vectors. Project each of $-VGh$ and $6VX^2h/N^2$ multiplied by $U$ and by $U^2$ onto the 12 shift tests.

Even allowing **four independent coefficients**, the least possible Euclidean residual of the shift equations is $0.0025200$ at birth and $0.0025199$ at the fine endpoint. At least one component must exceed $0.000727$ in magnitude. The smallest singular value with unit columns is about $0.0275$. A second projection using QR and a doubled quadrature check agree within $10^{-10}$. This is a numerical test of the two stored states. It rules out repairing the projected momentum by a different integral normalization or strength alone. A change of profile, geometry, velocity, multipliers or an additional distributed momentum source can change this conclusion. The charged continuation on the original action must stay distinct from a refit of the proper-length response.
