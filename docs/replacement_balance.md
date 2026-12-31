# Work, stored energy and growth on one moving surface

[Physical result](BHSM_REPLACEMENT_WORK.md) · [Field calculation](../src/bhsm/systems/replacement_work.py) · [Optical work](replacement_optical.md) · [Moving region](replacement_cut.md) · [Tests](../tests/test_systems_replacement_work.py)

## Work on the same displacement

Use the real first harmonic $a c\,e^{i\phi-i z t}+\mathrm{c.c.}$, $z=\Omega+i\sigma$, in the optical gauge of the [projected equations](BHSM_RECIPROCAL_FLOW.md). The amplitude at time zero is the largest first-order charged expansion coefficient on the chosen axis. No core clock enters. All powers below are per squared **instantaneous** amplitude. Integrated work uses squared **initial** amplitude. Physical energies in joules would need the conversion from this conditional model.

The metric coordinates are $c=(u,h,b,Q)$ for spatial scale, relative lapse, shift and transverse trace-free spatial strain. The other field coordinates $e$ include the electric potential and longitudinal displacement fixed by the two electric constraints. For each Hamiltonian metric gradient $R_{i,c}$ evaluated on the perturbed solution, the force is $F_i=-R_{i,c}$. Differentiating only the explicit geometric dependence at fixed canonical matter variables, then substituting their responding values, gives

$$
 A_i=2c^\dagger F_i,\qquad
 P_i=\Re(i\bar z A_i)=\sigma\Re A_i-\Omega\Im A_i,\qquad
 W_i(T)=P_i\frac{\exp(2\sigma T)-1}{2\sigma}.
$$

The factor two includes the real partner. A displacement projection is different from a velocity projection. The calculation reports both. Restricting the paired coordinates to $Q$ measures work on the shear. The remaining coordinates and their responses are still in the solution. The full metric projection additionally includes the constrained lapse and shift. Its separation into sectors is tied to the stated canonical variables and gauge.

## Independent mechanical and energy balances

Use the unscaled weak rows of the existing action, including the coefficients $1/\lambda$ for Maxwell theory and $-1/(2\gamma)$ for the gravitational variation. Write $x=(c,e)$, $y$ for the four signed charged sidebands, $V$ for their vertex, $S(z)$ for the fixed-spinor Hessian, $D(z)$ for signed transitions in the rotating frame and $M(z)$ for the Maxwell operator. Reassemble

$$
 R_s=S(z)x+V^\dagger y,\quad R_M=M(z)x,\quad
 D(z)y+Vx=0,\quad (R_s+R_M)_e=0 .
$$

The time connection in $S$ is retained. It and the first-order canonical time terms are linear in $z$ times Hermitian forms, with vanishing real work in the full pairing. The stationary spinor energies are subtracted in the rotating frame according to the two conserved occupations. The quadratic energies in this convention are

$$
 E_s=x^\dagger S(0)x+2\Re(y^\dagger Vx)+y^\dagger D(0)y,\qquad
 E_M=x^\dagger M(0)x.
$$

The internal canonical electromagnetic transfer to charge is $J=2\Re(i\bar z e^\dagger R_{s,e})$. Then

$$
 2\sigma E_s=-P_s+J,\qquad
 2\sigma E_M=-P_M-J,\qquad
 2\sigma E_{\rm opt}=-P_{\rm opt}.
$$

The signed quantities include interaction and electric constraint terms. In particular, $E_M$ can have either sign as a perturbation coefficient. It is distinct from the positive local Maxwell energy density. The transfer $J$ cancels and must never be added as an extra supplier of geometric work.

The independent gravity residual on the same field is $R_g(z)c=(K+zC-z^2B)c$. Evaluate it at $0,\pm1$ with **fixed** spatial fields to separate potential, gyroscopic and kinetic terms and again at the actual complex frequency. The weak action gives Hermitian coefficient matrices. Thus

$$
 R_g(z)c=\sum_i F_i,\quad
 E_g=c^\dagger(K+|z|^2B)c,\quad
 \sum_i P_i=2\sigma E_g,\quad E_g+E_s+E_M+E_{\rm opt}=0 .
$$

The last equality holds for this growing tangent of the autonomous constrained system. The balance is internal. None of these identities assumes relaxation. The optical term is evaluated both from the transported canonical columns plus the fixed-covector Hessian and by a separate integration over tagged directions. In particular the change of reference optical energy alone would omit the induced interaction and the quadratic metric term.

Across cutoffs 16, 20, 24 and 28, the largest unscaled metric row residual is below $4.0\times10^{-11}$, the sum of signed quadratic energies closes within $7.3\times10^{-12}$ and the largest individual rate identity error is below $3\times10^{-15}$. These are numerical residuals of the finite system. The normal-observer check at a specific location has its own radial convergence test.

## Stationary stress against the shift of the mean

The first-harmonic work is the part relevant to growth of that harmonic. For the individual sector work on the **entire** changing metric through order two, a stationary stress can also work on the driven mean $\bar c_2 |a|^2$. A double harmonic pairs to zero with stationary stress by angular integration. Compute the additional power as $-2\sigma \,\partial_c H_{i,0}\cdot\bar c_2$ at fixed canonical matter coordinates. There is no real partner factor on the mean. Apply the opposite action convention to the gravitational term. The sum of the matter corrections equals the stationary gravitational gradient paired with $2\sigma\bar c_2$.

The [mean calculation](../src/bhsm/systems/replacement_mean.py) solves the driven fields and integrates the occupied optical directions again. In the mean optical vertex all terms odd in radial velocity integrate to zero along the original complete orbit. The Maxwell correction uses the stationary electric and magnetic stress and the shift coupling to their momentum. The charged correction uses the linear spin Hamiltonian with the stationary pair and fixed potentials. The gravitational gradient is obtained by varying the spatial action at zero background velocity.

Both near-unit modes pass the independent mean checks at orders 16 and 20. At order 20 the additional net power is below $5\times10^{-16}$, although the individual corrections matter. For the near $-3$ mode, the [previous nonlinear failure](BHSM_MOVING_ASSOCIATION.md#an-unsuccessful-extension-near-minus-three) precludes a comparable claim about the mean. The first-harmonic work uses only that mode's linear fields.

## Interference and a positive measure of distortion

For three temporal responses on one spatial axis let $c_j$ and $F_{ij}$ be their metric and sector force columns, and $\lambda_{jk}=i(\bar z_j-z_k)$. Arbitrary complex initial coefficients include all their relative phases. The work matrix is the sum of the velocity-force pairing and its adjoint,

$$
 D_{i,jk}=i\bar z_j c_j^\dagger F_{ik},\qquad
 P_i=D_i+D_i^\dagger,\qquad
 W_{i,jk}(T)=P_{i,jk}\frac{\exp(\lambda_{jk}T)-1}{\lambda_{jk}}.
$$

The independent stored-energy matrix is $E_{jk}=c_j^\dagger(K+\bar z_j z_k B)c_k$. Element by element, $\sum_i P_{i,jk}=\lambda_{jk}E_{jk}$. At order 28, normalizing each column to unit diagonal geometric energy gives an energy matrix with eigenvalues about $-7.0744,0.9997,9.0747$. On that same normalization the possible one-circuit works per unit squared coefficient norm range from $-0.05828$ to $+0.07459$. The indefiniteness prevents using signed geometric work alone as a stability measure for mixtures.

For a separate test use the spatial strain $Q$ and the first variation of signed proper charge density $\delta \rho=(\delta\rho_{\rm can}-3u\rho_{{\rm can},0}/S)/S^3$ measured by the normal to the optical slices. The spatial metric has determinant factor $S^3$ and the shear is trace-free. For either perturbation $v_j$, use $G_{jk}=2\int v_j^*v_k\,S^3 d\mu$ with the background reference measure. Each is a positive definite Gram matrix in the finite three-mode calculation. This is a squared change from the prepared state. Charge conservation does not imply constancy of this squared contrast.

The matrix of an interval average from $0$ to $L$ is $\bar G_{jk}=G_{jk}(\exp(\lambda_{jk}L)-1)/(\lambda_{jk}L)$. For two such intervals starting a time $T$ apart, the generalized eigenvalues of $\bar G_{jk}(\exp(\lambda_{jk}T)-1)$ relative to $\bar G$ bound the fractional change for **all** complex mixtures. Take $T=L=2\pi$ for the circuit comparison. For arbitrary starting time the coefficients simply acquire their accumulated amplitudes and phases. The same bounds apply as long as the linear approximation is valid.

## Removing a preferred averaging period

There is also a sufficient estimate with no synchronization of the observation windows. Apply a backward moving average of duration $L$ twice to the squared perturbation. This gives a triangular weight on the preceding $2L$. After scaling the original Gram matrix to unit diagonal $C$, the derivative matrix is

$$
 H_{jk}=C_{jk}\frac{(1-e^{-\lambda_{jk}L})^2}{\lambda_{jk}L^2}.
$$

For $s_j=2\sigma_j$, the diagonal of $L^2H$ is $(1-e^{-s_j L})^2/s_j$. The off-diagonal absolute row sum is at most $b_j=\sum_{k\ne j}4|C_{jk}|/|\lambda_{jk}|$, since $\Re\lambda_{jk}>0$. Strict diagonal dominance and positive diagonal then give a positive definite derivative whenever

$$
 \max_j s_j b_j<1,\qquad
 L>\max_j \frac{-\log(1-\sqrt{s_j b_j})}{s_j}.
$$

The [window calculation](../scripts/bhsm_replacement_window.py) uses the stored matrices. At order 28 sufficient lengths are 36.574 optical time units for shear and 79.366 for charge, rounded up. Over all four resolutions $L\ge81$ suffices for both. This is a bound on the chosen diagnostic in linear theory. It supplies no relaxation time, lifetime, synchronization condition or nonlinear long-time guarantee.
