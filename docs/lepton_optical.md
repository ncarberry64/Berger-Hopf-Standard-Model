# What changes when the same circulating state carries a different internal mass?

[Family study](BHSM_LEPTON_ENVIRONMENT.md) · [Stationary pair](circulation_moving.md) · [Local stress](circulation_stress.md) · [Calculation](../src/bhsm/systems/lepton_optical.py) · [Tests](../tests/test_systems_lepton_optical.py)

**Nearly identical currents can respond very differently to a weak applied field.** With all external controls fixed, changing the internal mass from the electron slot to the muon slot changes the stationary current by less than 0.01%. The magnitude of its derivative with respect to the applied Hopf potential grows by a factor of about 40,838. The electron state is already close to the largest current the pair can carry. This comparison measures a derivative of a distributed optical current. It gives no value for the anomalous magnetic moment.

## Change only the internal weight

Keep the [saved stationary branch](../artifacts/systems/circulation.json), with one added column and a reflected vacancy, normalized angular measure, spatial winding $n=5$, common scalar amplitude and Maxwell coefficient $Z=16$. Set $x=mR$ using the existing electron optical scale and the [Operation Muon tree ratios](../artifacts/systems/operation_muon_family_pauli_20261215.json). This gives $m_\tau R\simeq1.5$. The internal label $(5,2)$ belongs to the muon. The external winding 5 is the same trial for all three. The scale $R$ belongs to the entire round optical slice. There is no identification with a localized skin radius, a particle size or a flat interface. No motion history or formation is replayed.

On the unit slice let $b$ be the constant coefficient of an external one-form $y\,d\phi_1+(1-y)d\phi_2$. Its direction follows the Hopf paths. The signed lepton charge is factored out. In the real radial basis let $A=T\otimes\sigma_3$ act by the product of the mass and spin signs, and let $M$ exchange the two mass columns. Add $-bA$ to the linear Hamiltonian. Solve the same stationary eigenproblem again with the electric and magnetic potentials recomputed from the column. Only the induced field enters the Maxwell inversion. The applied field has its own external source.

The dimensionless energy of the pair, including interaction with the probe, is
$$
 H=2\varepsilon-U_E+U_B
   =2c^T(D_0+xM-bA)c+U_E-U_B,\qquad
 U_E=\tfrac12\int\rho V\,dy,\quad U_B=\int yJ^1p\,dy .
$$
Here $D_0$ is the free spatial block, $c^Tc=1$, $\varepsilon$ is the occupied level and $p$ the induced magnetic coefficient. The equivalent forms follow from the field equations with the field energy counted once. The quadratic sources and linear inverses make $U_E,U_B$ quartic in the column. Differentiation at stationarity gives
$$
 S=H_x=2c^TMc,\qquad J=-H_b=2c^TAc=2\int yJ^1\,dy,\qquad J_x=-S_b .
$$
Since $M^2=A^2=1$ and $MA+AM=0$, every real unit combination of $M,A$ has norm one. Taking the combination parallel to $(S,J)$ proves $S^2+J^2\le4$. A larger scalar response lowers the allowed ceiling on the current. The inequality alone does not determine its actual value.

Without the induced fields, $a=n+3/2$, $H=2\sqrt{x^2+(a-b)^2}$ on the unpaired positive branch, and the inequality is saturated. At $b=0$
$$
 J=\frac{2a}{\sqrt{a^2+x^2}},\qquad J_b=-\frac{2x^2}{(a^2+x^2)^{3/2}} .
$$
Small $x/a$ keeps the current almost unchanged while the sensitivity grows approximately as the squared mass ratio. The calculation below checks how this survives electric and magnetic feedback.

## Pressure and current on the same solved state

At zero applied field the physical pair energy in this comparison is $H(x,0)/R$. At fixed mass the dimensionless work coefficient under a uniform change of scale is
$$
 W=-R^2\partial_R(H/R)=H-xS,\qquad
 \frac{dW}{d\log R}=-x^2S_x .
$$
Independently integrating the sum of the three orthonormal pressures of the charged pair and Maxwell field gives the same $W$. The outward work per logarithmic expansion is $W/R$. A fixed-state dilation and a sequence of readjusted stationary states have the same first derivative here by stationarity. The second derivative includes the readjustment.

| Internal slot | $x$ | $H$ | $W$ | $S$ | $J$ | $J_b$ |
|---|---:|---:|---:|---:|---:|---:|
| Electron | 0.000445937 | 12.99947281 | 12.99947275 | 0.000137248 | 1.99999999 | −1.44883 × 10⁻⁹ |
| Muon | 0.090111706 | 13.00072231 | 12.99822338 | 0.027731486 | 1.99980772 | −5.91668 × 10⁻⁵ |
| Tau | 1.500000000 | 13.34122544 | 12.66647870 | 0.449831158 | 1.94875650 | −1.51702 × 10⁻² |

The remaining $4-S^2-J^2$ lies between $3.8\times10^{-8}$ and $4.3\times10^{-8}$ in these trials. The torus contrast changes from 0.9687219921 to 0.9687219857 between electron and muon. Both have zero total signed charge on the closed slice. The optical pair energy increases by a factor about 1.000096. It cannot be substituted directly for the family mass ratio 202.07.

The dimensionless work coefficient decreases under expansion on all three branches. This determines one pressure slope if the state follows the stationary branch. The [one-coordinate comparison](lepton_dilation.md) tests an explicit exterior load. The full moving boundary, family transitions and lifetime remain open. The self-consistent field is a finite spatial harmonic, and the spin relative to a common orbit is absent from this diagnostic. The two-loop coefficients and the finite-current slopes must stay separate.

## Checks of the stationary variation

Let $h(c)$ denote the one-column Hamiltonian. Use an orthonormal basis $Q$ of the tangent plane $c^\perp$ in the real retained space. Define $L d=(\partial_c h[d])c$ by exact polarization of the two quadratic source maps. Then
$$
 K=Q^T(h-\varepsilon+L)Q,\qquad
 (c_x,c_b)=QK^{-1}Q^T(-Mc,Ac).
$$
The restricted tangent matrix is symmetric. At upper polynomial order $N=12,20$ it has $2N+1$ negative and $2N$ positive directions, with smallest absolute eigenvalue above 0.97 across the three cases. The finite stationary solve is locally nonsingular and retains negative-energy directions. Its signature is insufficient to classify stability under the time-dependent equations.

The calculation compares both resolutions, expands the Dirac residual beyond each cutoff and checks the local stress integral to within $10^{-9}$. Independently solving at offsets of one and two steps on each side gives a fourth-order centered difference with steps 0.0002 in $x$ and 0.002 in $b$. The six slopes of $H,J,S$ agree within $10^{-8}$ in absolute value, with $J_b$ checked within $10^{-11}$. These are numerical checks of this optical comparison. The [tests](../tests/test_systems_lepton_optical.py) also remove the induced fields, vary both inputs together and vary the common scale at fixed mass.
