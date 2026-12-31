# From the discrete surface to the continuum decay rate

[Whole result](BHSM_TRANSITIONS.md) · [Saved first levels](weak_levels.md) · [Saved rates](weak_rates.md) · [Shell sum](../src/bhsm/systems/transition_shells.py) · [Checks](../tests/test_systems_transition_shells.py)

**Summing the allowed outgoing states on a round three-sphere gives the previously saved continuum rate, including its absolute factor, in a controlled limit.** The input is the same local interaction in both calculations. The result holds separately for either spatial sign of the initial lowest charged spinor.

Take intrinsic canonical spinors with the saved mass ratio $r=m^2/M^2\in(0,1)$, local contact $C=2/v^2$ and two distinguishable massless neutral species. The geometry is stationary. This section computes the first transition matrix element squared summed over free final states. Other interactions between these states enter a different approximation. The [frequency-dependent boundary response](transition_kernel.md) tests where the local assumption can fail.

## Sum the spin states before imposing energy matching

Put $N=MR$, $P=CM^2$, $V=2\pi^2R^3$. Take parent sign $\sigma$, charged daughter sign $s$, daughter level $b$, neutrino level $n$ with sign $-$ and antineutrino level $a$ with sign $+$. All levels are nonnegative integers. Each charged leg supplies one factor of its left probability
$$
 L_h=\tfrac12(1-\sigma\,3/(2N e_h)),\quad e_h=\sqrt{1+9/(4N^2)},\qquad
 L_l=\tfrac12(1-s k/E),\quad k=(b+3/2)/N,\quad E=\sqrt{r+k^2}.
$$
Energies hereafter are in units of $M$. The initial state has a specified unit spin. The [Pauli contraction](weak_levels.md#the-spin-selection-test) is twice the product of the determinants of the two spin pairs. The first pair comprises the parent and antineutrino, the second the neutrino and charged daughter.

In the frame with constant positive lowest spinors, expand scalar functions in unitary matrix elements on $SU(2)$, with Haar measure of total mass one. In an orbital sector of spin $j$ the two-component operator is $RD=2\boldsymbol\sigma\cdot J+3/2$. The invariant frame derivatives give $2J_i$ and the spin connection contributes $3/2$. Adding spin one half gives $\boldsymbol\sigma\cdot J=j$ or $-j-1$, directly from the difference of the three Casimirs. At spatial level $i$ and sign $t$ the orbital index therefore obeys $2j=i+(1-t)/2$. The other orbital index has degeneracy $2j+1$. The full degeneracy is $(i+1)(i+2)$ for either sign.

For clarity, the projector onto the spin branch is
$$
 \frac{u_j I+t\boldsymbol\sigma\cdot J}{2j+1},
 \qquad u_j=j+(1+t)/2 .
$$
In the two-point kernel the denominator cancels the normalization of the scalar matrix elements. The result at relative group element $g$ is $K_j=u_j\chi_j(g) I+t\sum_d\operatorname{Tr}(g_j J_d)\sigma_d$, up to common frame conjugation. Here $g_j$ denotes the representation matrix. For two legs $i,j$ with orbital spins $j_i,j_j$, the determinant contraction is
$\operatorname{Tr}K_i\operatorname{Tr}K_j-\operatorname{Tr}(K_i K_j)$.
In total orbital spin $L$ its character coefficient is
$$
 D_{ij}(L)=2u_i u_j-t_i t_j[L(L+1)-j_i(j_i+1)-j_j(j_j+1)] .
$$
This follows from $2J_i\cdot J_j=(J_i+J_j)^2-J_i^2-J_j^2$. Set the coefficient to zero outside $L=|j_i-j_j|,\ldots,j_i+j_j$ in unit steps. Orthogonality of characters then gives the spin sum $2\sum_L D_{ha}(L)D_{nb}(L)$. The factor four from the Pauli contraction is divided by two for the initial doublet. Rotational symmetry makes the averaged answer equal to the value for either unit incident spin.

## Collapse all neutrino splits at fixed outgoing energy

Write $S=n+a$, $X=b+3/2$, $Y=S+3$, $h=(1-\sigma)/2$ and $d=(1-s)/2$. Only $2L=a+h$ survives on the incident pair, with coefficient $a+2-h$. The integrated strength vanishes unless $S+1+h-b-d$ is even and nonnegative. For the remaining entries the **entire** sum over both neutrino levels at fixed $S$ is
$$
 B_{\sigma s}(b,S)=
 \frac{(X^2-1/4)(Y-sX-\sigma/2)(3Y+sX+9\sigma/2)}{12}.
$$
To verify the reduction put $B=b+d$ and $l=(S+h-1-B)/2$. Set $n=l+t$ for integers $0\le t\le B$. The second pair coefficient is $t(l+B+2)$ when $d=1$ and $(B+1-t)(l+1)$ when $d=0$. Multiply by $2(l+B+3-2h-t)$ and sum the quadratic polynomial in $t$. Any formal endpoint with $n=-1$ or $a=-1$ has zero product. The formula gives the saved $0,8,2,0$ at $b=S=0$. Independent tests integrate the spin-resolved matrix elements by group quadrature and also compare the polynomial with separate sums over the neutrino splits.

The discrete spectral measure of the daughter source is thus
$$
 d\mu_N(W)=\frac{P^2}{4\pi^4N^6}
 \sum_{b,S,s} L_h L_l B_{\sigma s}(b,S)\,
 \delta_{E+Y/N}(dW).
$$
The prefactor is $(C/(VM))^2$. No additional polarizations, color count or adjustable density factor enter. This positive measure is locally finite. Extending the contact to arbitrarily high energies in a self-energy integral would require a separate ultraviolet prescription.

## Take the large-surface limit

Let $w=Y/N$. On a compact energy interval $B_{\sigma s}/N^4$ approaches $k^2(3w^2-2s wk-k^2)/12$ on its allowed sublattice. Each sign takes half the $S$ rows by parity. The limiting domain is $0\le k\le w$. The endpoint offsets shift its edge by at most a constant times $1/N$. The incident left probability tends to $1/2$. Summing the two daughter signs, including their chiral weights and the parity fraction, gives
$$
 \frac{k^2}{48}(3w^2-k^2+2wk^2/E)\,dk\,dw
$$
before the factor $P^2/(4\pi^4)$. For continuous compactly supported energy tests this is ordinary Riemann convergence. On the line $W=E+w$, $0\le k\le (W^2-r)/(2W)$. Thus, with $\rho=d\mu_\infty/dW$, the result for $W>\sqrt r$ is
$$
 2\pi\rho(W)=\frac{P^2}{96\pi^3}
 \int_0^{(W^2-r)/(2W)} k^2
 [3(W^2+r)-4WE-2Wr/E]\,dk
 =\frac{P^2 W^5}{1536\pi^3} f(r/W^2).
$$
It is zero below threshold. To check the integral use
$\int k^2/E\,dk=(kE-r\log[(k+E)/\sqrt r])/2$ and
$\int k^2 E\,dk=[kE(2k^2+r)-r^2\log((k+E)/\sqrt r)]/8$,
both based at zero. At the upper limit $k+E=W$. The resulting $f$ is exactly the [saved phase-space function](weak_rates.md). In particular $2\pi\rho(1)=\Gamma_{hl}/M$. The derivation used the discrete spinor spectrum and a different integration variable from the archived free-space calculation.

## Resolve a finite number of energy lines

For a numerical check use the unit-area window $(1-|W-e_h|/\eta)_+/\eta$. This defines an energy reading, with no intrinsic linewidth assumed. On compact intervals about one the cell size is $O(1/N)$ and the test has slope at most $\eta^{-2}$. Only a strip of area $O(\eta+1/N)$ contributes. Cell variation therefore costs $O(1/(N\eta))$ when $N\eta\ge1$, including boundary cells and the parity offset. The smooth limiting density and symmetric window give bias $O(\eta^2+N^{-2})$. The constants can depend on the fixed mass ratio. Joint convergence holds when $\eta\to0$ and $N\eta\to\infty$.

With $\eta=1/\sqrt N$, the table shows the resolved strength divided by the saved width, for positive incident sign. The [record](../artifacts/systems/transitions.json) includes both signs.

| $MR$ | Muon to electron | Tau to electron | Tau to muon |
|---:|---:|---:|---:|
| 64 | 1.024549 | 1.024542 | 1.025508 |
| 256 | 1.006421 | 1.006419 | 1.006566 |
| 1024 | 1.001622 | 1.001622 | 1.001645 |
| 4096 | 1.000407 | 1.000407 | 1.000415 |

The largest discrepancy at the last size is below **0.042%** across both signs. This tests convergence on the specified inputs. It is not an uncertainty on a physical prediction. Taking zero resolution width at fixed radius generally misses all lines or lands on an isolated resonance. The [survival calculation](transition_survival.md) explains how the order of limits affects a lifetime.
