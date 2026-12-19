# What force the material must carry

[Main result](BHSM_DISTRIBUTION.md) · [Variation](volume_source.md) · [Code](../src/bhsm/systems/material_reaction.py) · [Tests](../tests/test_systems_material_reaction.py)

## Vary the normalized material coordinate

The [existing response constraint](../theory/ae3_reciprocal_join_localization_enclosure.md) supplies a nonlocal variation. On the reflected pair fold the depths into $0\le x\le b=\pi/2$, preserving the median. Let

$$
 v=B\sin^2\eta\cos^2\eta,\quad \tau=v/\!\int v,\quad
 F(x)=\int_0^x\tau(y)\,dy,\quad \sigma=-F/2,\quad\Lambda=1-F^2.
$$

The other side has the opposite sign of $\sigma$. The folded energy already includes both sides. On the identity profile $\tau=4\cos^2 x/\pi$. Reflection fixes the median for these variations. Non-reflected variations would also require tracking its displacement.

At fixed gauge momenta the gauge derivative with respect to $\sigma$ is $8\sigma(T-N-B_{\rm mag})/\Lambda$ with the [electric, radial and angular energies](retarded_caps.md) per depth. Include $16\sigma p_x/\Lambda$ when the particle amplitude uses the carrier. Call the sum $h$. These are **increments** to the material equations. The pre-existing material, Hopf inertia and background gravity are not counted as new sources.

For a test $\delta\log v$, $\delta F(x)=\int\tau(y)[\mathbf1_{y\le x}-F(x)]\delta\log v(y)\,dy$. Swapping the integrals gives the additional Hamiltonian coefficient

$$
 S(y)=\frac{\tau(y)}2\left[\int_0^y h(x)\,dx
             -\int_0^b h(x)(1-F(x))\,dx\right].
$$

Thus the radial pressure gains $-S$ and the material source gains $4\cot(2\eta) S$. In particular $\int S=0$. There is no adjustable constant pressure in this adjoint. The derivative identity for $-S$ cancels the $h\sigma'$ term of the matter and field variations. The remaining material forces still have to be received by a solution for $\eta$. Finite-difference tests perturb both the radial measure and its integrated response before differentiating. They detect omission of either term.

## A second derivation on material labels

For the oriented comparison choose the continuation $dP=g(F)dF$ with $g(F)=15(1-F^2)^2/8$. The [two-pole problem](normal_domain.md) gives this profile on the identity geometry. Continuing to follow $F$ is a hypothesis about the state during a variation. In particular, it does not follow solely from the historical zero-mode equation.

At formation the field is empty and the intrinsic pressure trace is $\Pi=2P_t+P_l>0$. Write $\zeta=\langle\sec x\rangle$. At fixed intrinsic canonical data the matter coefficient in the normalized probability variation is $\xi=E+\Pi(\sec x/\zeta-1)$. Direct integration by parts gives

$$
 \delta H_m|_{\rm profile}=\int\xi\,[g(F)\delta F]'dx
                   =-\int q(x)\delta F(x)\,dx,\quad
 q(x)=g(F(x))\,\frac{\Pi}{\zeta}\sec x\tan x .
$$

Both endpoint terms vanish. The complete added radial pressure and material derivative for this initial matter profile are therefore

$$
 M=\int_0^b F(x)q(x)\,dx,\qquad
 p_x^{\rm tot}(y)=\tau(y)\left[\int_y^b q(x)\,dx-M\right],
 \qquad h_\eta^{\rm tot}=-4\tan y\,p_x^{\rm tot}(y).
$$

This agrees with the direct pressure plus the nonlocal adjoint above. It also shows why the middle pressure can be nonzero without any jump. It has the same value on the two sides. There is no pressure store or fitted tension on the interface. The sign changes away from the median and the integral over depth vanishes.

| Depth from median | Radial pressure per angular depth at formation |
|---|---:|
| $0$ | $+1.466957$ |
| $\pi/12$ | $+0.828086$ |
| $\pi/6$ | $-0.271242$ |
| $\pi/4$ | $-0.698652$ |
| $\pi/3$ | $-0.462069$ |
| $5\pi/12$ | $-0.129601$ |

## Necessary pole condition

Near the pole let $\rho=b-y$. Then $\tau\sim4\rho^2/\pi$, $g=O(\rho^6)$ and $q=O(\rho^4)$. Consequently

$$
 \frac{p_x^{\rm tot}}{\rho^2}\longrightarrow-\frac{4M}{\pi},\qquad
 \frac{h_\eta^{\rm tot}}{\rho}\longrightarrow\frac{16M}{\pi}.
$$

The two independent variations agree to within $10^{-32}$ at the sampled depths. In the saved dimensionless preparation $M\simeq1.52199035555$ and $-4M/\pi\simeq-1.93785830739$. The physical volume element per angular depth scales as $\rho^3$ on a regular cap. The **incremental radial stress divided by that volume** therefore grows as $1/\rho$. Its integral is finite. The carrier suppresses the direct angular force at the pole but the global normalization still transfers a radial reaction there.

For bounded total stress on this fixed regular geometry, other contributions must cancel the leading coefficient. In the same material representation their combined moment must be $-M$. The requirement follows from the exponent and sign before any numerical evaluation because $Fq$ is positive in the interior. It is necessary and leaves higher orders and other components to test. A finite smooth stress added in isolation scales as $\rho^3$ per depth and cannot cancel it. The missing terms may include the variation of the normal spinor state, other contributions to the multiplier, or a change of the parent solution itself. A different material transport law can alter the test. The current computation derives the required reaction and does not assume it is supplied.
