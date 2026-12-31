# Exchanging the two angular directions on the occupied surface

[Joint result](BHSM_TWO_AXES.md) · [Earlier coupled modes](coupled_response.md#both-angular-directions) · [Momentum balance](BHSM_MOMENTUM_EXCHANGE.md) · [Field map](../src/bhsm/systems/axis_reflection.py) · [Checks](../tests/test_systems_axis_reflection.py)

**A disturbance on the second circle activates the lower rotation’s geometric torque.** For a reflected disturbance, that torque acts on the lower rotation in the same relative sense as the original upper torque. The reversal of the raw angular component is accompanied by a reversal of the direction assigned positive support. A new torque need not restore the rotation.

## Reflection at the same time

Use $y=|z_1|^2$. On the opposed winding pair, combine the spatial isometry
$(y,\phi,\psi)\mapsto(1-y,-\psi,-\phi)$ with exchange of the occupied and missing columns. Let $P$ leave the radial index in place and swap the other two indices. The frame map is $-P$ with determinant $+1$. No reversal of the physical clock is involved.

For a Fourier coefficient with key $(m,n)$ and frequency $Z$ in the convention $\exp(i m\phi+i n\psi-i Z t)$, store its partner at $(n,m)$ and $-\bar Z$. Write $f^*(y)=\overline{f(1-y)}$. For real fields this uses the negative Fourier image of the isometry. The growing frequencies retain their growth rates. The corresponding entries in the [local field basis](../src/bhsm/systems/deformation_fields.py) are

| Quantity | Exchanged coefficient |
|---|---|
| Conformal factor perturbation and lapse | $u^*, h^*$ |
| Shift and strain | $-P\beta^*, P Q^* P^\mathsf{T}$ |
| Potential | $-V^*, P A^*$ |
| Displacement and magnetic flux | $P D^*, P B^*$ |
| Proper volume density and signed charge density | $dV^*, -\rho^*$ |
| Signed current in the local spatial frame | $Pj^*$ |

A radial derivative adds a minus sign. For the spinor rows with the phases removed as in the [spinor calculation](deformation_spin.md), conjugate and reflect the radial values, send the mass legs $(v_1,v_2)$ to $(-v_2,v_1)$ and negate the lower spin row. Exchange owners $j\mapsto1-j$ with factor $(-1)^j$ for $j=0,1$. The mass transformation squares to $-1$, canceled by the two successive owner factors. Apply the rule to bra and ket separately. Jacobi reflection already enters through evaluation at $1-y$.

The signed spinor angular weights $(r+1/2,s+1/2)$ swap while the occupation sign reverses. The vector-potential subtraction transforms with the same sign. The Maxwell density $D\times B$ transforms by $-P$ because $\det P=-1$. Passing momenta transform by $(X_\phi,X_\psi)\mapsto(-X_\psi,-X_\phi)$ and the stationary brightness is invariant. The angular shift response transforms in the same way because its variation is against the exchanged shift.

Consequently **every raw angular density and torque reverses sign and swaps axes**. The radial flux of angular momentum swaps axes with positive sign since $\dot y$ also reverses. The same extra sign applies to a coefficient paired with the radial derivative of a test shift. Upper and lower outward signs are opposite. After applying the moving cut, both net crossing and sweep therefore transform with the same minus sign as storage. The cut displacement changes sign at fixed proper-volume share.

## Independent launches

Let $a$ and $b$ be the three complex amplitudes in the positive first and second harmonics. The reflected image of $a$ has $b=\bar a$, but independent launches may choose $b$ freely. To evaluate a second-axis history with prescribed $b$, use $\bar b$ as input to the first-axis history before reflecting.

For the charged upper $+\phi$ and lower $-\psi$ projections, let $H(a)$ and $L(a)$ be the first-axis quadratic changes in successive means. The same argument applies to the opposite passing projections. The two-axis quadratic comparison is

$$
\Delta_{\rm upper}=H(a)+L(\bar b),\qquad
\Delta_{\rm lower}=L(a)+H(\bar b).
$$

The torus average removes every mixed quadratic term since $(1,\pm1)$ has nonzero wave number. The common clock does not create a mixed quadratic term in a stationary mean. Distinct modes within each axis can still interfere. Mixed waves drive local fields at second order and can return to the angular mean at fourth order. Adding two isolated fourth-order responses would miss these terms.

## Checks

In the [orbit coordinates](../src/bhsm/systems/timing_kinetic.py) $p=X_\phi+X_\psi$, $q=X_\phi-X_\psi$, the mapping $(p,q,\theta)\mapsto(-p,q,\theta+\pi/2)$ sends the two complex coordinates $(z,w)$ to $(-i\bar w,i\bar z)$. The offset is in the orbit parameter, with the **same physical time**. The first positive mode picks up $i$ after conjugation and an additional sign when wrapping the half-period grid. The mixed sum $(1,1)$ exchanges its two mode labels and conjugates. The stored difference $(1,-1)$ exchanges labels with a minus sign and no conjugation, since its exchanged harmonic is the negative of the stored one. These extra phases belong only to the orbit convention.

The checks rebuild the linear partner with the Jacobi basis, recompute quadratic charge, Maxwell and metric responses from the transformed fields and evaluate both moving widths. A separate $12^2\times64$ orbit grid checks the incident waves, angular torque and all 18 direct mixed optical sources. The entries below are maximum absolute discrepancies divided per tested array by the larger of one and the two maximum magnitudes.

| Primary order | Linear fields and spinors | Quadratic local terms | Moving charged budgets | Incident fields and mixed optical drives | Passing torque |
|---|---:|---:|---:|---:|---:|
| 16 | 3.42e−15 | 1.02e−13 | 4.94e−12 | 1.04e−12 | 6.84e−14 |
| 24 | 3.49e−15 | 1.29e−13 | 4.47e−12 | 2.14e−13 | 6.77e−14 |

These are upper roundings for a symmetry check on the inherited occupied background. They do not establish convergence of a physical observable or require the two disturbances to remain in a reflected state. A population lacking the reflection symmetry would require a separate second-axis calculation.
