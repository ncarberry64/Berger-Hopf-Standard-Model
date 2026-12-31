# What a continuing differential can supply at fixed spatial pressure

[Main study](BHSM_ANGULAR_SUPPORT.md) · [Saved constraint](axial_shift.md) · [Full depth inversion](support_streams.md) · [Calculation](../src/bhsm/systems/support_flux.py) · [Tests](../tests/test_systems_support_flux.py)

**The distinction is between creating a current and redirecting an existing one.** Even an optimally placed positive-energy stream bought with the entire larger disturbance could carry less than 1% of the missing angular moment. In a comparison with pre-existing circulation, changing which sense of motion occupies each path can cover about 84% of the original mismatch at unchanged local energy and spatial pressure. The route populations required for this example have to be explained.

In Norman P. Carberry’s clarification the angular momentum belongs to the **spacetime differential**. The pure-energy arrangement selects or restricts possible paths. All coordinates, energies, clocks and angular currents below describe the spacetime side. The orientation of the excitation is held fixed. The signed projected spin and wave terms from the saved calculation are existing entries in the differential’s ledger. If they already describe a proposed stream, it has to replace its earlier entry. Adding it again would double count. The example tests whether an as yet unrepresented part of the differential could meet the constraint.

## First ask how much current is needed

Use signed depth $x$ from the median, $s=\cos x$, $f=\sin^2 x$, and $[X]=\int X\,dx/2$ across both caps. Let $e$ be positive transported energy per $dx/2$ in $rH$ units and $j_z$ the corresponding flux in the angular direction along the chosen Hopf axis, measured by a local normal observer. The rotation generator used by the [shift equation](axial_tensor.md#the-independent-angular-momentum-constraint) acts through $b=2\beta$. Its orbit length per radian is $Rs/2$. Hence $\ell=\zeta s j_z/2$, with $R=\zeta r$. Assume $|j_z|\le e$. This bound tests an independently positive, causal stress component. It need not apply to a signed change of stress or to a bare metric shift.

For a source with $[\ell]=0$ and $E=[e]$, centering at $1/4$ gives
$$
 |M_s|=|[f\ell]|=|[(f-1/4)\ell]|
 \le\frac{\zeta E}{2}\max_{0\le s\le 1}s|3/4-s^2|=\frac{\zeta E}{8}.
$$
The extrema have opposite signs at $s=1$ and $1/2$. One third of the energy moving positively at the median and two thirds moving negatively at $s=1/2$ saturate the bound instantaneously. Thin shells are limiting measures.

In the [fixed-position comparison](axial_shift.md#changing-only-the-velocities-cannot-pay-for-it) the saved mismatch is $M=.02677429$ and $D=4A+2V$. Even allowing arbitrary wave velocity adjustments, the minimum required opposing moment with a cost-free additional source is $M-\sqrt{D E_*}=.00980018$ at $E_*=.00040389329$. A newly funded stream has capacity at most .00005358. Charging its cost alongside that of the constraint gives a stronger result,
$$
 H_{\rm add}\ \ge\ E+\frac{\max(0,M-\zeta E/8)^2}{D}.
$$
The right side has strictly positive derivative for $E\ge0$ because $2M(\zeta/8)<D$. Even the best independent purchase of positive streams cannot reduce this lower bound. This conclusion assumes fixed positions, fixed projected source, zero added net generator and no release of other stored energy.

## How long can the angular moment persist?

For an explicit transport control, consider uniform phases of null geodesics in the frozen round differential. This is a possible kinematic comparison only. The rules of motion through the actual gaps have yet to be derived. On a unit four-sphere a great circle is $X=A\cos\eta+B\sin\eta$ for orthogonal unit vectors $A,B$, with $\eta=t_{\rm proper}/R$. Choosing the phase origin gives
$$
 \sin x=\sqrt{1-a^2}\sin\eta,\qquad
 |v_{\rm tangent}|=a/s,\qquad |v_x|=\sqrt{1-a^2/s^2} .
$$
The parameter $a$ lies between 0 and 1. It is the smallest $s$ reached on the orbit. The projected angular path is a great circle of $S^3$ with fixed direction in the invariant frame. Let $n$ be the cosine of this direction to the selected axis. The generator per unit energy is $\zeta a n/2$ and the time mean of $f$ is $(1-a^2)/2$. The mean squared angular speed is $a$, obtained by integrating $a^2/s^2$ over the phase. The radial pressure per energy is $1-a$ and the excess of axial over mean transverse angular pressure is $a(3n^2-1)/2$.

For any steady ensemble with total generator zero, normalize the positive energy distribution to unit mass and denote the mean by $\mathbb E$. Then
$$
 M_s=\frac{\zeta E}{4}\mathbb E[a(1-a^2)n],\qquad \mathbb E[an]=0 .
$$
Subtracting $1/4$ within the last polynomial gives $|M_s|\le\zeta E/16$. The two impact parameters 1 and $1/2$ with the same weights and signs as above attain equality over complete routes. Their angular pressure excess is $2E/3$ and their radial pressure is $E/3$. Angular compensation alone can add pressure where the original state already has an excess.

| Conditions on the added positive stream | Absolute energy needed to carry .00980018 in $rH$ units |
|---|---:|
| Instantaneous causal bound | 0.07388 |
| Uniform phases of complete null routes | 0.14775 |
| Same routes, no positive integrated axial pressure excess | 0.23918 |
| Same routes, unchanged zero axial excess at every depth | 0.25592 |

These are separate sharp lower bounds on **absolute** stream energy for the specified moment. They do not charge again for an existing background, price a redirection interaction or assert that the rest of the balance can be attained.

### The two pressure restrictions

Set $t=1/\sqrt5$, $b=1-t+t^2$, $k=\sqrt{3t}(1-t)/6$. For nonpositive mean axial excess, $\mathbb E[a(3n^2-1)]\le0$. Either choice of sign gives
$$
 \pm\mathbb E[a(1-a^2)n]\le
 \mathbb E\!\left[a\big(\pm(b-a^2)n-k(3n^2-1)\big)\right]
 \le\max_{a\in[0,1]}a\left(k+\frac{(b-a^2)^2}{12k}\right).
$$
The last step completes the square. The derivative changes sign at $t$ and at one higher stationary point, a minimum. The maximum $2\sqrt{t/3}/5$ is shared by $a=t,1$. Equal energies at $a=1,t$ with $n=\sqrt{t/3},-1/\sqrt{3t}$ respectively attain the opposing sign.

For **zero local** excess the additional constraint is stronger. Let $dW$ denote the joint energy measure in $a,n$. At each $s$, angular pressure is weighted by $a^2/s^2$ and the depth residence factor $2s/(\pi\sqrt{s^2-a^2})$. The projection of $a^2(3n^2-1)dW$ against $1/\sqrt{s^2-a^2}$ must vanish throughout. This Abel transform is injective. Integrating the transform against $s/\sqrt{r_0^2-s^2}$ up to $r_0$ gives $\pi/2$ times the cumulative measure, by reversing integrations. Any atom at $a=1$ is separately detectable on the median. Hence $\mathbb E[n^2\mid a]=1/3$ for each populated positive impact parameter, almost everywhere. This gives $|\mathbb E[n\mid a]|\le1/\sqrt3$. The second row’s bound decreases by the same factor in moment per energy. The two pressures match locally for $n=\pm1/\sqrt3$ with azimuths distributed uniformly.

## A smooth control that preserves the entire spatial stress

Use the impact density $3Ea^2\,da$. Take equal incoming and outgoing radial senses, uniform angular positions and uniform azimuth on either cone $n=\pm1/\sqrt3$. The phase density per $dx/2$ is $2s/(\pi\sqrt{s^2-a^2})$ on $a<s$. Its integral over the impact density gives
$$
 e(s)=3Es^3/2,\qquad P_{xx}=P_{11}=P_{22}=P_{zz}=e(s)/4 .
$$
Here $x$ denotes the normal direction. All spatial off-diagonal pressures vanish. These formulas follow by substituting $a=s\sin u$ and integrating the second powers of the direction cosines. They are independent of the two cone fractions. The angular momentum changes with those fractions. The inward and outward passages cancel radial transport of angular momentum on each shell. An individual orbit carries a constant generator. Uniform phases therefore sustain this pattern indefinitely on the prescribed frozen background without a fresh energy payment each turn.

The prior angular source starts at $+Cs^6$ at each pole. For this density, a mean $n$ proportional to $a^j$ produces a leading power $s^{j+4}$. A simple even polynomial with the needed tip power and zero net generator is
$$
 \mu(a)=\mathbb E[n\mid a]=\kappa a^2(a^2-3/4),\qquad
 p_\pm(a)=\tfrac12(1\pm\sqrt3\,\mu(a)).
$$
The ratio $3/4$ follows from $\int_0^1a^7da/\int_0^1a^5da$. The polynomial is a trial, with no uniqueness claim. Probability bounds give $|\kappa|\le4/\sqrt3$. Direct integration gives
$$
 \ell(s)=\frac{3\zeta E}{\pi}s\int_0^s\frac{a^3\mu(a)}{\sqrt{s^2-a^2}}\,da
 =-Cs^6(1-8s^2/7),\qquad C=\frac{6\zeta E\kappa}{5\pi},\qquad
 M_s=-\pi C/256 .
$$
The single normalization cancels the [saved leading tip term](axial_tensor.md#the-independent-angular-momentum-constraint). For transverse canonical profiles $U_i$ and $\rho$ distance to a pole,
$$
 C=\frac{8\Omega_\tau}{3\pi}\sum_i |U_i'(0)|^2=1.831878 .
$$
The calculation reconstructs these slopes from the saved modal projections. It uses neither the required 36.6% nor the bulk residual to choose the populations. Since the primitive of the added term is $-Cs^7\cos\rho/7$, the total primitive is $O(\rho^9)$ and the corresponding axial shift derivative is $O(\rho)$. This removes the leading logarithm in this one constraint. Other regularity and pressure conditions remain.

* The cone family needs $E\kappa=4.51905$ and hence at least **1.95681** in pre-existing stream energy.
* Its moment is **−0.02248053**, opposing **83.96%** of the saved angular mismatch. The residual moment is +0.00429377.
* With all other projected data frozen, the axial constraint costs **0.00002664**, about **6.60%** of the larger saved excess. Two independent spatial quadratures agree to better than $10^{-12}$.

## What would select these paths?

The trial requires a change of preferred sense at $a=\sqrt{3/4}$. Larger excursions and shallow passages carry opposite generator. At the minimum cone energy, changing equal populations into the required pattern would redirect at least $\int_0^1 3a^2|p_+-1/2|\,da=20.77\%$ of the energy between signs if each route retains its impact parameter. The two impact bands carry opposite total generators of magnitude 0.09484 each. This is a sorting requirement on a possible preparation. It is distinct from transmission through a planar opening.

A lossless reversible two-channel map with no additional inputs or channels preserves an initially equal incoherent pair. Its transition matrix is doubly stochastic, so multiplication by $(1/2,1/2)$ returns the same pair. A biased incident distribution, correlations with other routes or exchange with the parent would need to be demonstrated. The fixed ensemble establishes compatibility with continuing motion, while the [full inversion](support_streams.md) examines the required depth distribution. This symmetric control supplies no odd shear, no process for sorting after a disturbance and no proof of recovery. In particular, if the proposed flow is already represented by the projected current, the angular ledger must first be rebuilt with that identification.
