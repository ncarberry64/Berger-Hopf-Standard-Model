# Do the two angular disturbances fit on the same closed slice?

[Joint result](BHSM_TWO_AXES.md) · [Reflection](axis_reflection.md) · [Earlier momentum test](BHSM_MOMENTUM_EXCHANGE.md) · [Calculation](../src/bhsm/systems/axes_balance.py) · [Numerical record](../artifacts/systems/axes_balance.json)

**Yes through the calculated quadratic response, within the reported residuals.** Both rotations and energy exchange across the same moving surface. Both charged column integrals remain close to their original values. These tests concern the integrated equations. They cannot establish whether either local circulation recovers or remains bounded.

## One moving surface

Use the [occupied winding-five preparation](deformation_solve.md) and the three independent complex coefficients $a_j$ on $e^{i\phi}$ at frequencies $z_j$. Put independent coefficients $b_j$ on $e^{i\psi}$ at frequencies $-\bar z_j$. The negative waves are their physical conjugates. The signed angles refer to the same slice, with no incoming drives. Evolution of each wave includes its own phase. The [archived mean fields](../scripts/bhsm_even_loads.py) include the scale and its motion. There is one stationary contribution.

All quadratic products mixing the two angular directions have keys $(\pm1,\pm1)$. Their full angular integrals vanish, even for coincident temporal frequencies. Each mean-sector coefficient therefore sums a first-axis response and the reflected response on the other axis. A real measurement on the reflected side can equivalently use the first-axis solver with $\bar b$ at frequencies $z$. At fourth degree, products of opposite mixed keys have zero total wave number and can enter the integrated balance.

Use the three rows excluded from solving for the mean. The constant lapse tests energy. The two rigid shifts have components $(\sqrt y,\pm\sqrt{1-y})$ on the two unit tangents. The negative half-sum and negative half-difference of these variations give the raw momenta in $\phi$ and $\psi$, respectively. The energy row is the Hamiltonian constraint on this slicing. Each component is a perturbation relative to the same stationary background.

For all six independent beat pairs on each axis, project gravity, Maxwell and both signed spinors directly onto the three tests. Evaluate the mean field with the linear action variation, then include both primary waves in the quadratic variation. The direct second-axis primary fields come from the original eigenvectors. The induced second-axis means use the [reflected fields](../src/bhsm/systems/axis_reflection.py). For passing motion, use the quadratic drive plus the linear response of the moving mean. The linear optical kernel is shared with the [fourth-order computation](../scripts/bhsm_fourth_optical.py) on the same grid. Its second-axis contribution follows by conjugating the energy coefficient and swapping and negating the conjugated momenta. No drive was chosen to cancel a residual.

Independently check the two positive population integrals, before applying their opposite occupation signs. The densitized columns include proper volume. Each norm receives interference between the background and the forced mean, plus the square of the primary response. A direct $5\times5$ angular quadrature of the simultaneous primary spinors at launch agrees with the harmonic sum within $4\times10^{-21}$ across the stored examples.

## Independent amplitudes and phases

The unequal example uses the previous first-axis launch at one sixteenth of each reference strength and phases $(0.4,-0.7,1)$ radians. Use relative strengths $(0.5,1,0.75)$ and phases $(0.8,0.2,-0.6)$ radians for the positive second-axis waves. Also test a single axis, equal magnitudes with the independent phases, and the special reflected case $b=\bar a$.

The clock is volume-averaged normal proper time, with no requirement that individual normal observers accumulate the same proper time. Its correction starts at degree two and first affects these quadratic perturbations at fourth degree. For each beat with optical frequency $Z$, write $d=-2\pi i Z/\bar N_0$. The change from the first mean to the second over successive normal-time intervals of $2\pi$ multiplies its launch value by $(e^d-1)^2/d$. The second-axis multiplier is its conjugate.

The order-24 unequal example gives the following **changes of means** in units of $10^{-9}$. Positive and negative angular values are the raw coordinate directions.

| Sector | Energy | $\phi$ | $\psi$ |
|---|---:|---:|---:|
| Geometry | +0.082557 | −0.000261 | +0.000152 |
| Maxwell | −0.007157 | −0.006174 | +0.004212 |
| Signed spinors | +7.563485 | −8.009049 | +4.030595 |
| Passing distribution | −7.638883 | +8.015485 | −4.034960 |
| Sum before rounding | $+6.42\times10^{-7}$ | $+2.43\times10^{-7}$ | $-2.49\times10^{-7}$ |

The signed spinor response lowers its positive $\phi$ component and raises its negative $\psi$ component toward zero. The passing contribution opposes both. The positive change of spinor energy in this convention does not show that either circulation gained rotational support. The separate number residuals for the change are $4.92\times10^{-17}$ and $5.02\times10^{-17}$ in original units.

## Checks and limits

At launch, the order-24 unequal example leaves energy and rotation residuals $(2.76,1.03,-1.09)\times10^{-13}$ in original units. At $4\pi$ they are $(2.78,1.04,-1.09)\times10^{-13}$. The following absolute sums cover arbitrary phases and magnitudes through reference strength divided by 16 on both axes, at any slice from zero to $4\pi$ in the computed series. Multiply each unrounded coefficient residual by its maximum monomial magnitude and conjugate multiplicity, then sum the absolute values. All growth rates are positive, so use the last slice for these weights.

| Primary order | Energy | $\phi$ | $\psi$ | Larger population sum |
|---|---:|---:|---:|---:|
| 16 | $4.50\times10^{-13}$ | $1.73\times10^{-13}$ | $1.73\times10^{-13}$ | $3.46\times10^{-14}$ |
| 24 | $3.72\times10^{-13}$ | $1.43\times10^{-13}$ | $1.43\times10^{-13}$ | $2.86\times10^{-14}$ |

At order 24 the energy sum is about $8.90\times10^{-8}$ of the similarly weighted sum of absolute sector terms. The near $-3$ diagonal remains the weakest coefficient. Its energy residual before launch weighting is $4.56\times10^{-5}$. The independent first-axis rotation profiles from the previous checkpoint differ by up to $3.10\times10^{-9}$ per unweighted coefficient, falling to $1.11\times10^{-17}$ in the weighted sum. The optical second-axis contribution uses symmetry. These checks provide no bound on uncomputed harmonics, on residuals in a full finite evolution, or on sharp regional measurements.

Run with the inherited scientific Python environment, one numerical thread and the repository and source directories on the module path.

~~~powershell
$env:PYTHONPATH="src;."
python -B scripts/bhsm_axes_balance.py --check
python -B -m pytest -q --noconftest -p no:cacheprovider tests/test_systems_axes_balance.py
~~~
