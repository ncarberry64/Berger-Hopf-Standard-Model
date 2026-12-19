# How much of the field has to follow the knot?

[Detached electron](BHSM_KNOT_COUPLING.md) · [Spatial lifts](knot_lift.md) · [Calculation](../src/bhsm/systems/knot_environment.py) · [Independent field integrals](../tests/test_systems_knot_environment.py)

Norman’s condition is that after detachment the environment constrains the excitation to the same electron. This gives an inverse problem. First specify what should remain identical. Then vary where the knot sits and ask what the environment would have to do. Start with the stringent test of one unchanged spatial profile up to translation, rotation and gauge. Later tests can preserve a smaller list of observables while allowing the shape to change.

## Separate a geometric field from its surroundings

Use the [previously held zero mode](hopf_zero.md) to fix conventions. Let $\alpha$ be the compact Berry connection of the squared lift in [the calculation](knot_lift.md). The unit sphere area curvature is $2d\alpha$. In this particular representative the required charge-weighted connection is

$$
 {\cal A}_*=\tfrac32\alpha =
 \underbrace{2\alpha}_{\text{target sphere convention}}
 +\underbrace{(-\alpha/2)}_{\text{required remainder}} .
$$

This separation has a direct precedent in [Adam, Muratori and Nash, Eqs. 60–61 and concluding discussion](https://arxiv.org/pdf/hep-th/0001164#page=12). They separate a background curvature of strength $-4$ from the zero-mode field of strength $12$, leaving the Hopf curvature of strength $16$ in their normalization. [Novickis’s unit target area convention](novickis_comparison.md#linking-and-electric-charge) likewise distinguishes a connection from twice that connection. The two terms above prescribe a comparison. The earlier action does not establish a physical medium carrying the remainder. Choosing the Berry curvature itself as the first term would give a different split. We keep the observable total fixed.

All following identities about separated fields refer to curls or regular potentials modulo gauge. They involve the local spatial chart. The [global axis obstruction](BHSM_HOPF_U1_OBSTRUCTION_DIAGONAL_LOCKING_V14_73.md) still applies to the parent bundle.

## Move the excitation, then solve backward

Write $b=d\alpha$, $T_X$ for translation and $b_X=T_X b$. If the center moves to $X$ and the old remainder stays behind, the total curvature is $2b_X-b_0/2$. The translated spinor requires $3b_X/2$. By the pointwise [inverse spatial equation](knot_lift.md#invert-the-charged-spatial-equation) no change of phase can absorb the difference $(b_X-b_0)/2$. To preserve this spinor the required change in the surrounding curvature is **exactly its negative**. Equivalently,

$$
 B_{\rm env}(X)=-b_X/2=-B_{\rm geom}(X)/4
$$

in charge-weighted units. If magnetostatic Maxwell applies, this also specifies the corresponding change in holding current by taking a curl. Reference deficits, supports and other sources must be accounted for separately. The [source test](knot_inverse.md) rules out assigning the whole job to the isolated normalized zero-mode spinor.

Use the saved [two-field overlap](knot_spacing.md) along the axis, at separation $d=|X|/L$. Put $x=d^2/4$. The normalized cross term is $K=(1+x)^{-3}$. The exact field mismatch relative to the target and the energy of the frozen sum are

$$
 \frac{\|b_X-b_0\|}{3\|b\|}
 =\frac{\sqrt{2(1-K)}}3,\qquad
 U_{\rm frozen}=\frac{\pi^2 Z}{Lq^2}(17-8K).
$$

If the background remains fixed the **field energy alone** has its minimum at coincidence, with no second stationary point for positive axial separation. If the remainder follows the excitation, the energy of the sum returns to $9\pi^2 Z/(Lq^2)$ everywhere. Following preserves a shape. It supplies no preferred height by itself. Neither calculation includes the mechanical work of the sources.

The magnetic helicity of the frozen sum in units $4\pi^2$ is $17/4-2/(1+x)^2$ for positive hand. For example, the normalized mixed integral $\int\alpha_0\wedge db_X/(4\pi^2)$ is $(1+x)^{-2}$. To see this use the positive-curl Fourier polarization from [the overlap calculation](knot_spacing.md). The radial weight for the axial mixed integral is $p^3 e^{-2p}$ with angular factor $(1-u^2)\cos(dpu)$, $u$ the directional cosine. Its angular integral is $4(\sin v-v\cos v)/v^3$ at $v=dp$. The remaining elementary Laplace integrals divided by their value at $d=0$ give the stated factor. The [tests](../tests/test_systems_knot_environment.py) integrate the translated potentials and fields directly in space. The Hopf class of the moving geometric map is unchanged throughout. The helicity of a **sum** of fields need not be an integer.

| Displacement in widths | Relative magnetic mismatch, frozen surroundings |
|---:|---:|
| 0 | 0 |
| 0.5 | 0.1922 |
| 1 | 0.3293 |
| 2 | 0.4410 |

These values are consequences of a specified field split. They are not electron displacements or measured errors.

## What would make the response universal?

Suppose a fixed geometric source would give $B_{\rm geom}$ in the original Maxwell operator. In a linear, translation-invariant transverse channel write its response as $(Z+\Pi(k))B_*=Z B_{\rm geom}$. Obtaining $B_*=3B_{\rm geom}/4$ requires $\Pi(k)/Z=1/3$ at **every populated wave number** of that channel. The earlier profile has spectral support on a continuum. A match at one wavelength cannot guarantee an identical profile. This is an inverse requirement conditional on this response model. It is neither a new constant in BHSM nor an identification of $\Pi$ with a material permeability.

A useful comparison is a reflected field from a plane. A mode of lateral wave number $k$ traveling to the plane and back through a homogeneous static gap is multiplied by $\exp(-2kz)$. Increasing the height by $\Delta z$ with the plane’s response fixed would change the return by $\exp(-2k\Delta z)$. Retaining a quarter-strength subtraction would instead need the reflection coefficient to change by the reciprocal factor. A fixed plane cannot track every displacement. This says nothing against a local environment carried with the particle or more general responsive boundary conditions.

Use the [saved graphene geometry](graphene_registry.md) as a sensitivity test. Set $\Delta z=4.764543$ pm solely because that is the Fig. 4 AA–AB spacing contrast. It is not a measured height change of an electron. At the fundamental wavelengths of the ideal 1° and 2.8° patterns the required multipliers are 1.00492 and 1.01383. At twice the wave number they become 1.00986 and 1.02785. No magnetic response was fitted. The angular dependence is a possible way to distinguish a remote boundary correction from one that travels with the excitation.

## Charge, mass and magnetic moment require separate tests

A given BHSM charged-lepton state has the same electromagnetic generator on both chiralities, and its integrated charge is protected by normalization and continuity including the boundary flux. That part of universality already has a mechanism **once the representation and occupation are given**. The sign of the Hopf number does not set that generator. The [moment calculation](knot_current.md) shows explicitly that holding the integer fixed allows different dipole moments.

A uniform rescaling of Maxwell stiffness leaves the $1/L$ behavior of the held magnetic energy intact. In the separate [Novickis comparison](novickis_comparison.md) a positive two-term dilation energy $aL+b/L$ would select $L_*=\sqrt{b/a}$ and energy $E_*=2\sqrt{ab}$. At fixed $E_*$ and $L_*$ both $a=E_*/(2L_*)$ and $b=E_*L_*/2$ must be invariant. Changing $(a,b)$ from $(1,1)$ to $(2,1/2)$ at fixed product halves the size with exactly the same energy. This comparison neither imports those terms nor assumes a measured electron radius.

More generally, for stable intrinsic coordinates $u_*(s)$ solving $F_u=0$ with positive invertible $K=F_{uu}$ on the physical modes and an environmental parameter $s$,

$$
 u_*'=-K^{-1}F_{us},\qquad
 \frac{dO_*}{ds}=O_s-O_uK^{-1}F_{us}.
$$

One invariant observable requires the right side to vanish. An identical whole state is stronger. Translation, gauge and orientation degeneracies must first be removed. For a physical mass comparison one must isolate the same vacuum pole from the energy of the material and supports. Exchange constants, orbital responses and changes in the energy of a solid can vary while the intrinsic electron remains the same. The saved measurements constrain those environmental changes. They do not establish that one stable intrinsic state is selected in every environment.
