# What can an observer outside the loop distinguish?

[Particle identity](BHSM_PARTICLE_IDENTITY.md) · [Direction review](BHSM_DIRECTION_REVIEW.md) · [Calculation](../src/bhsm/systems/identity_exterior.py) · [Tests](../tests/test_systems_identity_exterior.py)

**An observer measuring only total electric flux could confuse a loop with a concentrated patch. Resolving the field around the tube separates the two in this optical model.** The saved loop looks identical at every angle around its core. Moving the same dominant charge into one short arc would produce a detectable first angular variation, even if we rearranged the compensation. This is a conditional test of a defined observation. It leaves open what a distant detector can resolve and whether the physical particle should itself be identified with a loop.

## Work backward from the measurement

Use the same fixed unit round optical three-sphere as the [spatial charge reconstruction](sm_surface_flux.md). Let $z_1=\sqrt y\,e^{i\phi}$ and $z_2=\sqrt{1-y}\,e^{i\psi}$. Write $A=4y(1-y)$. The metric and normalized volume are

$$
 ds^2=dy^2/A+y\,d\phi^2+(1-y)\,d\psi^2,\qquad
 d\mu=dy\,d\phi\,d\psi/(2\pi)^2 .
$$

The tube $a\le y\le1$ wraps the core $y=1$. Its boundary can move through this reference frame. No tube here is selected as a physical child boundary. Write $F_1$ for the angular average of $F e^{-i\phi}$ over both angles. The observer needs normal and tangential electric data on the whole cut, taken from outside, with no singular source sheet on the cut. A single distant point or a total flux reading lacks that information.

First consider the longitudinal electric field $E=-dV$, where $-\Delta V=\lambda\rho$ uses the saved Gauss coupling. The regular harmonic test function $u(y)e^{-i\phi}$ obeys

$$
 (Au')'=u/y,\qquad
 u(y)=y^{-1/2}\,{}_2F_1(-1/2,1/2;1;1-y),\qquad u(1)=1 .
$$

Substitution gives the radial equation. Integrate from the core where $Au'=0$. While $u$ is positive, $Au'(y)=-\int_y^1 u(s)/s\,ds<0$ for $y<1$, so $u$ increases toward the cut and stays positive. Thus $1\le u(y)\le u(a)$ throughout the tube. Multiply the first mode of Gauss's equation by $u$, subtract the harmonic equation times $V_1$, and integrate. The core term vanishes by regularity. This leaves

$$
 M=\int_a^1 u\rho_1\,dy,\qquad
 \lambda M=A(uV'_1-u'V_1)\big|_a
            =-A(u E_{y,1}+i u' E_{\phi,1})\big|_a .
$$

The electric components here are coefficients of $dy,d\phi$ in the covector. The orthonormal readings are $\sqrt A E_y,E_\phi/\sqrt y$. Any changed charge entirely outside the cut contributes a regular harmonic potential inside, so its contribution to this combination is zero. The exterior can hide part of either field component separately. The combination measures a weighted interior moment independent of that freedom. A rotation of the azimuth changes the phase of $M$ and leaves $|M|$ unchanged.

Define $R$ as the root mean square of the two orthonormal readings retaining just the conjugate pair of first modes, averaged over the cut. Cauchy's inequality gives

$$
 R^2=2(A|E_{y,1}|^2+|E_{\phi,1}|^2/a),\qquad
 R/\lambda\ \ge\ \sqrt{2}\,|M|/\sqrt{A u^2+A^2 a (u')^2}\big|_a .
$$

## Allow the compensation to move

Use two nonnegative occupations each of total weight $G$. Choose the dominant sign inside the tube as positive and reverse the choice for the conjugate state. Let $P,N$ be the two weights inside the tube, $Q=P-N>0$. The comparison fixes only $G$ and $Q$ at one cut. It allows either occupation to move arbitrarily, even beyond the dynamics of the retained sector.

Suppose a fraction $r$ of $P$ lies within $\theta<\pi/2$ of some azimuth $\phi_0$. The real projected weight there is at least $c=\cos\theta$. Give the remaining positive occupation and all interior compensation their strongest possible opposing projection, of magnitude $U=u(a)$. Then

$$
 \operatorname{Re}(e^{i\phi_0}M)
 \ \ge\ Prc-U[P(1-r)+N]
 \ =\ P[r(c+U)-2U]+UQ
 \ \ge\ G[r(c+U)-2U]+UQ .
$$

The final step uses $P\le G$ and $r(c+U)\le 2U$. In particular

- If the full dominant interior occupation is in the arc, $|M|\ge\max(0,Gc-U(G-Q))$. Hiding that patch would require $N/P\ge c/U$ while the inventory permits at most $1-Q/G$.
- If the measurement is zero, $r\le\min(1,U(2-Q/G)/(U+c))$. Two opposite patches could still give zero. A first mode alone cannot identify a unique shape.

The retained charge density depends only on $y$. Its first moment vanishes identically at every time, including on a changing cut $a(t)$. The electromagnetic fields retained in this chart have the same angular symmetry. Angular responses of the parent in other variables cannot be substituted for a charged first harmonic.

## Apply the test to saved cuts

Reuse the five occupied states at [1174](../artifacts/systems/parent_patterns_history.json) and [1430](../artifacts/systems/sustained_motion_history.json). The calculation reads the occupations and their scalar Gauss coefficients without advancing a history. The diagnostic half angle is 60° around the loop. The earlier [ball comparison](sm_surface_arc.md) used the same numerical angle for a different region. Neither choice sets a particle size. The table uses the undisturbed histories, rounded to five decimal places. The last two columns apply to the hypothetical fully concentrated arc.

| Trip | Cut $a$ | Net $Q$ | Maximum fraction allowed by zero first mode | Lower estimate for $\lvert M\rvert$ | Lower estimate for $R/\lambda$ |
|---|---:|---:|---:|---:|---:|
| 1174 | 0.4 | 0.80981 | 0.86086 | 0.25143 | 0.24679 |
| 1174 | 0.5 | 0.83937 | 0.82246 | 0.30467 | 0.32390 |
| 1174 | 0.6 | 0.80981 | 0.82955 | 0.28126 | 0.33038 |
| 1430 | 0.4 | 0.90429 | 0.79252 | 0.37491 | 0.36799 |
| 1430 | 0.5 | 0.91421 | 0.76942 | 0.39568 | 0.42065 |
| 1430 | 0.6 | 0.90429 | 0.76370 | 0.38992 | 0.45801 |

At the midpoint, hiding the whole patch needs at least 41.1% as much compensating as dominant weight inside. At most 16.1% and 8.6% respectively is available. Across all five histories and all three cuts, the lower estimates for the fully concentrated $|M|$ exceed 0.251 at 1174 and 0.374 at 1430. These are numerical evaluations in optical units without interval certification, empirical calibration or fitted amplitude.

## What changes when the boundary moves?

The longitudinal projection is an equal-time calculation. A local observer generally has access to the full electric field. Assume Gauss's law $\operatorname{div}E=\lambda\rho$ and Faraday's law $dE=-\partial_t B$ in the same fixed chart and time, with $B$ the magnetic flux two-form. The first Gauss mode is $(AE_{y,1})'+iE_{\phi,1}/y$. Integrating by parts as above leaves the extra interior term $-i\int_a^1 Au'(E'_{\phi,1}-i E_{y,1})\,dy$. Define

$$
 W(t)=\int_{a(t)}^1 Au' B_{y\phi,1}\,dy .
$$

Faraday's law and the derivative of the lower limit give the full relation

$$
 \lambda M=
 -A\left[uE_{y,1}+i u'(E_{\phi,1}-\dot a B_{y\phi,1})\right]_{y=a(t)}
 +i\dot W .
$$

Thus a moving cut requires both its velocity correction and the change of magnetic storage. The tests use a smooth vector potential whose first coefficient is $(1+t)y^{3/2}(y-1/2)^2\,d\phi$. At $t=0$ and $a=1/2$ both boundary fields vanish while the interior charge moment is nonzero. Instantaneous full field data alone can therefore miss the signal. Averaging supplies a test of a persistent oriented moment if the endpoint term $i(W(t_1)-W(t_0))/(t_1-t_0)$ is known, zero or bounded sufficiently tightly. A revolving patch can average away.

This calculation establishes a test of the proposed charge distribution. It supplies neither a preferred detector or surface nor a rule for when pressure and current create that distribution. A different physical metric, a nonuniform moving cut or a surface charge sheet would require its own boundary calculation.
