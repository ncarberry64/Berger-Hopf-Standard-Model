# Can the weak modes settle without locking their phases?

[Interpretation](BHSM_TWO_CIRCULATIONS.md) · [Projection](fifth_return.md) · [Exact sign calculation](../src/bhsm/systems/region_norm.py) · [Certificate](../artifacts/systems/region_norm.json)

**There is no nonzero trajectory that stays forever inside the tested box of the autonomous fifth-degree mode equations.** This statement covers mixtures with one or two zero components and arbitrarily changing phase differences. It also covers a return up to an overall spatial rotation. It concerns the coordinates of disturbances around an occupied state. The norm used here is neither the total physical energy nor a local measure of circulation.

## Why it is useful to change the test

The unprojected retarded expansion uses growing complex exponentials as its parameters. Growing contrasts in those parameters are informative about the spatial response, but a test of saturation should also let the amplitudes themselves feed back. Use the [existing projected coordinates](../scripts/bhsm_fifth_return.py) $b=a+P_3(a)+P_5(a)$. The projected vector field, with optical time $t$, reads

$$
 \dot b=-i\,\mathrm{diag}(z)b+V_3(b)+W_5(b),\qquad W_5=V_5-DV_3[P_3].
$$

The last term follows from using $b$ consistently in the cubic term. All 18 cubic and 60 quintic products remain, including the contribution mediated by changes to the mean. There is no averaging over fast phases and no drive independent of $b$. This is the vector field through the indicated order in the inherited chart. Results need not agree with a different truncation or an additional independent incoming mode.

The original componentwise rate test can be inconclusive, especially when a component is almost absent. Instead take the real inner product of the whole vector field with $b$. Let $a_i^*>0$ denote the reference **magnitudes**, and put $R=\max_i |b_i|/a_i^*$. At both primary orders 16 and 24 the [calculation](../scripts/bhsm_region_norm.py) gives

$$
 \frac12\frac{d}{dt}\|b\|^2 > 10^{-4}\|b\|^2,\qquad 0<R\le1/5.
$$

Using the alternative norm $\sum_i|b_i/a_i^*|^2$ gives the same rate bound for $0<R\le1/10$. Either inequality excludes an indefinitely bounded nonzero solution inside its respective box. For example, a solution with $0<R(0)<1/5$ must leave the first box by $10^4\log(\|a^*\|/(5\|b(0)\|))$ in the autonomous polynomial system. A positive lapse preserves the sign under a forward change of time coordinate. The numerical time limit is specific to optical time. The calculation gives no reliable physical lifetime.

## Proof on the recorded coefficients

1. Set $b_i=a_i^*x_i$. Multiply each term in $\dot b_i$ by $\bar b_i$, or $\bar b_i/(a_i^*)^2$ in the second test. Subtract the requested positive rate times the corresponding squared norm. The real linear oscillations cancel out of the real part.
2. Group the resulting terms of degrees 2, 4 and 6 by powers of $|x_i|$ and their net phase. Conjugate the reversed phases before adding. A complex amplitude $c$ has real contribution bounded below by $-|\Re c|-|\Im c|$ for an unknown phase. Retain the signed real value at phase zero. Allow an independent 1% change to each linear growth rate and to each real and imaginary entry **before grouping** the cubic and quintic rates.
3. Parse the stored floats as exact binary rationals. Write $|x|=R\,v$ with one component of $v$ equal to one. Cover the other two entries on $[0,1]^2$ by dyadic rectangles. On each face use the appropriate corner for each monomial lower bound. After dividing by $R^2$ this gives $A+B R^2+C R^4$. Check the endpoints and any interior minimum in $R^2$. The archived face minima are positive. This uses the same [rational arithmetic](../src/bhsm/systems/sixth_direction.py) as the proper-time tests.

## A larger-amplitude control

Start with only the mode near $-3$. For $R=0.2$ its logarithmic derivative is positive. At $R=0.5$ the derivative is negative. Its first intervening zero occurs at 0.43240 and 0.43135 for orders 16 and 24 respectively. At the latter point the other two normalized coordinates are driven at magnitudes $1.78\times10^{-7}$ and $1.97\times10^{-6}$. A zero instantaneous radial derivative does not give an invariant single-mode solution. Nor does this test exclude a different nonlinear orbit outside the box. Terms beyond fifth degree have no established error bound at these strengths.
