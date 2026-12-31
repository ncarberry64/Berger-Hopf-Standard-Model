# Why the same current can preserve, form or remove a parent state

[Whole study](BHSM_TRANSITIONS.md) · [Saved energies and spin sums](weak_levels.md) · [Calculation](../src/bhsm/systems/transition_motion.py) · [Independent checks](../tests/test_systems_transition_motion.py)

**A short visit to a resonance can leave the parent nearly untouched. A long enough visit can transfer nearly all of its population to the three outgoing particles.** Reversing that controlled passage lets the matching three-particle state form the parent. There is a further effect even at fixed geometry. The charged daughter and its antineutrino can interact again through the same current. That shifts the energy match.

These results concern a specified finite projection of the [weak contact](weak_matching.md). They show coherent transfer and return. They neither imply a macroscopic decay law nor give a physical lifetime.

## Which states interact?

Take one charged parent $h$ in a lowest spatial spinor of sign $s$ and one fixed spin. Retain, for each lighter charged species $j$, the lowest $j,\nu_h,\bar\nu_j$ states. Distinct species are unblocked. The [saved spin integral](weak_levels.md#the-spin-selection-test) couples the parent to just one normalized combination of spins in each such channel, with charged sign $-s$. Call this combination $|j\rangle$. The two spin choices for the parent give orthogonal combinations. The muon has one retained exit. For the tau we keep both exits together.

Use the normal-ordered Hamiltonian $+C:J_+\cdot J_-:$ with $C=2/v^2$. Normal ordering specifies the vacuum subtraction for this projection. Fix the creation order in a daughter state to neutrino, charged lepton, antineutrino. Suppressing the spin and species sums, the term for parent removal contains $\nu_h^\dagger l_h l_j^\dagger d_j^\dagger$, with $d_j^\dagger$ creating the antineutrino. Moving $l_h$ past the last two factors gives a plus sign. The same contraction contains $d_i l_i l_j^\dagger d_j^\dagger$. It annihilates a charged daughter and its antineutrino, leaving $\nu_h$ as spectator. Normal ordering gives $+l_j^\dagger d_j^\dagger d_i l_i$. This includes $i=j$ as well as conversion between the two tau exits.

Use the same constant $+$ and group-valued $-$ spinor frames as in the saved calculation. For incoming charged sign $-$, the spin operator on the charged and antineutrino indices is $-I$. Indeed the Pauli contraction gives twice the difference of the direct and exchanged products. Averaging one group element and its conjugate gives $I/2$ in the first product, while the second gives $I$. For charged sign $+$ the operator is $2(|\Omega\rangle\langle\Omega|-I)$, with $\Omega_{ja}=\delta_{ja}$ on the two spins and $\|\Omega\|^2=2$. The created pair in that case lies along $\Omega$. Coupling between opposite daughter signs vanishes by the odd group average. The independent tests integrate the full four-index operator before applying it to the created spin states.

## The finite Hamiltonian

Use conformal time $d\eta=dt/R$ and $A=vR>0$ with real scalar amplitude in the sweep. The following entries are dimensionless. With $p=3/2$ define
$$
 e_f=\sqrt{p^2+Y_f^2 A^2/2},\qquad
 L_f(\sigma)=\tfrac12(1-\sigma p/e_f),\qquad
 c=RC/V=1/(\pi^2A^2).
$$
Here $V=2\pi^2 R^3$. Put $b_j=\sqrt{L_j(-s)}$. The saved creation spin sums $f_s$ and the pair eigenvalues $\kappa_s$ above give $(f_+,\kappa_+)=(8,-1)$ and $(f_-,\kappa_-)=(2,2)$. After subtracting the common energy $e_h$ the equations are
$$
 i\frac{d}{d\eta}\begin{pmatrix}a\\z\end{pmatrix}
 = H(A)\begin{pmatrix}a\\z\end{pmatrix},\qquad
 H=\begin{pmatrix}0&g^T\\g&D+\kappa_s c b b^T\end{pmatrix},
 \quad D_{jj}=e_j+3-e_h,\quad
 g_j=c\sqrt{f_s L_h(s)}\,b_j .
$$

The parent amplitude is $a$ and the daughter amplitudes are $z$. This projection uses instantaneous free positive charged modes and a real continuous frame with zero diagonal basis connection. Evolution of $a,z$ is continuous, including the phases. Changing $A$ supplies work through $\langle H'(A)\rangle \dot A$ in the subtracted frame. Including the reference energy and restoring proper time requires using $(H+e_h I)/R$. The path is prescribed. The equations do not select its history or an external source of work.

The term $\kappa_s c b b^T$ changes the channel detuning to $d_j=D_{jj}+\kappa_s c b_j^2$. With only one exit the exact maximum transfer at fixed $A$ is
$$
 \max_\eta |z_j|^2 = \frac{4g_j^2}{4g_j^2+d_j^2}
$$
from a pure parent. For the muon with $s=+$ this is only **0.914291** at the saved free equality $D_j=0$. At $d_j=0$ it reaches one after $T=\pi/(2g_j)$. The orthogonal three-particle combinations cannot supply the parent within this projection. In particular incoherent arrivals do not implement the inverse of the decay calculation.

## Reuse the short moving history

The [earlier path](weak_levels.md#what-can-still-change-over-finite-time) also has a small complex scalar rotation. For this test use its freely transported charged legs, with the contact evaluated instantaneously on that background. In the interaction picture the orbital factors stay the same. The chiral amplitudes are now complex numbers of magnitude at most one. Take parent sign $+$ throughout this paragraph.

The [saved upper bound](../artifacts/systems/weak.json) $B<8\times10^{-10}$ bounds $2\int C/V\,dt$ by the common time and coefficient bounds. The absolute first-order integral into the normalized daughter combination is $\sqrt2$ times the stored one-spin amplitude, since the two nonzero spin tuples have the same time dependence and spatial magnitude two. The coupling vector has norm at most $4C/V$ for at most two exits. The pair block has norm at most $2C/V$. Thus $\int\|H_I\|\,dt\le3B$. Iterating the integral equation once and using unitarity bounds the amplitude remainder after first order by $(3B)^2/2<2.88\times10^{-18}$, including repeated exchanges.

The first-order reverse amplitude has the same absolute value by Hermiticity. Subtracting the remainder from each direction separately gives transition probability above $3\times10^{-22}$ for the muon channel and above $5\times10^{-20}$ for each tau channel. Total probability outside the parent stays below **$2.6\times10^{-18}$** in this calculation, including at intermediate times by the same integrated norm bounds. The lower bounds concern the full stored duration only. These are conditional probabilities in a restricted space, with the initial occupations of the external test states taken unblocked.

## A controlled crossing and its reverse

Here the initial parent is pure. Use $\log A$ as the direction of change, keeping $\eta$ as the clock. Define $A_0$ by the saved free equality for the selected exit $j$, and $A_*$ by $d_j=0$ near $A_0$. This is the shifted diagonal crossing. Mixing with the other tau channel is still included. Set $g=g_j(A_*)>0$, $G=\|g_{\rm vector}(A_*)\|$ and $T=\pi/(2g)$. Rounded values follow. The sign labels the parent spatial mode.

| Selected channel | Sign | $A_*/A_0-1$ | $T$ in conformal units |
|---|---:|---:|---:|
| Muon to electron | $+$ | $-2.593\times10^{-10}$ | $9.276\times10^8$ |
| Muon to electron | $-$ | $+2.540\times10^{-14}$ | $1.874\times10^{11}$ |
| Tau to electron | $+$ | $-7.184\times10^{-8}$ | $3.347\times10^6$ |
| Tau to electron | $-$ | $+2.540\times10^{-14}$ | $1.126\times10^{10}$ |
| Tau to muon | $+$ | $-7.090\times10^{-8}$ | $3.392\times10^6$ |
| Tau to muon | $-$ | $+1.020\times10^{-9}$ | $5.666\times10^7$ |

The implementation uses ball arithmetic at 65 decimal digits. It checks the sign on either side of each root, the saved matrix elements at $A_0$ and derivative bounds on the whole window $|x|\le16G$ with $x=\log(A/A_*)$. It tests $-5<d_j'<-3$, $\|H'\|<5$, $\|g_{\rm vector}\|<1.01G$ and, when present, absolute competing detuning above $48G$ and absolute cross-scattering below $G$. Primes here use $\log A$. The derivative norm is bounded by absolute row sums.

**Persistence at fixed endpoints.** At $x=\pm16G$ the target detuning has magnitude at least $48G$. The daughter block has smallest singular value at least $47G$. For constant $H$, $\|H\psi\|$ stays equal to its initial value $\|g_{\rm vector}\|$. The daughter row then gives $\|z\|\le2(1.01)/47$. The escape probability is below **0.002** for all durations.

**The competing tau exit.** Hold the center fixed. Denote the parent and target pair by $P$, the other exit amplitude by $q$, its diagonal by $d$ and its coupling vector to $P$ by $u$, with $U=\|u\|$. The parent and target alone evolve under $g X$ with Pauli matrix $X$. For $q(0)=0$, integration by parts in the oscillatory integral for $q$ and $\|\dot P\|\le g+U|q|$ imply
$$
 \sup_{[0,L]}|q|\le \frac{U(2+g L)}{|d|-U^2L},
 \qquad L=2T .
$$
The denominator is positive in all four tau cases. Multiplying the bound by $1+UL$ controls the norm error of the entire state relative to the isolated pair, including the return stroke. This error is below $0.005$. The muon has no competing lower exit in this space. The fixed center therefore transfers to the target at $T$ and returns to the parent at $2T$ with probabilities each above **0.99997**.

**A family of moving passages.** Traverse the window from $-16G$ to $16G$. Require a central interval of length $T$ with $\int |x|\,d\eta\le0.005$. On the two outer intervals together require $\int\|H-\operatorname{diag}H\|\,d\eta\le0.005$. One example crosses the central interval linearly from $-g/250$ to $g/250$ and uses a linear ramp of duration $0.001/G$ on each side. The central integral is $\pi/1000$ and the ramp contribution is bounded by $2.01G$ times the total ramp duration.

Unitary variation of constants bounds the central evolution error relative to the fixed center by $5(0.005)$. Replacing the outer intervals by diagonal phases costs at most $0.005$. These phases preserve the initial and target rays. Including the competing channel costs a further $0.005$. Thus the amplitude norm outside the target is at most $0.035$ and the target probability exceeds **0.998**. This is one sufficient class of prescribed passages. Merely crossing $A_*$ supplies no minimum transfer. Indeed $|d(\arcsin\|z\|)/d\eta|\le\|g_{\rm vector}\|$ away from the endpoints, by the daughter equation and unitarity. A rapid passage with small integrated coupling leaves the parent largely populated.

The frozen-basis matrices are real symmetric for the real histories in this sweep. Reversing the order of the short unitary factors transposes the full propagator. Starting with the normalized daughter combination in the reversed environment therefore gives exactly the same probability for forming the parent. The experiment requires the coherent three particles with the right energy, spin and phase relations. It is distinct from spontaneous creation from vacuum.

## How far can the conclusion travel?

The contact approximation, scalar history and restriction to the selected modes are hypotheses. The retained Hamiltonian includes repeated transitions and pair scattering among its exits. It excludes neutral currents, higher angular levels, other occupations, channels with further pairs or hadrons, external collision partners, virtual corrections and vacuum dressing. Scattering on the spectator neutrino can access states outside this space. A finite-temperature ensemble, a changing gauge kernel or a different external normalization needs its own projection.

For a common clock and a candidate isometric embedding $I(\eta)$ into a larger unitary system $K$, variation of constants bounds the extra state error by
$$
 \int \|(K I-I H-i\dot I)\psi\|\,d\eta .
$$
This includes motion of the basis and leakage into omitted channels. The current record does not bound it. The long conformal durations make even a small persistent error important. The projected transfer, coherent formation and persistence estimates cannot yet be promoted to probabilities of the full physical model.
