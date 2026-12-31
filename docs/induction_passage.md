# From the charged pattern to the incoming response

[Interpretation](BHSM_INDUCTION_PASSAGE.md) · [Charged source](../src/bhsm/systems/induction_source.py) · [Passage](../src/bhsm/systems/induction_passage.py) · [Products](../scripts/bhsm_induction_products.py) · [Tests](../tests/test_systems_induction_passage.py) · [Replay](BHSM_CONTINUE.md#continue-with-induction-during-replacement)

## Initial information and scope

Use the original stationary positive optical population of the [closed solution](BHSM_RECIPROCAL_FLOW.md), its signed charged pair, background field and constrained geometry. The two altered populations of the [equal-power test](BHSM_HARMONIC_CONTACT.md) are distinct preparations. No coefficients or response tensors were transferred between them. Use the existing 1432-trip history, with no added trips or external input. No experiment or measurement was used to choose the modes. Results are conditional on this surface realization. The [core hypotheses](BHSM_WORKING_CONTEXT.md) alone specify neither a unique occupied charged column nor a boundary condition on the optical paths.

Use the first azimuthal pattern $(1,0)$ with real partner, convention $2\Re[a e^{i\phi-izt}]$ and $z=\Omega+i\sigma$. The complex amplitude is normalized to the largest charged coefficient of each disturbance. Times are dimensionless surface optical times. Normal proper time uses the lapse, with stationary scale $RS$ in the existing convention. No travel time inside the seed appears. Follow the poles of the [previous work calculation](replacement_balance.md), in order of saved indices 1, 2, 0. At order 36 their $(\Omega,\sigma)$ are

$$
(1.000083161,0.000215590),\quad
(-3.000126355,0.000162292),\quad
(-1.000276684,0.001127600).
$$

A retarded response to these modes vanishes toward the stationary past. No independent incoming solution is superposed. The analysis tests a subspace already known to grow. Its ability to excite the particular incoming observables, the transfer during individual legs and the sign of each work contribution require separate calculations.

## Reconstructing induction from the charged part

In the scaled constrained equations write $D=zG-H$ and group the unknowns into charged $C$, transverse Maxwell $A$, optical $R$ and geometry $B$ including the metric momenta. Supply only $z$ and the solved charged column $c$ in addition to the background operators. The projected equations have $D_{RC}=D_{RA}=0$. With invertible eliminated blocks at these frequencies,

$$
\begin{aligned}
 K&=D_{BB}-D_{BA}D_{AA}^{-1}D_{AB}-D_{BR}D_{RR}^{-1}D_{RB},\\
 g&=K^{-1}(-D_{BC}+D_{BA}D_{AA}^{-1}D_{AC})c,\\
 r&=-D_{RR}^{-1}D_{RB}g,\\
 f&=-D_{AA}^{-1}(D_{AC}c+D_{AB}g).
\end{aligned}
$$

Solve the two terms of the geometry source separately with the same $K$. In each case return to physical field units, reconstruct the optical Hamiltonian and project onto the incoming sky. The second term identifies the route with an explicit transverse Maxwell intermediate. Both terms include metric and optical feedback. Electric constraints have already been imposed. The split depends on the chosen coordinates and elimination order. The norm ratio of the second to the sum is neither a branching probability nor a switch-off experiment.

Reinsert $(c,f,r,g)$ into the charged rows. Across all cutoffs the relative mismatch there is below $4.5\times10^{-10}$. The largest condition number of $K$ is about $7.1\times10^4$. The largest relative discrepancy in incoming norms or signed products is $1.53\times10^{-9}$ or less. The isolated transverse contribution to the final approach near $-3$ is resolution sensitive. Its directional norm ratio changes from 0.04872 to 0.05908 to 0.05902. For the accumulated response that ratio is 0.000227. This reconstructs coupled solutions internally. It does not compute their charged input from the abstract core.

## What changes during one encounter?

Let $H_{\mathrm{ray}}=P W$ with $P$ the round reference momentum magnitude. At first order the perturbation to $W$ is given by the lapse, shift and shear vertex $V=h-\beta\cdot v-Q(v,v)/2$ and its real partner. The conformal scale cancels in the null Hamiltonian. It enters the conversion to measured intensities. Use the [canonical reference angles](timing_orbits.md), with $\tau$ along an unperturbed orbit and $\alpha$ conjugate to $p_\phi$. The second longitude is cyclic. Put $X=p_\phi/P$, $Y=p_\psi/P$, $p=X+Y$, $q=X-Y$. Along a characteristic,

$$
\dot{\log P}=-W_\tau,\qquad
\dot X=XW_\tau-W_\alpha,\qquad \dot Y=YW_\tau,\qquad
I_f/I_i=(P_f/P_i)^4.
$$

The last equation uses collisionless bolometric brightness in the reference coordinates. For any prescribed positive target $I_*$ the exact contrast obeys
$$
\frac{d}{dt}\log(I/I_*)=-4W_\tau-\frac{d}{dt}\log I_*.
$$
For two distributions transported on the **same supplied map**, the [phase volume identity](harmonic_relations.md#what-is-conserved-during-replacement) gives a useful check. Under momentum gain $\chi$, the full reduced measure changes by $\chi^{-3}$ and each $I^{3/8}$ by $\chi^{3/2}$. Hence $\int (I_1^{3/8}-I_2^{3/8})^2 d\Omega$ is unchanged over the full transported domain. This result concerns the full reduced ray measure, not a fresh incoming sky. A change of the metric in response to a different population also changes the map. Thus carrying labels faithfully alone cannot decide recovery.

At the reference zero $y=1/2$ let $v=(u,\sqrt{2}X,\sqrt{2}Y)$ in radial and two angular directions. Then $p^2+q^2+u^2=1$. Choose the arrival at time and first longitude zero. The previous crossing is at $-L$ since
$$
 y(t)-1/2=\sin t\,[pq\sin t+u\cos t],\qquad
 L=\operatorname{atan2}(|u|,\operatorname{sgn}(u)pq).
$$
Positive $u$ enters $y>1/2$. The complementary duration is $\pi-L$. These reference durations follow from the orbit. Neither is an imposed encounter phase. The endpoints of the displaced graph affect a contrast with zero background only at higher order on regular rays. The grazing set has zero crossing weight. No uniform finite-amplitude expansion at tangency is assumed.

Expand $V$ along that reference orbit in odd harmonics $V_k e^{ikt}$. At unit complex amplitude the induced labels at the start relative to the labels at receipt and the momentum gain are given by

$$
\begin{aligned}
 b_k&=V_k\frac{1-e^{i(z-k)L}}{z-k},&
 A&=\sum_k b_k,& B&=\sum_k k b_k=\delta\log(P_f/P_i),\\
 \delta p&=pB-A,& \delta q&=qB-A,&
 \delta I&=4I B+I_p\delta p+I_q\delta q .
\end{aligned}
$$

The two brightness terms distinguish change of energy along a path and redirection across the reference profile. For the complete retarded history replace the numerator $1-e^{i(z-k)L}$ by 1. Subtract the one-leg signal to obtain the part already present at the previous crossing on the same final rays. For like entries separated by $\pi$ all odd $k$ give the same factor $1+e^{i\pi z}$ multiplying the accumulated contrast. The inherited fraction is then $-e^{i\pi z}$. This is a complex amplitude identity in the reference problem. At finite displacement the times shift, as the [independent ray integration](induction_leg.md) verifies.

## Moving observer and current harmonic products

Use the [moving charge level](replacement_cut.md) of the specified slice-normal observers, with complex displacement $\eta$ and speed $U=-iz\eta+\beta^y$ relative to them. For the optical readings boost to the local graph frame without reselecting the charge zero. At fixed round covector the first-order change of the radial direction cosine includes strain and the tilt of the graph,
$$
 \mu=u-(Qv)_r+\tfrac{u}{2}(Q_{rr}+Q(v,v))-2i\eta X.
$$
With $S$ the stationary conformal scale, integrate the first-order expansion of
$$
 S^{-4}\left[I+\delta I+\eta(XI_X-YI_Y)-I\left(\frac{Q(v,v)}2+
 4\frac{\delta S}S\right)\right]\frac{d\Omega_{\rm sky}}{4\pi}
$$
times $\operatorname{sgn}(u)(\mu-U)(1-U\mu)$ for one-way energy flux and $(\mu-U)^2$ for pressure. The moving split of the sky gives no first-order boundary term because both weights vanish at grazing. Each half gives stationary flux magnitude 355.030327 and pressure 236.776650. The fluxes cancel with orientation and the pressures add. The cut is observer dependent. A change of physical observer would also require a fresh definition of the marker.

Use the two signed triples $(01,04,05)$ and $(21,40,61)$ from the [previous comparison](harmonic_relations.md). For passive angular labels $H_{ij}=c_{ij}P_i(p)P_j(q)$, normalize the incoming averages with either $|u|I$ or $u^2 I$. For each triple define
$$
 T=\langle H_1H_2H_3\rangle/
 \sqrt{\langle H_1^2\rangle\langle H_2^2\rangle\langle H_3^2\rangle}.
$$
All six reference coefficients are negative, so the magnitude of each cancels and the net sign is negative for each product. With pressure weight the stationary values are $-0.54967445,-0.69696737$. Compare the carried labels to the same functions evaluated on the current reference directions. This comparison retains the chosen angular basis. It is not an inferred target spectrum of the core.

Differentiate the numerator by the product rule, using $\delta H=H_p\delta p+H_q\delta q$. Subtract $T\sum_i\langle H_i\delta H_i\rangle/\langle H_i^2\rangle$ for the denominator. Common shifts of the observer, graph and weighting cancel between readings that agree on every unperturbed ray. These shifts do enter the flux and pressure individually. Thus the mismatch can vary even if every transported product with a transported measure is conserved.

For a direct transfer law, collect the three complex input amplitudes as $\xi_j=a_j e^{i\phi-iz_jt}$ in the order above. The two pressure-weighted differences generated on the last incoming leg, per unit dominant charged amplitude, are $2\Re(L\xi)$ to first order. The calculated matrix at order 36 is

$
 L=10^{-7}
 \begin{pmatrix}
 -5.16840-5.13963i & -1.12339-0.734124i & -131.599-114.855i\\
  2.46529+0.581938i & 1.25223+0.720257i & 76.2523-53.9939i
 \end{pmatrix}.
$
The entries are dimensionless changes in normalized correlations. The relative complex phases are referenced to each mode's charged coefficient. For example, for real positive input on the first mode and zero longitude and time, the linear slopes of the two changes are $-1.03368\times10^{-6}$ and $+4.93058\times10^{-7}$. They have opposite signs for the same ray population. The normalization specifies derivatives at zero input. Finite unit disturbances need not lie within the linear regime.

## Arbitrary complex mixtures

Let $A$ have two rows for the two differences and three columns for the temporal modes. Put $\lambda_{ij}=i(\bar z_i-z_j)$, and $G_{ij}(T)=\mathrm{expm1}(\lambda_{ij}T)/(\lambda_{ij}T)$. Averaging the squared signal over longitude and a time window gives the Hermitian form
$$
 M(A)_{ij}=(A^\dagger A)_{ij}G_{ij}(T)
$$
up to a common positive factor. Any start time is absorbed in the three initial complex amplitudes. For $T=2\pi$ compare $M(A)-M(B)$ with $M(B)$ by generalized eigenvalues. Use $B=A-A_{\rm last}$ for the inherited part on the final leg. Use $B=A\,\mathrm{diag}(-e^{i\pi z_j})$ for the preceding like entry. For the latter comparison all eigenvalues are positive in both weights and at all three cutoffs. Separately the squared directional label error, averaged over longitude and the incoming flux measure, increases by at least 0.0944% between like entries even without averaging in time at order 36.

To check dependence on the time window, take any one row and absorb its coefficients in the amplitudes. For a desired fractional increase $g$ after a lag $\pi$, positivity reduces to the matrix with entries $(e^{\pi\lambda_{ij}}-1-g)G_{ij}$. Drop the common factor $1/T$. Its diagonal entries are $d_i=(e^{2\pi\sigma_i}-1-g)\mathrm{expm1}(2\sigma_i T)/(2\sigma_i)>0$. Normalize the diagonal to one. The off-diagonal magnitudes are bounded by
$$
 E_{ij}=\frac{|e^{\pi\lambda_{ij}}-1-g|}{|\lambda_{ij}|}
 \frac{1+e^{(\sigma_i+\sigma_j)T}}{\sqrt{d_i d_j}}.
$$
Each bound decreases with width. Its logarithmic derivative is
$$
 \tfrac12[(\sigma_i+\sigma_j)\tanh((\sigma_i+\sigma_j)T/2)
 -\sigma_i\coth(\sigma_i T)-\sigma_j\coth(\sigma_j T)]<0.
$$
Take $E_{ii}=0$. The spectral radius of this nonnegative symmetric envelope is below 0.919 for $T=3,g=0.0004$ and below 0.836 for $T=6,g=0.0009$ at all cutoffs. Bounding the off-diagonal quadratic form by the form of $E$ on absolute values proves the corresponding lower bounds for every longer window and any sum of such squares. These are algebraic bounds for the computed frequencies, without an interval enclosure of the continuum spectrum. A width of $\pi/2$ admits decreasing scalar signals. No statement about arbitrary homogeneous inputs or additional modes follows.

## Work during replacement

The local reading at the graph and the work integrated along the crossing population answer different questions. Use the reference crossing disk $p^2+q^2<1$ and the [original shear pairing](replacement_optical.md). For a harmonic on a leg ending at time zero define
$$
 C_k=\big[4kI+(kX-1)I_X+kY I_Y\big]\frac{V_k}{z-k}.
$$
With the common temporal factor removed, the accumulated intensity response on $-L\le t\le0$ is $\sum C_k e^{ikt}$. Its inherited part is $e^{iz(t+L)}\sum C_k e^{-ikL}$. Subtract to obtain the change induced on that leg. Pair each with $-\overline{V_Q(t)}$, $V_Q=-Q(v,v)/2$, and integrate along both orientations with measure $|u|\,d\Omega_{\rm sky}/(4\pi)$. The sum of the two leg integrals agrees with the independent full-orbit Fourier pairing on the positive-entry disk times $\pi$ within $10^{-12}$ in absolute value. For each complex force pairing $F$ the work over $2\pi$ is
$$
 2\Re(i\bar z F)\frac{\mathrm{expm1}(4\pi\sigma)}{2\sigma}.
$$
A positive sign supplies the bend. The direct disk term is obtained by subtracting the full intensity response from the independently computed disk work. Restore the moving tag edge, resident population, signed charged pair and Maxwell response. These components combine with the inherited and new columns of the [work table](BHSM_INDUCTION_PASSAGE.md#which-way-does-energy-move) as follows at order 36.

| Mode | Direct disk | Tag edge | Resident | Charged | Maxwell |
|---|---:|---:|---:|---:|---:|
| $+1$ | −4.85176e−8 | +8.52581e−6 | +7.36012e−5 | +3.76552e−5 | −5.34882e−10 |
| $-3$ | −1.23053e−4 | +4.54024e−2 | +2.93764e−1 | −1.70636e−3 | +6.71808e−7 |
| $-1$ | −2.43345e−5 | +3.04175e−3 | +3.62650e−3 | −3.25792e−3 | +7.70701e−7 |

Use unrounded entries for cancellation. At order 36 the sum differs from the required shear work by less than $7.1\times10^{-13}$ and the energy and field checks are below $6\times10^{-11}$. This partition is defined in the same gauge and canonical variables as the original response. It adds no extra force or energy.

## Resolution and limits

For orders $n=24,28,36$ split each octant of the hemisphere into two triangles at the grazing corner. Compare quadrature orders $n+3$ and $n+12$ with $2m+14$ orbit samples for radial order $m$ of the coupled solution. The discrepancy between the integrated brightness change and the local projected value near $-3$ falls from 0.39967 to 0.005805 to $8.64\times10^{-8}$ or less. Retain that sensitivity and the separate [cubic constraints](BHSM_THREE_MODE.md). The [finite ray probe](induction_leg.md) verifies the endpoint and intensity derivatives on a regular direction with supplied fields. It is not a finite solution of the coupled equations.

[Passage data](../artifacts/systems/induction_passage_36.json) · [Source reconstruction](../artifacts/systems/induction_source_36.json) · [All window checks](../artifacts/systems/induction_products.json) · [Earlier induction analysis](BHSM_INDUCTION.md)
