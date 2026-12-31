# How the finite occupation changes charged timing

[Timing study](BHSM_TIMING.md) · [First angular motion](coupled_response.md) · [Calculation](../src/bhsm/systems/timing_charge.py) · [Checks](../tests/test_systems_timing_charge.py)

As a neighboring angular state fills, its source column has less amplitude left to drive it. This fixes one nonlinear term in the motion. The redistributed charge also makes new electric and magnetic fields. The largest of their resolved timing contributions comes from the angular average.

## A constrained occupation

Keep the [two signed columns](circulation_moving.md) and their [neighboring angular sectors](selection_modes.md). Use the restored growing vector in the first plane and its exchanged complex conjugate in the second. Their relative longitude can be chosen freely. On each background column $j$ let $P_j$ be the sum of squared moduli of its four sideband vectors. Since the angular sectors are orthogonal, the amplitude left on the background column is exactly $F_j=\sqrt{1-P_j}$ in a frame with real positive background coefficient. The two columns remain orthogonal by angular number. Their probability is separately preserved. The real coefficient has zero antisymmetric time pairing, so the sideband time form remains the original signed one. These coordinates apply for $P_j<1$.

Write a positive harmonic of the [joint equations](coupled_response.md#constraint-and-launch) as $x=(u,y)$, with charged rows $u$ and all other rows $y$ including constraints. Let $U=\lambda R^\dagger L^{-1}R$ be the Gauss term and $V=H_{uy}$ the charge coupling in the scaled equations. On the retained first harmonics the part of the Hamiltonian involving these interactions becomes

$$
 \sum_{\text{axes}}\left[(Fu)^\dagger U(Fu)+2\operatorname{Re}(Fu)^\dagger V y\right].
$$

Each row of $F$ uses its own column's remaining amplitude. The free level difference already subtracts the background energy. Keep the purely environmental quadratic and time forms fixed in this calculation. In particular this does not vary the spin frame rotation coefficient a second time.

On equal exchanged axes $P_1=P_2=P=u^\dagger u$. Differentiate **before** equating these probabilities. The derivative of the square root contributes from both planes. At order three the first-axis force in $(z_3G-H)x_3=f$ is

$$
 f_u=-P Uu-\tfrac12 P V y-u\operatorname{Re}\left[u^\dagger(Uu+V y)\right],
 \qquad f_y=-\tfrac12 P V^\dagger u .
$$

Here $z_3=\operatorname{Re}z+3i\operatorname{Im}z$ for the incident growing component. The last scalar in $f_u$ combines contributions from the same physical column in both planes, which are complementary by exchange. The function `depletion` uses the full scaled vector divided by its largest complex charged entry. The tests independently vary the two-column quartic energy on charged and environmental rows. The added torque sums to zero on each axis.

## New fields at order two

For the following formulas normalize each axis to unit charged norm before multiplication by a common amplitude $a$. Then $a^2$ is the probability removed from **each** background column. If the largest charged entry instead has amplitude $A$, $a^2=|A|^2/p$ with $p=0.9999922767622$ on the finest grid.

Take all signed density and orthonormal current bilinears of these sidebands. Subtract the lost background density and current on each column in the mean. The first angular source scales as $a\sqrt{1-a^2}$. The mean, doubled and mixed harmonics scale as $a^2$, with representatives

$$
 (0,0),\quad(2,0),\quad(0,2),\quad(1,1),\quad(1,-1).
$$

The total charge variation integrates to zero. The numerical test evaluates these source harmonics against the direct spinor products at several angles. These are contributions from the saved first sidebands only. Additional second-order spinor and metric perturbations can change the same electromagnetic harmonics.

For phases $(m,n)$ use the normalized Jacobi scalar $g$ with radial factor $y^{|m|/2}(1-y)^{|n|/2}$, degree $k=|m|+|n|+2j$, $L=k(k+2)$ and $M=m+n$. Let $K=(0,\sqrt y,\sqrt{1-y})$ in the oriented frame of the [momentum calculation](coupled_shift.md). Write $B=gK$ and $C=\operatorname{curl} B$. Since $\operatorname{curl}K=2K$ and $K$ generates a rotation, $\operatorname{curl}C=2C+LB+iM\nabla g$. Thus the unit curl modes at $\nu=k+2,-k$ are

$$
 W_\nu=\frac{\nu C+LB+iM\nabla g}
 {\sqrt{2(k+1)|\nu|(\nu^2-M^2)}}\qquad (|\nu|>|M|).
$$

The normalization follows by integration using $\langle B,C\rangle=2$ and $\|C\|^2=L+4-M^2$. The tests differentiate the modes in the local frame and check both the curl and the Gram matrix. At $(1,0)$ the field pairing reproduces the original two Maxwell polarizations.

For charge coefficients $\rho$ and transverse current coefficients $j$ the potential and the negative vector potential are

$$
 (\lambda\rho/L,\ -\lambda j/(\nu^2-\omega^2)),\qquad
 \omega=(m-n)\operatorname{Re}z+2i\operatorname{Im}z.
$$

Omit the scalar constant. This uses the fixed optical Maxwell operator and the particular solution growing from the remote past. At $(1,-1)$ the current overlap with curl $-2$ has magnitude $1.71521\times10^{-5}$ and the frequency's real offset from $-2$ is $-0.000553368$. Keeping the growth in the denominator gives vector potential magnitude $5.84610\times10^{-6}$ per $a^2$.

The function `second` applies these fields to every neighboring charged row and subtracts the shift of each background phase. It uses the same normalization as `depletion`. It excludes all fundamental fields. The tests differentiate the source pairing at fixed induced field to check the resulting force independently.

## Size of the direct electromagnetic correction

For a separate diagnostic hold the optical geometry fixed for all Maxwell inversions. Let $B_{mn}^{(l)}$ denote the source paired with its own potentials above, replacing the growth multiplier 2 by $l$. Use the unit source profiles and conjugate the source in the pairing. On equal axes the cubic first-axis charge force projected onto its own spinor is

$$
 -\operatorname{Re} B_{10}^{(1)}
 -\tfrac12(B_{10}^{(1)}+B_{10}^{(3)})
 +\tfrac12 B_{00}^{(2)}+2B_{20}^{(2)}
 + B_{11}^{(2)}+B_{1,-1}^{(2)} .
$$

The first real term comes from varying the two background probabilities. The two half terms come from reducing the incident background and the fundamental source. The mean term splits equally between axes by exchange. The doubled term differentiates a square. The two mixed terms each contain one factor from each axis.

The mean electric and current terms are $+0.000308624$ and $-0.000332152$. Together the new fields contribute $-2.35273\times10^{-5}+9.74762\times10^{-11}i$ before division by the signed charged form. Including the fundamental terms and dividing by $-0.999998075$ gives a direct first-axis timing term $(2.34305\times10^{-5}+6.00032\times10^{-8}i)a^2$. The second axis has the opposite real shift and the same imaginary contribution. Setting growth to zero yields $2.34301\times10^{-5}a^2$ from the fixed-speed quartic action.

This is a projection onto charged motion alone. Its real sign moves the negative frequency toward $-1$ at small amplitude. Its imaginary part is a force contribution in that projection. Neither determines the coupled frequency after the parent responds. The fundamental part of this separate diagnostic overlaps the normalization calculation above. Only the disjoint new-field force can be added to that calculation.
