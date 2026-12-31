# How much can the parent do by changing shape?

[Whole system](BHSM_SYSTEM.md) · [Prior cycle test](BHSM_CYCLE.md) · [Continue](BHSM_CONTINUE.md#continue-with-pressure-redistribution) · [Saved calculation](../artifacts/systems/redistribution.json)

**Changing shape can redistribute pressure. If the charged state feels the change only through a common angular radius, the tested motion still loses the mathematical definition of winding.** This holds even after allowing the electromagnetic field, the neutral field and the scalar that sets the mass to respond. A separate inverse test preserves winding throughout a period. It also reveals where charge would have to go and why that example cannot yet describe recovery of the whole system.

We started at `7b63deca`. The [calculation](../scripts/bhsm_redistribution.py) pins the cycle results and their five inputs. It uses the original two occupied spin partners and the compensated reference on the opposite side. The first local recovery and the old field calculation are inputs. There is no reset of the state as the radius changes.

## Follow the pressure through the parent

The middle and the two ends of the enclosure need different things. Moving the middle changes how the angular load bears on each layer. Near the ends the shrinking volume limits which forces a smooth material can carry. A correct total force can conceal a failure at either end.

| Test | What we can now calculate | What remains |
|---|---|---|
| [Changes of angular radius, shear and lapse](redistribution_geometry.md) | The pressure crossing each layer, work during motion and the integrated reaction have a common conservation law. In a test with only two radial stress terms, the median angular radius must fall below **69.7% of the radial scale** at some time. | This bound applies to the specified deformation. Unequal directional stresses, lapse gradients and independent material stresses change the balance. |
| [Contact moving with the material](redistribution_tip.md) | Smooth changes in the geometry leave the sixth-order force at both poles. Two common material weights give the same leading mismatch. | The required first change of the contact profile is fixed by the local angular load. It is absent from a smooth multiplier of the saved label. |
| [Contact adjusting independently](redistribution_normal.md) | The two saved energy readings cannot support a nonzero stationary normal state on the retained domain. For the finite push we recovered the missing force and its pressure at every depth. | The action would have to supply this force or change the normal equation. Matching the integrated pressure still leaves opposite errors near the middle and a pole. |

Two shapes can have the same effective angular radius and squared normal cost while demanding different reactions at the poles. This explains why adjusting one energy coefficient using those two numbers cannot cover nearby shapes. The geometry seen by the charged state and the geometry needed to calculate local stress carry different information.

In the independent-state test let $\rho$ be distance to the pole, $\Pi$ angular pressure trace, $\zeta$ inverse angular ruler and $\chi$ the derivative of energy with respect to normal cost. The missing probability derivative for the saved profile starts as
$$
 U=\frac{12\chi}{\rho^2}-\frac{\Pi}{\zeta\rho}+O(1).
$$
This is an inverse requirement. The force density includes the vanishing profile. It is not a prescription to insert a singular physical pressure. On the tied-label path a different variation instead requires $56\kappa_0\chi\alpha=C$ for a first relative slope $\alpha$ of the contact amplitude, with $\kappa_0$ the leading normal coefficient and $C$ the angular load coefficient. The two requirements must not be combined as separate forces on the same degree of freedom.

## Feed the pressure deformation into the winding calculation

Test the same family used to obtain the pressure threshold. Let $R_p$ be the radial scale, $a$ the log width, $\tan y=e^a\tan x$ and $q$ the amplitude changing the angular radius to $R_p\cos y\,e^{q\cos^2 y}$. Use the [projected angular reading](volume_source.md) with unit lapse. Relative to launch the intrinsic round radius is
$$
 r=\frac{R_p}{R_{p0}}\frac{\zeta(0,0)}{\zeta(a,q)},\qquad
 \zeta(a,q)=\int P_0(x)\sec y\,e^{-q\cos^2 y}\,dx .
$$
The test admits a complete narrowing and widening with $-0.2\le a\le0$ and $-0.55\le q\le0$ from zero, and $|R_p/R_{p0}-1|\le1/128$. The taper interval includes both calculated zero-deficit examples, at about $-0.525$ for the release width and $-0.361$ for the narrowest width. Crossing one of these values alone does not close the pressure integral.

The [saved width estimate](cycle_width.md) and the angular exponential imply
$$
 (127/128)e^{-0.55}\le r < (129/128)1.022,\qquad 0.57<r<1.033 .
$$
With $t=\cos^2 y$ and expectations weighted by the integrand of $\zeta$, the two derivatives of $\log\zeta$ are $\langle (1-t)(1+2qt)\rangle$ in $a$ and $-\langle t\rangle$ in $q$. The latter has magnitude at most one. Since $|1+2qt|\le1$ and $e^{-qt}$ favors larger $t$, the former has magnitude at most the round average of $1-t$. This is below 0.107 by the [round derivative bound](BHSM_CYCLE.md#can-changing-width-alone-move-the-field-far-enough).

Allow total variations of $a,q,\log R_p$ up to $0.4,1.10,0.032$ during the unit conformal period. The strokes need not be synchronized. Then
$$
 {\rm Var}(\log r)\le0.107(0.4)+1.10+0.032<1.175 .
$$
Thus even large changes that reach the pressure thresholds fit inside the [new contraction proof](redistribution_contraction.md), which allows variation 1.2. No speed bound or fitted waveform is needed. This implication assumes that the angular effect enters only by this projected metric. Direct coupling to individual depth modes, an extra connection or a change in the reference carriers requires a separate transfer calculation.

The [neutral calculation](redistribution_neutral.md) first closes the response on modest radius motions. The larger proof tracks separately how a change of mass affects each level. Its real response on the vulnerable ray has kernel $-\cos(4v)\sin v$ at delay $v$. A contraction can help at short delays and have the opposite effect later. Keeping that sign gives a much stronger test than treating every response as helpful.

For $|s|\le\mu_0/30$ including equal initial weights, the upper occupied block becomes singular at some point between conformal times **0.06 and 0.80**. The relative winding then becomes undefined. This holds even with an additional conserved electric current of integrated analytic norm at most 0.0004 under the specified assumptions. The result does not say what integer follows the event or imply decay of a physical electron.

## Work backward from uninterrupted winding

The [inverse field example](redistribution_current.md) tests what changes if the surroundings can carry a current independently. It starts with the same charge and displacement. During a full period of the prescribed breathing radius the electric field reverses repeatedly and a transverse component can carry magnetic energy. The electromagnetic field returns. Both occupied blocks keep a positive minimum singular value and the winding stays **−1** at every time.

There is a cost. In this family the required extra current projection exceeds **71** in the normalized units where the four original legs together can provide at most four. At the end the surroundings retain more than **0.45** of a charge dipole in units where the initial dipole is nearly one. Total charge stays zero. These are requirements of this particular example, not universal thresholds. Its large current projection and the small-current obstruction use different norms.

The extra current was reconstructed by subtraction. No existing parent equation in this calculation produces it. The example shows why the electric field and the local knot can appear to return while the surroundings have yet to recover. It must not be combined with the closed four-leg model as if both had the same sources.

## What would close the remaining gap?

The [parent charge and pressure test](BHSM_CLOSURE.md) now derives the radial current, the polarization contribution and the associated gauge work. It also tests the actual dipole after a period of motion and finds a separate obstruction at the poles.

Derive the normal operator and the electromagnetic current by varying the same material degrees of freedom. The first useful checks are the coefficient near each pole, the radial pressure and energy flux at intermediate cuts, and the charge and current remaining in the parent at the end. If that derivation gives only the common radius and the same four charged legs, the contraction test already applies. If it supplies a different operator, track both singular values and the disturbance relative to its moving reference through the same trajectory.

The reference action, frozen predictions and [18 open requirements](../artifacts/BHSM_PHYSICAL_COMPLETENESS_MATRIX.json) are unchanged.
