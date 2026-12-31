# Which paths does a localized deformation launch?

[Seed study](BHSM_SEED_FLOW.md) · [Motion with returns](seed_balance.md) · [Gravitational phase](seed_phase.md) · [Calculation](../src/bhsm/systems/seed_launch.py) · [Tests](../tests/test_systems_seed_launch.py)

**A small localized change of shape excites both angular directions through its own curvature.** Even a symmetric deformation with no built-in handedness does this. There is a range of widths for which the leading radiation projected into the free scalar comparison gives a restoring pressure contribution at every finite time after release. Keeping the contact for a finite interval changes the phases and can reverse the sign. The actual linear motion on the fixed optical sphere is governed by the [incoming correlation](seed_balance.md), including the contributions left out of the projection.

## Start with geometry and let the tension supply the speed

Use the same central tube as in the [shape calculation](identity_pressure.md#test-shape-during-motion). Treat its normal displacement as a possible effect of an irregular seed on the surrounding surface. The surface is a regular test layer. It does not specify the pure-energy arrangement inside an excitation.

Choose a localized initial displacement on the two-dimensional torus. A convenient family of smooth examples is the periodic heat kernel with its constant term removed,

$$
 \xi(0,\phi,\psi)=\eta\!\sum_{(m,n)\ne(0,0)}
 e^{-s(m^2+n^2)} e^{i(m\phi+n\psi)},\qquad \dot\xi(0)=0 .
$$

The center is arbitrary by longitude symmetry. The angular width parameter is $s>0$. On the covering plane the Gaussian has standard deviation $\sqrt{2s}$ in each angle. Subtracting the mean holds volume fixed at first order. Take the amplitude $\eta$ small at fixed $s$. This supplies a shape family without setting the relative weights of particular returning paths by hand.

With the background equally illuminated on both sides, initial normal load vanishes. Before the distortion has moved, the acceleration of each complex Fourier coefficient is $-K_{mn}\xi_{mn}(0)$, with $K_{mn}=2(m^2+n^2)-4$. For an early contact ending at $T$, its integrated normal velocity at that longitude frequency is

$$
 W_{mn}=-\tfrac12 K_{mn}\eta e^{-s(m^2+n^2)}T^2+o(\eta T^2)
$$

at linear order in $\eta$ as $T\downarrow0$. The local velocity load contributes at higher order, and the returning part tends to zero by integrability of the grazing kernel. Shorter ripples can launch a stronger signal even when their initial displacements are smaller.

## The actual jump carries a dipole and a third moment

Let $H$ be a real scalar cubic of mean square $1/8$ with positive representative $(m,n)$. At zero longitude on the central tube write $N$ for the outward unit radial vector in the embedding, $g=\partial_x H$ and $k=H(N)$ for the same homogeneous cubic. Let $D$ denote translation along an unperturbed optical ray. Use the [flight frequencies](formation_gravity.md#four-amplitudes-suffice-for-this-disturbance) $H_1,H_3$. Each $H_j$ has mean square $1/16$ over position and sky. The corresponding $DH_j$ has mean square $j^2/16$.

The linear reflected brightness relative to free passage has a source $12s_N|s_N|$ per unit normal speed in the earlier gravitational units $\gamma I=3/2$, where $s_N$ is the signed normal cosine. The factor $|s_N|$ is the crossing rate. At the center the surface measure divided by the sphere volume is the normalized product of the longitude measures. The angular integrals on the local sky are

$$
 \int s_N|s_N|DH_1\,d\nu=(g+k)/32,\qquad
 \int s_N|s_N|DH_3\,d\nu=(7g-k)/32 .
$$

For example $DH_1=(DH+3H(V))/4$ and $DH_3=3(DH-H(V))/4$. The azimuthal average of $H(V)$ at fixed $s_N$ is $s_N^3k-s_N(1-s_N^2)(k+g/3)3/2$ from the ambient trace-free tensor. Integrating gives the two formulas above. The even components start one order later. In the stored basis $(H_1,H_3,DH_1,DH_3)$ the leading coefficients per $W_{mn}$ are

$$
 (a_1,a_3,b_1,b_3)=(0,0,6(g+k),2(7g-k)/3).
$$

The common relative lapse and scale of the **free gravity comparison** therefore start with slopes $h'=-(g+k/5)$ and $u'=4g/5$. The momentum flux proportional to $u'$ is generally nonzero. Isolating a hidden third moment with zero momentum would discard part of the contact response.

| Real harmonic at the first orientation | $(m,n)$ | $K$ | $\sqrt8 g$ | $\sqrt8 k$ | Multiplicity |
|---|---|---:|---:|---:|---:|
| $\operatorname{Re} z_1(3y-2)$ | $(1,0)$ | −2 | −5 | 1 | 2 |
| $\operatorname{Re} z_1^3$ | $(3,0)$ | 14 | −3 | −1 | 2 |
| $\sqrt3\operatorname{Re} z_1^2z_2$ | $(2,1)$ | 6 | $-\sqrt3$ | $\sqrt3$ | 4 |

Exchanging axes reverses the signs of $g,k$ and preserves the squared response. The mixed pair includes both signs of the second longitude. The chart variable is $y=|z_1|^2$. The two pure and four mixed longitude patterns need no common mechanical spin on the seed. Degree three is the sector tested at the last checkpoint. The surface launches other degrees as well.

## A sign criterion for the initial pulse

Use the [free phase calculation](seed_phase.md) on these projected data as a separate initial value problem. With $E=|\dot u|^2+13|u|^2$, the aligned stiffness coefficient of each row is

$$
 b=C\,\Delta |h|^2+D\,\Delta E,\qquad
 (C,D)=\tfrac3{16}\{(60,-34),(100,-18),(-80,26)\}
$$

in table order, before multiplying by the [saved angular factor](formation_selection.md#which-spatial-patterns-contribute) $0.517327906$. Subtract the actual initial $E$, which includes $|u'(0)|^2$. Equal contributions from exchanged axes give the same slope in both first directions. Up to the common factor $\eta^2 T^4/2$, sum the three rows with weights $(4e^{-2s},196e^{-18s},72e^{-10s})$. These include both the multiplicities and the **squared curvature**. Giving all longitude waves the same speed would miss this selection.

Let the free phases be $\omega_-t,\omega_+t$, with their sines $s_1,s_2$ and cosines $c_1,c_2$. Split each initial pair of slopes as $(h',u')=A(1,U_-)+B(1,U_+)$ using $U_j=-5/(13-\omega_j^2)$. A row contributes

$$
 \begin{aligned}
 P&=A^2[C+D(13-\omega_-^2)U_-^2]/\omega_-^2,\\
 Q&=B^2[C+D(13-\omega_+^2)U_+^2]/\omega_+^2,\\
 R&=AB[C+13D U_-U_+]/(\omega_-\omega_+),\qquad S=AB D U_-U_+ .
 \end{aligned}
$$

Use the same letters for their weighted sums. The total coefficient is exactly

$$
 (P-S)s_1^2+(Q-S)s_2^2+2R s_1s_2-S(c_1-c_2)^2 .
$$

A negative $S$ and positive definite two-by-two matrix on the sines give strict positivity at every finite positive time. The two frequencies have irrational ratio. The result has zero infimum on arbitrarily late returns. If the matrix has a negative direction, small phases along it have negative sign since the last square is fourth order. Density of the phase orbit then gives negative values at actual times.

Set $z=e^{-8s}$. After dividing the matrix entries and $S$ by $(3/3200)e^{-2s}$, one has $S=-14400(2254z^2-39z+170)/349$. The determinant of the scaled matrix is $10240000/3141$ times

$$
 34459152z^4+6082272z^3-2354761z^2+91449z-224910 .
$$

Substitution $z=x/(1+x)$ and clearing the denominator gives exactly one coefficient sign change. The polynomial is negative at zero and positive at one. Its unique root in this interval is approximately $0.29119617$. Above the root the trace is positive, proportional to $1704122z^2+25434z-6399$. Hence **$0<s<0.15421976$ approximately** passes the strict sign test. At the root the matrix is semidefinite. Larger widths give negative values at some phases. For the initial sign alone the polynomial reduces to $1274z^2+135z-147$, allowing $s$ up to about $0.15438668$. In between, checking only the initial response can give the wrong conclusion. The width belongs to a test geometry in angular units. No physical electron radius follows.

## What changes during a finite contact

Keep the exact first-order returning pressure during motion on the fixed sphere. For each row start a **unit real cosine**. At an outward or inward departure use $V_\pm=(\pm\mu,u,v)$ in the radial and two tangent directions. In the complex longitude representation let $Q=(H_1,H_3,DH_1,DH_3/9)$ at the reference point. At a crossing compare outgoing brightness to the incoming brightness that would have passed straight through. Its difference on the two sides is opposite, with amplitude $8\mu J\dot q$ for the exterior, using the [full return kernel](seed_balance.md#retain-the-return-times). Project the jumps into the four radiation coefficients at each time,

$$
 \mathcal S=96\int_+\mu^2\operatorname{Re}
       \left[\overline{Q(V_+)-Q(V_-)}\,J\dot q\right]d\nu .
$$

The prefactor is $16\cdot(3/2)\cdot8/2$ from the basis norm, intensity, reflection and real longitude average. On the fixed optical sphere the flight equations are $\dot a_j=j^2 b_j+\mathcal S_{a,j}$ and $\dot b_j=-a_j+\mathcal S_{b,j}$. The calculation integrates the two rotations exactly between quadrature nodes with trapezoid integration of the rotated source. Direct integration of every in-flight intensity independently checks the four readings.

At a chosen contact time $T$ use the resulting $a_j,b_j$ to initialize the **separate** free radiation comparison, including its linear Einstein constraints. Specifically $u=(a_1+a_3)/60,\ h=-(3a_1+a_3)/60$, and their initial free derivatives use $\dot a_j=j^2 b_j$. These derivatives apply after removing the contact term in this comparison. The procedure does not derive a physical instantaneous change of metric or switch off a real seed.

The table uses width $s=0.1$ and load $\lambda=4$. Values are changes of the projected stiffness per $I\eta^2$ from the free comparison's own starting distribution, with all row multiplicities. The last column is the initial time derivative of this change.

| Contact duration $T$ | First shape $q(T)$ per unit initial displacement | Mean over subsequent free phases | Initial rate |
|---:|---:|---:|---:|
| 0.25 | 1.03579 | +0.03085 | +0.00852 |
| 0.5 | 1.09716 | +0.14729 | +0.07701 |
| 1 | 1.23769 | +0.25350 | +0.23356 |
| 2 | 1.55602 | +0.00457 | +0.56723 |
| 4 | 2.35594 | −0.17835 | +0.54738 |

For any nonzero initial rate the free increment has both signs. A small phase step backward changes its initial sign, and future phases approach that step by recurrence. Thus the strict sign result for the limiting pulse need not persist through even a short finite contact. The full trajectory always runs forward. Mean support does not imply control of the long distortion.

This computation leaves out higher spatial degrees of the matter and metric response, the pre-existing second-order change of the orbit population during contact, and changes of the layer law when its own gravity and charge respond. Adding the projected force to the computed motion would count the same rays twice unless the coupled equations were rederived.
