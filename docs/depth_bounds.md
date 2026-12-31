# Does recovery happen between samples?

[Physical question](BHSM_DEPTH_RESPONSE.md) · [Equations and preparation](depth_local.md) · [Coefficient checks](../src/bhsm/systems/depth_bounds.py)

For the two direct displacements at either saved energy, the finite charged state stays separated from the entire prepared orbit through two middle-to-pole round trips. For these and the tested field impulses, the angular electric pattern remains nonzero throughout the inner region. These are comparison inequalities conditional on numerically checked coefficients. There is no interval enclosure of the matrices or extrapolation to an unlimited set of modes.

## Control the whole time interval

Use the fixed radial gauge and the rotating axes and column phases of the [local calculation](depth_local.md). Let $\psi_*$ be the coefficient columns of the prepared state, $o$ the signed occupations, $W=\mathrm{diag}\sqrt{|o|}$. Use
$$
 D=\|(\psi-\psi_*)W\|_F,\qquad
 L^2=\sum_i (|\delta v_i|^2+d_i|\delta y_i|^2).
$$
Here $D$ denotes a distance, distinct from the Gauss flux. The wave norm uses inertial velocities in rotating coordinates. For the quadrature weights $w$, radial synthesis matrices $B$ for each angular and leg component, evaluation row $e$, and Gauss primitive matrix $P$, form three tables
$$
 M=e/(s\sqrt N),\quad
 C=\mathrm{diag}(w)^{-1}P^T\mathrm{diag}\sqrt{w/(N\Lambda s^4)},\quad
 K=M\,\mathrm{diag}(d_i^{-1/2}).
$$
The first maps wave position to angular interaction, the second maps normalized radial flux to potential, and the third uses energy-normalized position. For each table $T$ compute
$$
 a_T=\|\mathrm{diag}(\sqrt{w n_*})T\|_2,\quad
 b_T=\max_B\lambda_{\max}\left(B^\dagger\mathrm{diag}(w\|T_{\rm row}\|_2)B\right),
 \quad n_*=\sum_l |o_l|\,|u_{*,l}|^2 .
$$
The three pairs are bounded by $(a,b)=(.1555,5.81)$, $(g,h)=(.0421,.542)$, $(k,l)=(.062,.494)$. Positive and negative occupations enter the estimates by absolute value. A real test vector of unit norm produces a Hermitian multiplication operator. Its pointwise norm is the scalar magnitude or the Euclidean length of the vector multiplying $X\sigma$. The first constant bounds its action on the reference by contraction of the orthogonal projection. The second bounds its operator norm on the retained space by the absolute quadratic form. This argument includes angular mixing between distinct radial bases.

Expand a current difference into two terms linear in the column changes and one quadratic term. Duality against the unit test vector gives wave force change at most $2aD+bD^2$ and normalized radial flux change at most $Q=2gD+hD^2$. In the equation for the column difference, the full instantaneous Hamiltonian multiplying that difference generates norm-preserving motion. The remaining potential difference acts on the reference. The wave oscillator and frame rotation are skew in the energy norm. Consequently the upper derivatives obey
$$
 D'\le gQ+kL+\epsilon,\qquad L'\le 2aD+bD^2+\epsilon,\qquad \epsilon=10^{-9}.
$$
The residual allowance covers each computed reference equation. For a comparison column set take the fixed reference plus the initial displacement evolved unitarily with the reference Hamiltonian in rotating axes, including the column phases. The distance $E$ from this comparison starts at zero and obeys
$$
 E'\le (g+hD_0)Q+(k+lD_0)L+\epsilon.
$$
For field impulses $D_0=0$ and $L_0$ equals the added speed. For the opposite charge displacements $L_0=0$. The bounds below use the larger norm in each row.

| Saved budget | Direct $D_0$ interval | Field $L_0$ below | Direct $D$ below | Direct $L$ below | Direct $E$ below | Field $L$ below |
|---|---|---:|---:|---:|---:|---:|
| `out` | .02048 to .02051 | .0291 | .03346 | .07113 | .0152 | .0431 |
| `in` | .02069 to .02072 | .0293 | .03384 | .07215 | .0154 | .0434 |

For 4096 steps of length $h_t=6.284/4096$, take trial endpoints $D+.01h_t,L+.025h_t$. The derivative bounds there are strictly below .01 and .025. Monotonicity then contains each full step by first exit. Advance by those endpoint upper derivatives times $h_t$, also for $E$. This covers $2\pi$ continuously.

## A test indifferent to phase and rigid angular orientation

Use $P_1$ for the projection onto $\lambda=11/2,n=1$ with either mass component and every angular direction. The columns remain orthonormal by the common Hermitian evolution and individual phases. Thus for the signed occupation operator $\Delta=\psi\,\mathrm{diag}(o)\psi^\dagger$,
$$
 \sqrt{\mathrm{Tr}(P_1|\Delta|)}=\|P_1\psi W\|_F.
$$
All rigid angular rotations commute with $P_1$. On the prepared orbit this number is .00216787, below .00218. In each displaced column of $(\psi(0)-\psi_*)W$ take the largest projection onto a single eigenvector of the stationary rotating Hamiltonian. Denote those four projections by $Z$. Each acquires only a phase in the comparison. Check
$$
 \|(1-P_1)Z\|_F+\|(\psi(0)-\psi_*)W-Z\|_F+6.284\times10^{-9}<.0021 .
$$
The last term allows a checked eigenvector residual below $10^{-9}$ in the combined norm. The discarded part propagates unitarily, so this limits the projection loss of the frozen displacement at every time. Its total norm remains $D_0$. By Pythagoras and the triangle inequality the live reading exceeds the prepared reading by at least
$$
 \sqrt{D_{0,\min}^2-.0021^2}-E_{\max}-2(.00218)>.0008
$$
for **each** matched row of the table. This excludes equality even of the signed occupation operators after phase changes or rigid reorientation. It does not exclude a return of individual observables, other preparations or later recovery. An arbitrary change of radial gauge would require transforming the diagnostic as well.

## Electric contact and twist

In the inner region $3\pi/8\le\rho\le5\pi/8$, the row norm $\|e\|$ is below 6. On the reference $\|e y_*\|>1.2$, $\|e v_*\|>2.7$. To check between spatial nodes expand the retained $s$ times polynomials as $\sum_{j=1}^{24}T_j\sin(j\rho)$. Evaluate on 4097 equally spaced points. For the row, add half a step times $\|(1,\ldots,24)\|_2\|T\|_2$ to the sampled maximum. For a vector subtract half a step times $\sum_j j\|T_j y_*\|$ or the corresponding expression for $v_*$ from its minimum.

With $d_1>4$ and $L<.0723$, the normalized angular potential stays above $1.2-6(.0723)/2>.98$ and the normalized angular electric coefficient above $2.7-6(.0723)>2.26$. Common positive scale factors leave the twist sign unchanged. At each depth the invariant angular one-form satisfies $U\wedge d_{\rm angular} U=2s_{\rm hand}|U|^2\,{\rm vol}_{\rm unit}$. Both signs are related by the opposite choice of oriented coframe. The evolving radial electric field is separate. The calculation preserves contact in the chosen angular sector. It assumes the intrinsic handedness and supplies no proof of a microscopic knot invariant or a rule preventing mixing with a different sector.
