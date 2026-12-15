# Which part of a shared gravitational response can motion and light recover?

**Three exterior force readings identify one length in the conditional spherical R1 model.** They also predict a ratio of optical readings that survives independent calibration and a uniform mass sheet. Even perfect measurements of both exterior curves leave different interiors indistinguishable.

The [saved gravity calculation](systems_gravity.md) specifies a positive compact spherical mass, the regular weak-metric branch of the cubic scalar action, negligible pressure in the retained equations, and the same potential for motion and light. Its inputs come from *Cubic-Galileon Scalar–Metric Bridge* and the *R1 local coupling derivation*. This inverse check uses the four endpoints of the [archived control](../artifacts/systems/baseline.json) in the same order. All readings below are synthetic. The code uses no observational target.

## From a motion curve to a scale

Let $r$ and $R$ denote radii and impact parameters in a common length unit. Set $p=r_V^3>0$ in those units. Write

$$
 F(u)=\frac{2}{1+\sqrt{1+u}},\qquad
 H(u)=\int_0^{\pi/2}\cos\theta\,F(u\cos^3\theta)\,d\theta .
$$

A motion reading is proportional to $r^2$ times the inward acceleration. A light reading is proportional to $R$ times the unreduced bending angle. The ideal straight-ray projection and the adopted nuisance terms give

$$
 D(r)=a+b F(p/r^3),\qquad
 Y(R)=c+d H(p/R^3)+e R^2,\qquad b,d>0 .
$$

Allow separate constant enclosed-mass offsets, positive response gains and a uniform projected density sheet. These are freedoms of the readout. Adding physical matter can change the solution and would require recalculating it.

At $r_1<r_2<r_3$, take $x_i=r_i^{-3}$. The ratio

$$
 C=\frac{D_3-D_2}{D_3-D_1}
   =\frac{\int_{x_3}^{x_2}g_p(x)\,dx}{\int_{x_3}^{x_1}g_p(x)\,dx},
 \qquad g_p(x)=-pF'(px)>0
$$

cancels $a,b$. To see why it identifies $p$, put $s=\sqrt{1+px}$. Direct differentiation gives

$$
 \partial_{\log p}\log g_p(x)=-\frac12+\frac1s+\frac1{2s^2}.
$$

This decreases strictly with $x$. Its average with weight $g_p$ on the short interval exceeds the average on the full interval. Their difference is the logarithmic derivative of $C$, so $C$ increases strictly with $p$. Two motion samples alone allow any positive $p$ after adjusting $a,b$. Three distinct samples give at most one solution. Existence still requires the measured ratio to be in range.

The [implementation](../src/bhsm/systems/metric_response.py) encloses that solution by two bisections with rational endpoints and outward square roots. A missing bracket or unresolved sign stops the calculation. Rescaling all radii by a factor $k$ rescales $p$ by $k^3$. A physical length therefore requires an independently calibrated distance.

## The fourth optical reading is a check

Set $z_i=R_i^2$ and $s_i=(Y_{i+1}-Y_i)/(z_{i+1}-z_i)$ for four increasing radii. The three slopes decrease strictly. Indeed for each ray component $f(z)=F(Az^{-3/2})$, $A>0$, the logarithmic slope $h=d\log f/d\log z$ equals $3(1-1/\sqrt{1+Az^{-3/2}})/4$. It lies between zero and one and decreases. Hence $z^2 f''/f=h(h-1)+dh/d\log z<0$. Positive angular averaging preserves strict concavity.

The ratio $L=(s_2-s_3)/(s_1-s_3)$ cancels $c,d,e$. Calculate $L$ directly from the motion-derived $p$ using $H$ in place of $Y$. The first three optical readings now require

$$
 Y_4=Y_3+(z_4-z_3)\left[s_2-\frac{L}{1-L}(s_1-s_2)\right].
$$

This is a complete four-point shape check for exact data with the stated nuisances. Given decreasing slopes, any first three readings determine a positive gain by matching their first slope difference. Their remaining linear part fixes the sheet and the offset. The fourth equality is then necessary and sufficient. For bounded input intervals, disjoint predictions exclude the common response. Overlap alone leaves joint feasibility unresolved.

For $0\le u\le1/2$, expanding the regular root of $F+uF^2/4=1$ gives

$$
 H(u)=\sum_{n\ge0}\frac{\binom{2n}{n}}{n+1}(-u/4)^n I_{3n+1},
 \quad I_j=\int_0^{\pi/2}\cos^j\theta\,d\theta.
$$

Use $I_0=\pi/2$, $I_1=1$, $I_j=(j-1)I_{j-2}/j$. Successive term magnitudes decrease by a factor at most $u$. Truncations through 65 and 66 enclose the integral. The code uses the [existing rational intervals](../src/bhsm/systems/phase_bounds.py) and monotonicity in $u$. A separate test integrates the original ray at high precision.

## What the saved geometry resolves

Use radii $(3/2,8/5,5,11/2)$, motion $7+3F$ and light $11+5H+2R^2$. The generating control has $p=1$. The inversion receives only the first three motion readings, radii and a search bracket $[1/2,3/2]$.

| Synthetic check | Consequence |
|---|---|
| Nominal motion | The optical ratio must lie in $[0.0665226957376,0.0665226957377]$. |
| Independent absolute errors up to $10^{-6}$ per reading | Motion encloses $p$ in $[0.99930263,1.00069752]$. |
| Replace the optical scale cube alone by $3/2$, keeping these error bounds | Its first three light readings and the original motion require a fourth in $[76.49512289,76.49598776]$. The supplied interval $[76.49338369,76.49338570]$ is disjoint. |

These illustrative errors apply to normalized readings. They do not set an instrument requirement.

**An exact ambiguity survives even with arbitrarily many exterior samples.** Take two unit-radius bodies with densities proportional to $1-r^{2n}$ inside, zero outside, for $n=1,2$. Normalize to equal total mass. The enclosed fractions are $r^3(2n+3-3r^{2n})/(2n)$ inside. At half radius they are $17/64$ and $109/512$. Every exterior force sample and every point on every exterior ray sees the same enclosed mass. Both curves therefore agree identically in this approximation. The experiment cannot recover the interior profile, absolute response strengths under the allowed calibrations, or a microscopic source law. Changing slip, introducing long-range matter, or changing the outer geometry requires a new transfer calculation.

Run `python -B -m pytest -q tests/test_systems_metric_response.py` from the checkout.
