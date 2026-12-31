# Where is the differential on the smooth hypersphere?

[Author’s account](BHSM_FLOW_RECALL.md) · [Stationary streams](circulation_streams.md) · [Calculation](../src/bhsm/systems/electron_profile.py) · [Checks](../tests/test_systems_electron_profile.py)

**The geometry contracts slightly relative to the homogeneous comparison. The passing flow carries less energy everywhere than it would there.** The charged excitation, its compensating vacancy and their electromagnetic field almost exactly fill the difference. The strongest relative contraction occurs where signed charge crosses zero. The steepest change in the density of passing paths occurs much nearer the circle of concentrated charge.

These statements apply to the stored smooth, stationary, opposed pair with winding input five. The readings use observers normal to the specified optical time slices. The pressure and energy are frame dependent. Distances on a slice and the comparison of volume elements require the stated slicing and identification of positions.

## Compare the same surface under two loads

Use $y=\cos^2 x$ and the optical metric

$$
 ds^2=R^2 S^2[-d\tau^2+dx^2+\cos^2x\,d\phi^2+\sin^2x\,d\psi^2].
$$

Move from the charged circle at $x=0$ to the charge zero at $x=\pi/4$. The second half interchanges the circles and reverses the charge. Compare orbits with the same ratio of the two ordered circle lengths, $\sqrt{y/(1-y)}$. This fixes the matching independently of a radial coordinate label on this stationary branch. Lengths below use $R$ as unit. Normal-frame energies and pressures are multiplied by $2\pi^2R^4$. The [stationary stress](circulation_stress.md) in optical units must therefore be divided by $S^4$. Charge integrates directly in the canonical $dy$ measure.

Remove both occupations and the common electromagnetic field. Hold $R$, $\gamma$, $\ell=\Lambda R^2$ and the optical time convention fixed. A homogeneous static comparison with isotropic null flow follows from the trace and energy equations,

$$
 6 S_0=4\ell S_0^3,\quad S_0^2=\frac{3}{2\ell},\quad
 C=\frac{3}{2\gamma},\quad I_0=C S_0^2,\quad
 \rho_0=I_0/S_0^4=C+\delta,\quad p_0=\rho_0/3,\quad
 \ell=\tfrac32+\gamma\delta.
$$

The proper clocks of stationary observers accumulate $R S\,d\tau$ and $R S_0\,d\tau$. The comparison uses the same observer prescription in each geometry. Its optical inventory follows from the new equilibrium. Whether the occupied state is reachable from that inventory is a separate conservation question.

The fractional change of a matched volume element is $(S/S_0)^3-1$. In the occupied solution $S-1$ ranges from about $-4.26\times10^{-13}$ to $9.03\times10^{-13}$ while $S_0-1$ is $5.38\times10^{-12}$. The volume change is $-1.74\times10^{-11}$ at the charge zero and $-1.34\times10^{-11}$ in the limiting tube near the charged circle. This compares equal orbit locations. It assigns no conserved parcels of spacetime to them.

## Avoid subtracting the large background numerically

Put $z=(2y-1)^2$, $w=16z(1-z)$, $d=S-1$, $b=w(d')^2$, $m=S^2(2+d)d$, with primes in $z$. The unit round spatial Laplacian of $d$ is $D=(8-24z)d'+wd''$. The stationary Einstein equations give the changes in total normal-frame energy and radial pressure from the unoccupied solution, multiplied by $S^4$,

$$
 T=(-3m-2SD+b)/\gamma-2\delta S^4,\qquad
 P=(m-16Sz d'+3b)/\gamma+\tfrac23\delta S^4 .
$$

These identities use $4(1-2y)\partial_y d=-16z d'$. They carry the small scale correction through the subtraction before evaluating it. The change due to the paths alone is obtained by subtracting the stored pair and electromagnetic stress once from $(T,P)$, then dividing by $S^4$.

| Position | Change in path energy density | Pair and field density | Change in total energy density | Change in total radial pressure |
|---|---:|---:|---:|---:|
| Charged circle | −38.97614272 | 38.97614279 | $+6.97\times10^{-8}$ | $-3.06\times10^{-8}$ |
| Steepest path gradient | −23.03036713 | 23.03036718 | $+4.56\times10^{-8}$ | $-2.27\times10^{-8}$ |
| Charge zero | −2.44217290 | 2.44217292 | $+1.48\times10^{-8}$ | $-1.10\times10^{-8}$ |

Total pressure remains positive. The negative final column is relative to the unoccupied pressure. It is a smooth change with position, with no pressure jump assigned to a seed. These are local measurements. An integral with a changing volume element answers a different question.

## Apply the archived gradient prescription

The [curvature-threshold manuscript](legacy_curvature_threshold_artifacts.md), equations 7–8 and 22, uses an extremum of the absolute radial density gradient, then evaluates $K=-\Delta\ln\rho$ there. Apply this as a diagnostic with the **spatial** Laplacian on our slice and proper distance $r=\int_0^x S\,dx$. The symmetry orbits here are tori. The fourth profile is the inverse relative volume $(S_0/S)^3$, a dimensionless geometric comparison. All four inputs are positive.

| Profile | $y$ at steepest slope | $r$ | $R^2 K$ | Signed charge between the circle and that orbit |
|---|---:|---:|---:|---:|
| Passing flow | 0.900053 | 0.321663 | −0.143295 | 0.468278 |
| Charged pair and field | 0.900053 | 0.321663 | +19.968368 | 0.468278 |
| Total energy | 0.901089 | 0.319931 | $+2.18\times10^{-10}$ | 0.464595 |
| Inverse relative volume | 0.870036 | 0.368809 | $-1.76\times10^{-11}$ | 0.566161 |

The full positive half contains 0.968722 in the saved normalization. The flow marker encloses 48.34% of that charge. Even when two marker positions agree to six places, the corresponding curvature signs can differ. The direction distribution can also change while preserving all these stationary stress measurements. These results rule out using a numerical match of positions as proof that the profiles carry the same physical information. The older mass matching ansatz is unused.

### Why there is one interior maximum per half in each interpolation

Write the profile as $a+N/S^p$, with constant $a$ and $p=4$ for energies or $p=3$ for inverse volume. In the first half $dz/dr=-\sqrt w/S$. Define

$$
 G=SN'-pNS',\quad \rho_r=-\sqrt w\,G/S^{p+2},\quad
 H=S(w'G+2wG')-2(p+2)wGS'.
$$

The [implementation](../src/bhsm/systems/electron_profile.py) uses the even stationary scale shift of degree eight in $z$ and the reflected optical stress polynomials through degree 31. For the resulting binary coefficients of $N$ and $d$ it checks signs exactly with rational arithmetic. The constant Chebyshev coefficient minus the sum of absolute higher coefficients bounds a polynomial below. This gives $S>0$ and a strict sign for $G$. The same test gives $-\operatorname{sign}(G)H''>0$. Thus $\operatorname{sign}(G)H$ is strictly concave and runs from a positive to a negative endpoint. Its sole interior zero is the maximum of $|\rho_r|$. The signs of the energy and pressure changes follow from monotonicity and the endpoint values.

At this maximum $\rho_{rr}=0$. The orbit area is proportional to $A=S^2\sin x\cos x$. Thus the curvature can be checked directly against the general spatial Laplacian,

$$
 R^2K=(\partial_r\ln\rho)^2-(\partial_r\ln A)(\partial_r\ln\rho).
$$

The sign checks concern the finite interpolants. The archived stationary solve, interpolation from radial samples and numerical positions are subject to truncation and rounding. The tests compare the supplied pressure and density at the flow marker with a separate integration over the directions of the passing paths. There is no continuum error bound, independent mass determination or proof of stability here.
