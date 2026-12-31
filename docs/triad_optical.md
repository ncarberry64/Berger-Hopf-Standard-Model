# Three temporal disturbances on one optical axis

[Work](BHSM_REPLACEMENT_WORK.md) · [Calculation](../src/bhsm/systems/triad_optical.py) · [Tests](../tests/test_systems_triad_optical.py)

Each positive integer $i$ labels the same spatial harmonic with frequency $z_i$. The negative label carries spatial index $-1$ and frequency $-\bar z_i$. Products have the summed spatial and temporal frequencies. In particular, two opposite spatial harmonics produce a spatial mean that can oscillate. One negative label and an unordered pair of positive labels produce eighteen distinct cubic returns. Ordered products count each distinct permutation once.

For each monomial $J$ compute the coefficients of $L=\sqrt{v^T e^{-Q}v}$, $W=(1+h)L-\beta\cdot v$ and $U=I(1+h)/L$ in the original optical frame. The orbital Fourier harmonic $k$ of the brightness responds to the direct Hamiltonian drive plus the bilinear advection over every ordered split of $J$, divided by $z_J-k$. The quadratic solve supplies the induced geometry. Add its linear brightness once before calculating cubic advection. Projection onto a different pole changes only the last brightness inverse.

The lapse and shift rows are coefficients of $I L$ and $-I v$. For symmetric shear test $T$, the stress is $U v^T\delta_T e^{-Q}v/2$. The derivative inserts one $-T$ at every position of each exponential product. Retaining terms with up to three further factors of $Q$ gives the cubic source.

At cutoff 16 near $+1$ with orders $(16,20,34,44)$ the projected optical force agrees with the independent sum of prior direct and induced returns within $1.3\times10^{-14}$ absolute. A common-frequency control recombines all eighteen coefficients against an independent run with summed fields. Unequal-frequency tests check real partners and the final frequency substitution.

An underresolved synthetic run at 18 half-orbit samples failed conjugacy. At 72 samples the test passes. For the actual three modes at cutoff 16 and angular order 38, the largest relative array norm discrepancy over six mean-sector brightness pairs falls from $5.25\times10^{-11}$ at 48 samples to $5.33\times10^{-15}$ at 72. The largest mean brightness coefficient near $-3$ is about $7.9\times10^8$ per squared amplitude. Small relative errors can coexist with large absolute deviations. These optical controls alone cannot establish nonlinear stability.
