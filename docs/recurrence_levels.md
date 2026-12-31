# What the initial seven charged levels allow

[Recurrence study](BHSM_RECURRENCE.md) · [Angular conditions](cycle_source.md) · [Maxwell selection](recurrence_maxwell.md) · [Exact calculation](../src/bhsm/systems/recurrence_levels.py) · [Checks](../tests/test_systems_recurrence.py)

**In the seven-level free comparison, a lossless angular source can contain at most one positive and one negative level of the starting block. Every such remaining pair has positive half-region charge contrast and nonzero mean angular source.** This is a necessary restriction on that comparison. The interacting trajectory can move outside the seven levels, change their phases, and carry angular momentum in its electromagnetic field.

## Work backward from the permitted angular spectrum

Use the massless generator $H_f$ only to decompose the motion, as in the [earlier beat calculation](cycle_beat.md). The original winding-five neutral launch occupies seven levels of its first block. Label these by $k=-3,-2,-1,0,1,2,3$ with energies $-11.5,-9.5,-7.5,6.5,8.5,10.5,12.5$ respectively. This is the actual initial mixture before the full dynamics is applied. We allow arbitrary normalized complex amplitudes on this support to ask which mixtures can even pass the angular tests.

Write $p_i^{a,b}=P_i^{(b,a)}(2y-1)$ and strip the endpoint powers $y^{5/2}$ and $y^3\sqrt{1-y}$ from the two radial entries. Unnormalized vectors are
$$
 u_k=(p_k^{5,0},p_{k-1}^{6,1})\quad(k\ge0),\qquad
 u_{-i}=(i p_i^{5,0},-(i+6)p_{i-1}^{6,1})\quad(i>0),
$$
where $p_{-1}=0$. These follow by diagonalizing the two-by-two radial blocks with off-diagonal $2\sqrt{i(i+6)}$, then absorbing the Jacobi normalizations. The neutral upper and lower polynomials have degrees three and two. Higher blocks have zero initial coefficients.

For a positive temporal harmonic $2r$ with $r=1,2,3$ only same-sign pairs of levels contribute. Their products $\bar c_l c_k$ at $E_l-E_k=2r$ enter linearly. For a pair $k,l$ the angular matrix entries are $2\langle u_l,S_j u_k\rangle/\sqrt{j+1}$ before normalizing the columns. The [angular vertex](directional_flow_equations.md#differential-rotation-from-local-angular-momentum) makes these rational integrals of polynomials. The calculation expands each Jacobi polynomial by the binomial formula and integrates each monomial exactly. Restoring the removed row and column factors does not affect rank.

The first $r-1$ angular rows vanish by the [free transition rule](recurrence_maxwell.md). They are precisely the active rows that determine a lossless source at this frequency. The [source map](cycle_source.md#from-a-permitted-field-to-the-required-source) therefore requires the entire coefficient to vanish. The first available square minors are

| Frequency | Pairs in order | Rows | Determinant |
|---:|---|---|---:|
| 2 | (−3,−2), (−2,−1), (0,1), (1,2), (2,3) | 1–5 | −43336375/20469449 |
| 4 | (−3,−1), (0,2), (1,3) | 2–4 | 38150/265837 |
| 6 | (0,3) | 3 | 35/132 |

Consequently **every same-sign product vanishes**. Tuning phases to cancel a single leading current does not suffice. Every pair within a sign appears in one of these rows of the table, proving the restriction. Opposite-sign gaps start at 14. The low-frequency argument makes no sufficiency claim for those gaps or for the dynamic feedback.

## Which properties survive the restriction?

Let $Q$ be upper minus lower probability, equal to the reflected electric charge in the upper half. For each of the twelve possible opposite-sign pairs form the two-by-two matrix of $Q-(11/128)N$, with $N$ the norm, in the same unnormalized basis. Each entry of $Q$ is the full overlap minus twice its integral on $[0,1/2]$. Each diagonal and determinant is nonnegative by exact integration. The determinant vanishes at $(-3,2)$, so
$$
 Q\ge 11/128
$$
is sharp over these pair spans, allowing every relative phase. A single occupied level is included. In each pair the first two components of the two diagonal angular source vectors have nonzero determinant. Their positive weighted mean cannot vanish. The numerical minimum norm over all seven components of the mean is about 5.5823 in the same units as $J$.

This identifies a way that *loss of same-sign interference* could preserve charge separation and a mean differential. It does not require a single preferred final level. The full simulation still has significant same-sign products, a nonzero mass term and feedback. The unperturbed seven-level argument does not impose this bound on the whole trajectory.

## A sign test valid in the full retained space

There is a separate sufficient test with no seven-level support assumption. Let $p$ be the instantaneous squared overlap of the normalized column with the unpaired upper state $u_0=\sqrt6\,y^{5/2}$. Its upper-half probability is $63/64$. If $q=(1+Q)/2$ is the actual upper-half probability, Cauchy–Schwarz on both halves gives
$$
 \sqrt p\le \sqrt{63q/64}+\sqrt{(1-q)/64},\qquad
 Q\ge 2\left(\sqrt{63p/64}-\sqrt{(1-p)/64}\right)_+^2-1 .
$$
Thus $p>(1+\sqrt{1-(31/32)^2})/2=0.62401959\ldots$ protects a positive contrast against arbitrary phases and shapes in the remaining norm. At the end of trip 288, $p=0.649572$ guarantees at least 0.0531 at that instant. The measured contrast there is 0.7710. The sufficient test is conservative and does not imply future retention of that weight.

## Check between samples without assuming a smooth-looking curve

For any Hermitian observable $M$ of norm at most one let $f(t)=c^\dagger M c$. On an interval of length $h$, compare with the free evolution through the actual column at any interior time $s$. The free expectation agrees at $s$ and has second derivative bounded by $K=\|[H_f,[H_f,M]]\|$. At either endpoint its difference from the actual expectation is bounded by twice the integrated [phase-independent departure speed](cycle_beat.md#how-much-can-the-response-change-in-a-flight) between that endpoint and $s$. Linear interpolation of the two endpoint values gives
$$
 f(s)\ge\min(f(0),f(h))-Kh^2/8-2\int_0^h r(t)\,dt .
$$
The half-charge operator is a compression of the sign function, the centroid operator a compression of $2y-1$. For $h=2\pi/192$ the curvature allowances are 0.05363 and 0.00602 respectively. In trips 145–288, Simpson integration of $r$ over adjacent pairs of intervals gives a maximum two-step integral of 0.000949. Nonnegativity lets a two-step integral bound either constituent integral. The resulting numerical lower estimates are 0.4341 and 0.3789. These use numerical endpoints and quadrature. They are not interval enclosures. No such estimate is used to date the first continuous sign change near trip 60.
