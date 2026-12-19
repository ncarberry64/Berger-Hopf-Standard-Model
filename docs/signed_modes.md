# What paired momentum levels can tell us

[Four physical questions](BHSM_ENVIRONMENT.md) · [Local charged calculation](systems_charged.md) · [Moving pole](pole_inertia.md) · [Implementation](../src/bhsm/systems/signed_modes.py)

**Three paired levels can separate a change of rest energy from a change of inertia in a restricted local response. Even perfect first derivatives at every momentum can miss a term needed for magnetism and gravity.** This gives a test for a future transfer of the [saved carrier directions](carrier_response.md) into normalized particle states.

## Start with the existing local operator

Use the positive branch of $H_0=mX+pZ$, with the Pauli matrices in the left/right basis, $m>0$, and signed slice momenta $p=\pm p_n$, $p_n=(n+3/2)/R$. The [earlier calculation](systems_charged.md) supplies this slice projector. Its separated short-delay kernel is a different quantity from the energy shifts required here.

Consider the part of a normalized Hermitian perturbation with real constant coefficients

$$
\delta H=a\,\mathbf 1+bX+dY+(c+v p)Z.
$$

This is an explicitly testable restriction on a local input. It allows both a signed diagonal difference and a change of momentum coefficient. It excludes other momentum or frequency dependence. The momentum must be calibrated independently. At fixed mode label a change of radius alone contributes $-\delta\log R$ to the apparent $v$. Use a common physical momentum chart or correct for that effect first.

For $E=\sqrt{m^2+p^2}$, contract against $(\mathbf 1+H_0/E)/2$. The first-order energy change is

$$
D(p)=a+(mb+cp+vp^2)/E .
$$

Take both signs at each level. The odd combination $E[D(p)-D(-p)]/(2p)$ must be the same $c$ throughout. The even combination satisfies

$$
F(E)=E[D(p)+D(-p)]/2=vE^2+aE+mb-vm^2 .
$$

Thus the energy response of either sign at every higher level follows from three paired levels. Use an additional level for rejection. Two levels are insufficient since adding $\lambda(E-E_0)(E-E_1)$ to $F$ leaves both fixed and can change its rest extrapolation.

On the continuous local symbol at $p=0$, the [moving minimum formulas](pole_inertia.md) now give

$$
\delta M=F(m)/m=a+b,\qquad
\delta p_*=-c,\qquad
\delta I=F(m)/m-F'(m)=b-2mv .
$$

The derivative of $E(p)$ at rest vanishes and its third momentum derivative is zero. The curvature change is $2v/m-b/m^2$. In particular a constant identity shift changes the energy without changing the curvature. A pure $X$ insertion moves both equally. The compact slice contains no $p=0$ sample. The extrapolation requires the assumed local form and a justified interpretation of continuous momentum.

**How to use the archived witness.** If the two boundary changes enter as a diagonal local insertion in this same basis with equal conversion factor, their mean contributes to $a$ and their half-difference to $c$ up to orientation. The latter would move the signed rest point at first order, with no first-order shift in the rest energy. Mixing into $X$, motion of the kinetic coefficient, or different leg factors changes that conclusion. The common conversion, basis identification and even the existence of such a local dispersion are open. The two chiral boundary entries are not a pair of observed positive-energy shifts at opposite momenta.

## Why infinitely many levels can still miss a response

The projector annihilates $Y$ at every $p$. A second variation can detect it. For a second source $s$ entering with the same polynomial form let $d_s$ be its $Y$ coefficient. Denote explicit mixed coefficients by $a_{\epsilon s}, b_{\epsilon s}$. At the moving minimum the mixed energy shift is

$$
M_{\epsilon s}=a_{\epsilon s}+b_{\epsilon s}+d_\epsilon d_s/m .
$$

At fixed zero momentum there would also be $c_\epsilon c_s/m$. Minimization cancels this term since the total $Z$ component can be set to zero locally. A magnetic reading uses $-\partial_B M$ and a passive clock reading uses $\partial_\phi M$. These formulas require normalized source derivatives in a common basis. A rephasing of the basis also changes mixed coefficients. In particular a pure rotation of $mX$ into $Y$ has a compensating second derivative of its $X$ component.

The following dimensionless controls illustrate the ambiguity. Write $H=A\mathbf 1+X_1 X+Y_1Y+Z_1Z$ and choose

$$
\begin{aligned}
 A&=2\epsilon-B+2\phi-\epsilon B+5\epsilon\phi,\\
 X_1&=2+3\epsilon,\qquad Y_1=\pm2\epsilon+B+2\phi,\\
 Z_1&=(1+\epsilon)p+5\epsilon-2B+3\phi .
\end{aligned}
$$

Both choices agree on all first-order energy readings, including the separate field and clock slopes. At $R=1$, the code reconstructs the first response at $n=0,1,2$, checks $n=3$ and independently reduces the scalar inverse determinant $(E-A)^2-X_1^2-Y_1^2-Z_1^2$ with the pole solver.

| Sign | $\delta M$ | $\delta p_*$ | $\delta I$ | $\delta\mu$ | $\delta P$ |
|---|---:|---:|---:|---:|---:|
| Plus | 5 | −5 | −1 | 0 | 7 |
| Minus | 5 | −5 | −1 | 2 | 3 |

These are tests before imposing closed boost or universal lapse coupling. A producer that enforces these additional laws has to demonstrate their cancellations. The first measurements to add are a spin-resolved mixed field response and a mixed clock response on the same state, or the corresponding off-diagonal matrix elements **and** direct mixed terms. More unperturbed energy levels alone cannot recover them.

[Tests](../tests/test_systems_signed_modes.py) · Run `python scripts/bhsm_environment.py --section signed_modes`.
