# How the forces produce the observed changes

[Overview](BHSM_PARENT_PATTERNS.md) · [Forward rates](../src/bhsm/systems/pattern_flow.py) · [Pressure reconstruction](../src/bhsm/systems/pattern_inverse.py) · [Numerical record](../artifacts/systems/parent_patterns.json)

## Forward from the moving surface

In the retained optical action the pressure coupling is $\sum_i d_i\Pi_i$. With fixed matrices $M_k$ for the thirteen real exchange profiles, the excitation $c$ gives $S_k=2c^\dagger M_k c$. For $i\dot c=Hc$,

$$
 \dot S_k=2i c^\dagger[H,M_k]c .
$$

The constant bare exchange commutes with these probes. Kinetic motion, the electric potential, the transverse potential, angular motion and the four pressure generators can all enter the time dependence through the full equation. The two charged vertices weight the same underlying readings by 1 and the internal family weight. This computes the evolving sources under the saved Hamiltonian. Determining the amplitudes of the dynamical charged fields from the sources still requires their physical response law.

Write $p,v$ for transverse potential and canonical momentum, $J$ for bare current, $\rho$ for the Gauss density, $C$ for the angular cross term contracted with the instantaneous shift and $\lambda$ for the optical coupling. Let $W_i,B_i,j_i$ be the kinetic, magnetic and mixed terms in the [pressure calculation](../src/bhsm/systems/preparation_force.py). The evolution includes

$$
 \dot p=v+\sum_i d_iW_i v,\qquad
 \dot v=-\omega^2 p+\lambda(J-C^T\rho/2)-\sum_i d_i(B_i p+\lambda j_i).
$$

For the Hamiltonian vector $F_i$ of one pressure load, any generator $Z$ with components for $c,p,v$ contributes

$$
 D\Pi_i[Z]=4\operatorname{Re}\big[(i F_i^c)^\dagger Z^c\big]
 +\frac{2}{\lambda}\big(F_i^p\cdot Z^v-F_i^v\cdot Z^p\big).
$$

This keeps the force on the excitation and the reciprocal force on the field in the same term. We computed these rates at every recorded knot and checked the summed derivatives against 25-point centered differences of the evolving readings. We also checked each pressure derivative by an independent complex-step calculation in real coordinates.

## Which effects accumulate?

Let $D$ be a squared difference between a test and the undisturbed motion. For a real reading $Y$, each generator contributes $2\Delta Y\cdot\Delta\dot Y_Z$ to $\dot D$. For the normalized charged columns $a,b$ use $h=b^\dagger a$, $u=a-bh$ and $D=u^\dagger u$. Then $\dot D_Z=2\operatorname{Re}[u^\dagger(\dot a_Z-h\dot b_Z)]$ since $u^\dagger b=0$. All terms of the column equation preserve its norm. A shared free Hamiltonian cancels exactly from this last comparison.

A trapezoidal time weight $w=\min(1,t/(4T),(16T-t)/(4T))$ gives an identity independent of the motion,

$$
 \langle D\rangle_{13:16}-\langle D\rangle_{1:4}
 =\int_0^{16T}w(t)\dot D(t)\,dt .
$$

Integrate by parts to verify it. This measures change over two complete windows, avoiding dependence on a single final phase. The following numbers divide each contribution by the mean square difference in the first four trips. They use the **positive turn with the full acceleration**. The last column comes from the measured levels themselves.

| Squared difference | Free propagation | Gauss | Current coupling | Angular | Deformation | Measured change |
|---|---:|---:|---:|---:|---:|---:|
| Excitation | 0 | +0.002015 | +0.000082 | −0.002063 | −0.085566 | −0.085533 |
| Exchange | +20.77613 | <0.000001 | +0.08680 | +0.000004 | −20.92395 | −0.061019 |
| Magnetic field | −0.96246 | 0 | 0 | 0 | +0.89390 | −0.068558 |
| Field momentum | +0.87819 | 0 | −0.57716 | +0.00042 | −0.35990 | −0.058447 |
| Pressure | −10.91585 | +0.000064 | +0.06267 | −0.00325 | +10.73455 | −0.121730 |

A pressure term larger than unity means that opposing terms largely cancel. In the other direction, the positive turn toward the returning flow, free propagation contributes +5.23101 and deformation −5.21298 to squared pressure difference. The measured total is +0.01791. These are contributions along **one coupled solution**. Changing or deleting a term would change the solution as well. In particular the current changes the magnetic field through momentum, despite the zero in the direct magnetic rate column.

We integrated each trip separately with interpolating splines of degrees 15 and 11. For all four tests the discrepancies between the sum and the measured change are below 0.00022 of the initial mean square, using degree 15. The record includes both the quadrature sensitivity and the derivative checks. The overview instead uses Simpson means and reports **RMS** changes.

## Locating the pressure rebound

A separate decomposition asks which loads are changing. For each pressure component $\Pi^{(i)}$, correlate its change with the whole difference, $\Delta\Pi^{(i)}\cdot\Delta\Pi$. These sum to the squared pressure difference, including cross terms. For the positive turn toward the returning flow, the change from direct matter stress is +1.8363 percentage points, the sum over all terms +1.7911. For the positive full acceleration turn they give −12.1555 and −12.1730 points respectively.

| Pressure row | Returning flow + | Full acceleration + |
|---|---:|---:|
| Degree zero diagonal | +0.979 | −1.862 |
| Degree zero shear | −0.390 | −2.058 |
| Degree two diagonal | +2.293 | −5.451 |
| Degree two shear | −1.092 | −2.802 |

These are percentage points relative to the initial total squared pressure difference. The diagonal modes transmit at the face while the shear modes mix. Both diagonal terms grow in the first case. In the second, the degree-two diagonal accounts for the largest improvement. The two decompositions group the same measured change by force generator and by observed load, respectively.

## Backward from the electromagnetic motion

From $p,v$ form the $27\times4$ matrix $L(v)=[W_i v]_i$. Then

$$
 d=L(v)^+(\dot p-v), \qquad
 \Pi=-s^{-2}\left(\ddot d+\Omega^2d+sK^Tm\right).
$$

The superscript $+$ denotes the least squares inverse. On the 6,145 electron samples the smallest singular value never falls below 0.0001136 and the worst condition number is 7.76 or less. Using half widths 8 and 12 for each centered derivative, and omitting the corresponding edges, gives relative RMS errors below $2.8\times10^{-9}$ for $d$ and $1.86\times10^{-6}$ for the pressure. Dropping the returning moment term raises the latter to 14.57% and 14.60%. This uses **both** potential and canonical momentum. A magnetic snapshot alone cannot implement it.

For the smaller difference of two states, avoid two noisy differentiations. Use $\phi=(1-\cos t)^2 e^{-int}/4$ on each interior trip 2 through 15. The test function and its first derivative vanish at both edges. Integrating the inferred strain difference against $\phi''+\Omega^2\phi$ gives the same tested pressure equation with the derivatives shifted onto known functions. We checked bands $0\le n\le 8,16,32,64$ at both derivative widths. For the positive full acceleration turn and half width 12 the relative errors are 0.107%, 0.367%, 2.05% and 10.10%. Across all four turns they stay below 0.11% through mode 8 and reach 13.2% rounded upward through mode 64. These are aggregate errors in the tested coefficients. Fine temporal structure in the pressure difference is less well resolved by this inverse. The pressure changes in the overview come from direct stress evaluation.
