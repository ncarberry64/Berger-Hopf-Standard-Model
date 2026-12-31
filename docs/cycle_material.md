# What the material equation requires at a moving pole

[Cycle study](BHSM_CYCLE.md) · [Previous pressure test](recovery_pressure.md) · [Calculation](../src/bhsm/systems/cycle_material.py) · [Tests](../tests/test_systems_cycle_material.py)

**Moving the material supplies a finite inertia for the width. The local equation still fails near each tip under the tested transport law.** Even when the leading pressure singularity is removed, the intrinsic pressure forces a term at sixth order in pole distance. A smooth motion of the existing material cannot receive it. This result applies to the stated profile, kinetic law and angular reading. A different normal state or additional material force must be tested in its own domain.

## Move the material that defines the label

Keep the reflected [join](BHSM_COMPLETE_CHILD_MATHEMATICAL_SYSTEM_V15_39.md) with common radius $R$, proper time, unit lapse and zero shift. On the left cap write $x=\pi/2-2\chi$, $c=\cos x$, $s=\sin x$ and $\rho=\pi/2-x$. The identity angle is $f=\chi$. Both sides are counted once after folding. At fixed radial scale use the [normalized response](../theory/ae3_reciprocal_join_localization_enclosure.md)
$$
 \tau=\frac{\sin^2(2f)}{\int\sin^2(2f)\,dx},\qquad
 F(x)=\int_0^x\tau,\qquad \Lambda=1-F^2,\qquad
 P=\tau g(F),\quad g(F)=15\Lambda^2/8.
$$
The material moves while $g$ stays fixed as a function of the label. Moving the reading on a fixed material is a different experiment. Under $\tan x=e^\epsilon\tan x_{\rm old}$, preservation of cumulative probability gives $F_\epsilon(x)=F_0(x_{\rm old})$. Since $f(0)=\pi/4$ in the reflected chart, the normalization fixes
$$
 \sin(2f_\epsilon)=\frac{c}{c^2+e^{-2\epsilon}s^2}.
$$
The identity branch follows the principal arcsine. The denominator minus $c$ equals $(1-c)[e^{-2\epsilon}(1+c)-c]$. Hence smooth transport on this branch requires $\epsilon<(\log 2)/2$. At equality the departure from the median angle starts quadratically on either half, violating twice differentiable reflection. Beyond equality the sine exceeds one. Differentiating at zero gives $\partial_\epsilon f=sc=\sin(4\chi)/2$, precisely half the $q_4$ direction of the [Lorentzian chart](BHSM_AETHER_LORENTZIAN_CHILD_GALERKIN_V15_44.md).

## Project the actual kinetic term

Use the existing localized join term and the odd Hopf inertia once, with the unit target generator. At identity and at rest write
$$
 V_0=\pi^4R^7/2,\quad C=\int c^3\Lambda\,dx=\frac{22528}{4725\pi^2},\quad X=7/R^2,\quad
 U=\kappa_1X/2+X^4/8,\quad K=\kappa_1+X^3,\quad I=V_0 CK .
$$
In the Lorentzian action $X$ contains $-\dot f^2$. The second velocity derivative of the regular action minus $1/(8I)$ gives the inertia per depth
$$
 m(x)=V_0 c^3\Lambda D,\qquad D=K-\frac{3X^2}{4I^2}.
$$
The fractional reduction of $K$ is bounded above by $3/[4(\pi^4 C/2)^2 7^7]<1.65\times10^{-9}$ for $\kappa_1>0$. Thus
$$
 I_\epsilon=\int m s^2 c^2\,dx=V_0D\,\frac{15675392}{38201625\pi^2}.
$$
This is the width kinetic energy coefficient on the fixed-geometry tangent. Other metric coordinates can carry momentum. Eliminating them would require the constrained kinetic form.

Define $d=2V_0[U-K/(8I^2)]$. At identity the direct spatial variation is $\delta X=(-4\partial_x\delta f+12\tan x\,\delta f)/R^2$. After integration by parts the direct energy gradient is $2V_0D c^3\Lambda'/R^2$. The label gradient is obtained below. Their integral against $sc$ gives the absolute join energy derivative $(d-4V_0D/R^2)2048/(2205\pi^2)$. This follows from $\int Fsc^6\,dx=512/(2205\pi)$. Expanding $F=(2x+\sin 2x)/\pi$ gives the stated inertia by the same trigonometric integrations.

For the increment against the *same* frozen parent the common join gradient subtracts. Use the [saved pressure coefficients](recovery_pressure.md) $A,B,J,D_N$, angular pressure trace $\Pi$ and $\xi=\partial H/\partial N$ for the dressed normal cost. The change of projected acceleration at rest, with all other coordinates held, is
$$
 I_\epsilon\,\Delta\ddot\epsilon=-(B\Pi+D_N\xi).
$$
With $\xi=-A\Pi/J$ to remove the leading incremental pole moment, the result is $\Delta\ddot\epsilon\simeq-0.191144\Pi/(V_0D)$. The positive pressure initially favors narrowing in this projection. This compares forces at the same parent data. It does not imply that the unforced parent itself is stationary or that a smooth solution follows this trajectory.

## Test the equation at each depth

With angular reading $\zeta=\int P/c$ and $V=-\partial_x^2\sqrt P/\sqrt P$, the terms that vary through the normalized label at identity are
$$
 q=dFc^3+\frac{\Pi}{\zeta}g(F)(\sec x)'+\xi g(F)V',\qquad M=\int F q\,dx .
$$
The first term comes from varying $\Lambda$ in both join contributions. Remove that term for a common-parent increment. Since $\delta H=-\int q\,\delta F$ in this part and $\partial_f\log\sin^2(2f)=4\cot(2f)$, its energy gradient is
$$
 h_F=-4\cot(2f)\,\tau\left(\int_x^{\pi/2}q\,dy-M\right).
$$
This is the same [material adjoint](material_reaction.md) used to reconstruct the pressure. No independent skin mode is introduced.

At identity $m\sim8V_0D\rho^6/(3\pi)$. If $M\ne0$ the energy gradient starts as $16M\rho/\pi$. The acceleration demanded by $m\ddot f=-\delta H/\delta f$ would scale as $\rho^{-5}$. Its squared kinetic norm diverges. If $M=0$ then
$$
 q=\left(d-\frac{320\xi}{\pi^2}\right)\rho^3+
       \frac{40\Pi}{3\pi^2\zeta}\rho^4+O(\rho^5),
$$
$$
 h_F+\frac{2V_0D}{R^2}c^3\Lambda'
 =-\frac4\pi\left(d-\frac{320\xi}{\pi^2}+\frac{4V_0D}{R^2}\right)\rho^5
 -\frac{128\Pi}{3\pi^3\zeta}\rho^6+O(\rho^7).
$$
For increments subtract both explicit join terms. A nonzero fifth-order coefficient requires an unbounded acceleration. Even granting its cancellation, the sixth-order force would give a nonzero limit for $\ddot f$ when $\Pi\ne0$. The endpoint value of $f$ is fixed. A compensating energy gradient would have to supply **$+1.29664\,\Pi\rho^6$** at this order in the identity convention. A finite integrated force does not suffice.

## Why simply allowing the width to move cannot repair this term

Keep a smooth reflected material profile with simple poles, $f=b\rho+O(\rho^3)$ on the left, $b>0$, with smooth odd dependence at the collapsing orbit. Allow smooth time dependence of $f$ and the common round radius. Write $\tau=t\rho^2+O(\rho^4)$ with $t>0$. Then
$$
 1-F=t\rho^3/3+O(\rho^5),\qquad
 g=(5t^2/6)\rho^6[1+O(\rho^2)],\qquad
 V=-12/\rho^2+O(1).
$$
The corrections to $\sqrt P$ relative to its leading fourth power begin at orders two and three. Consequently $gV'$ has order three and no fourth power. The join coefficient multiplying $Fc^3$ has an even expansion through order two, including the $\dot f^2$ term. It cannot give a fourth power either. In contrast the angular term contributes $5t^2\Pi\rho^4/(6\zeta)$. With $M=0$ this fixes the sixth-order coefficient of $h_F$ to $-t^3\Pi/(3b\zeta)$.

The explicit spatial join gradient differentiates $c^3\Lambda$ times an even radial derivative, or multiplies $c^3\Lambda$ by an angular derivative beginning at order $\rho^{-1}$. Since $c^3\Lambda$ begins with orders six, eight and nine, neither term has order six. The material momentum and its time derivative start no earlier than order seven because $\dot f,\ddot f=O(\rho)$. These facts exclude a smooth cycle carrying nonzero projected pressure at even one instant **under this particular material transport and force content**. They leave open a changing independent normal state, different reading, nonround closure, additional interaction forces or a different domain. The intrinsic winding result does not fix those missing components.
