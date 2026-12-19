# Which normal problem gives the carrier input?

[Historical collar](BHSM_FOUNDATIONAL_DIRAC_SPIN_GLUE_V14_45.md) · [Material response](../theory/ae3_reciprocal_join_localization_enclosure.md) · [Calculation](../src/bhsm/systems/normal_domain.py) · [Tests](../tests/test_systems_normal_domain.py)

**The sine profile is the lowest even eigenfunction of a particular squared problem.** It has positive normal cost. Reflecting the historical first-order coefficient across the median gives a different matching law. The choice below is a conditional control for distributing the source.

## Keep the entire oriented interval before folding

Use $\rho=2\chi\in(0,\pi)$, median $L=\pi/2$, angular depth $x=L-\rho$ on the left cap and proper length element $R\,d\rho$. Absorb the constant scale in normalization and put $g=J^{1/2}u$. On the identity branch the historical first-order expression becomes

$$
 A=\partial_\rho-h,\qquad h=\tfrac12\cot(\rho/2),\qquad
 h'+h^2=-\tfrac14 .
$$

First take this **single oriented coefficient** on the entire interval. Choose the closed domain $D(A)=H^1_0(0,\pi)$ for the half-density. Hardy's inequality controls $hg$ at zero. Integrating by parts gives

$$
 \|Ag\|^2=\int_0^\pi (|g'|^2-|g|^2/4)\,d\rho-[h|g|^2]_0^\pi .
$$

The boundary term vanishes since $|g(\rho)|^2/\rho\le\int_0^\rho|g'|^2$ and $h(\pi)=0$. The form norm with the added $L^2$ norm is equivalent to the $H^1$ norm. Its squared operator has domain $H^2\cap H^1_0$, with both $g$ and $g'$ continuous at the median. In folded coordinates the two coefficients are $\tfrac12\cot(\rho/2)$ and $-\tfrac12\tan(\rho/2)$, each measured from its own pole. The median form terms are $-\tfrac12|g(L)|^2$ and $+\tfrac12|g(L)|^2$. They cancel exactly.

The squared problem respects reflection. In its even sector the cap conditions are $g(0)=0$ and $g'(L)=0$. The full modes are $\sin(k\rho)$ with positive integer $k$, odd for the even sector, and eigenvalues $(k^2-1/4)/R^2$. Thus the lowest input is $\sin\rho$ at $3/(4R^2)$. Directly, $A\sin\rho=-\sin^2(\rho/2)$. Dirichlet at the regular right endpoint is an **extra choice**. With that endpoint free in the form, $Ag(\pi)=g'(\pi)=0$ instead and $\sin(\rho/2)$ is a non-even zero mode.

## What changes under reflection of the first-order law?

Copying the left coefficient to the other cap in its own oriented coordinate gives $h_R(\rho)=-\tfrac12\cot((\pi-\rho)/2)$ in the full coordinate. Its jump at $L$ is $-1$. The form now contains $-|g(L)|^2$. Distributionally the operator is $-\partial_\rho^2-1/4-\delta_L$, so $[g']=-g(L)$ and an even input obeys $g'(L^-)=g(L)/2$. The reflected zero mode $\sin(\min(\rho,\pi-\rho)/2)$ has precisely this cusp. Enforcing Neumann here would require changing the variation, for example by cancelling the median term. The oriented calculation above has no such contact term.

## Apply the carrier once

For the unit sine input folded onto one cap the probability per angular distance is

$$
 \tau=\frac4\pi\sin^2\rho=|2\sigma'|,\qquad
 \sigma=-\tfrac12+\frac{\rho-\sin(2\rho)/2}{\pi}.
$$

This equality is evaluated at the identity. It supplies no equality of variations for general geometry or material profiles. The retained carrier multiplies the **amplitude** by $\Lambda=1-4\sigma^2$. With $t=-2\sigma$ one has $dt=-\tau\,d\rho$ on the left. Thus

$$
 \int_0^L\tau\Lambda^2\,d\rho=\int_0^1(1-t^2)^2\,dt=\frac8{15},
 \qquad P_*=\frac{15}8\tau\Lambda^2 .
$$

The conditional probability already accounts for both reflected halves after normalization. The output is no longer a sine eigenfunction. Integrating the cross term by parts gives its dimensionless Rayleigh quotient $3/4+(15/8)\int_0^L\tau|\Lambda'|^2\,d\rho>3/4$. Neither value can be inserted as an extra mass or source without a joint variation.

Near a pole $\Lambda\sim8\rho^3/(3\pi)$. Requiring the undressed sine density **after** multiplication would demand an input amplitude proportional to $\sin\rho/\Lambda\sim(3\pi/8)\rho^{-2}$ outside $L^2$. The same obstruction holds for a target zero-mode amplitude linear at the pole. Conversely the actual output $P_*$ has a unique nonnegative preimage up to normalization because $\Lambda>0$ almost everywhere. That preimage is the sine, which fails the first-order zero equation. A phase cannot fix its modulus.

For $J\propto\sin^3\rho$ the undressed physical amplitude diverges like $\rho^{-1/2}$ and the dressed one vanishes like $\rho^{5/2}$. Finite norm and bounded dressed amplitude leave smooth spinor extension and pole dynamics open. A physical solution still needs the varied normal operator, its endpoint domain, the response of the normalized state and carrier, and their contribution to the common stress.
