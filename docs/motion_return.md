# Test a moving return by evolving it forward

[Study](BHSM_MOVING_LEVELS.md) · [Harmonic equations](motion_resonance.md) · [Reconstruction](../src/bhsm/systems/motion_return.py) · [Checks](../tests/test_systems_moving_levels.py)

**A selected repeating state passes an independent flight test. A nearby state at the same energy can immediately lose access to that exact return.** These statements concern the retained equations. They answer different questions about existence and recovery.

## Reconstruct the initial data

Use the Fourier coefficients from the [spectral solve](motion_resonance.md) for the charged column, transverse potential and speed only. Recompute the angular source and four raw pressures. Recover both angular fields, both ray populations, strain, material displacement and velocity from the original flight generators. This avoids initializing the forward solver with an imposed time series of future fields.

Write $R,k,Q,G$ for the real rotation generator, field symbol, face Gram and age-averaged Gram of a ray sector. At positive frequency $n$ above all its age frequencies, the interior coefficients per field amplitude are
$$
 U_n=-(inI+R)^{-1}R k.
$$
Use the same construction for the tensor sector with subscript $s$. The two angular inverses differ by material inertia. With $D=A^{-1}-k^T G U_n$, $V=(n^2-\Lambda^2)^{-1}\Lambda^2 C$ and $B_n=J_n/\sqrt{2Z}$, solve
$$
 (D-I_{\rm layer}C^TV)w_1=B_n,\qquad Dw_2=-B_n,\qquad
 v=Vw_1,\qquad x=(v+Cw_1)/(in).
$$
The tensor amplitude in scaled coordinates solves $(\Omega_s^2-n^2+k_s^TG_s U_{s,n})a=-\sqrt{\gamma}P_n$. The mean fields use the stored angular inventories and orbit means. Sum the resulting harmonics at zero phase to obtain the two angular and tensor moments and the material coordinates. The nonrigid displacement and speed are part of the return. A shift of the cyclic rigid coordinate is allowed.

The incident first ray must match the material velocity on the cut. Shear must have vanishing incoming transported intensity. They require translating waves of age frequency $-n$ with cut amplitudes $u v-U_n w_1$ and $-\Pi_{\rm shear}(k_s+U_{s,n})a$. These waves are orthogonal to every retained age moment, but carry energy. Each positive frequency contributes its cut amplitude squared in the corresponding face norm to the energy of the real wave pair. There is no extra transparent wave here. The outgoing trace over the preceding trip uses the matched cut, the angular field and strain. The rolling memory coordinates vanish initially because the oscillations lie above all retained age frequencies and the derivative has no constant part.

## Forward check with the original work equations

Evolve one full trip with the [history equations](../src/bhsm/systems/preparation_history.py) and no supplied future drive. Compare the column after undoing its predicted common phase. Also compare the remaining state, excluding rigid angle and integrated work counters, and the entire outgoing trace. The separately reconstructed live energies agree with the spectral values to the reported precision.

| Oscillations | Angular degree | Intervals | Column error | Largest other state error | Contact plus shear loss |
|---:|---:|---:|---:|---:|---:|
| 16 | 7 | 192 | $2.51\times10^{-11}$ | $8.56\times10^{-8}$ | $1.41\times10^{-16}$ |
| 16 | 7 | 384 | $3.63\times10^{-13}$ | $1.05\times10^{-9}$ | $2.85\times10^{-20}$ |
| 16 | 7 | 768 | $2.01\times10^{-13}$ | $8.97\times10^{-12}$ | $2.27\times10^{-22}$ |
| 20 | 9 | 384 | $5.46\times10^{-13}$ | $2.57\times10^{-9}$ | $1.59\times10^{-19}$ |
| 22 | 9 | 384 | $5.78\times10^{-13}$ | $2.83\times10^{-9}$ | $3.11\times10^{-19}$ |

Values are numerical scales rounded upward. The returning 16-cycle candidate has minimum sampled contrast 0.8022 and live energy 6.488218. Its numerical contact loss decreases strongly with finer trace sampling. Its nonlinear angular residuals at higher degree [remain nonzero](motion_resonance.md#the-angular-cutoff-matters). No independent existence proof for the untruncated equations follows.

## A restriction on recovery even at fixed initial energy

Consider an exact lossless relative periodic solution in the closed model with a moving charged projector at some phase. The following argument assumes the admissible data include small changes of the column and nonrigid velocity at fixed bulk ray data. This is the initial-value setting with one-sided boundary traces. A further physical preparation restriction would have to be checked separately.

At that phase put $r=(1-cc^\dagger)Hc$, where $H$ is the full instantaneous charged Hamiltonian. Then $\|r\|>0$ is the speed after removing common phase. Change the normalized column along $c(\theta)=c\cos\theta+(r/\|r\|)\sin\theta$, keeping the reflected partner. Recompute the two angular constraints. The energy derivative is $4\|r\|$ at zero, including the angular and pressure terms. Independently change a nonrigid relative material velocity by $\eta$. Its rigid angular momentum is unchanged, and the column norm and winding keep the pair's inventory fixed. The implicit function theorem gives a small $\theta(\eta)$ restoring **exactly the initial live energy**.

At the cut the incoming sky has not yet changed. The velocity increment causes mismatch $-\eta Ue_1$, whose squared face norm is $\eta^2/6$. With quarter reflection the initial right-hand dissipation rate is $\eta^2/(16T)$. The outgoing trace adjusts to the boundary law at launch. For a continuous incoming trace the positive loss persists over a short interval. The live budget is thereafter strictly below the energy of every phase of the original orbit. Continuity of energy forbids convergence back to it in the full energy state, even allowing a phase shift.

This **excludes attraction of a whole neighborhood to one such orbit** in the stated topology, including on the equal-energy surface. It does not exclude bounded stability, partial recovery of observed charge and circulation, approach to a family of different energies, or an individual specially selected path.

For the degree-seven numerical candidate use its real time section. The projected speed is 6.45187. The solver restores the energy by a small rotation of the charged column. At 384 intervals the checks give

| Nonrigid velocity change | Column rotation | One-trip angular mixing |
|---:|---:|---:|
| +0.010 | $-4.93\times10^{-8}$ | $8.1011\times10^{-7}$ |
| +0.005 | $-1.40\times10^{-8}$ | $2.0253\times10^{-7}$ |
| −0.005 | $-7.30\times10^{-9}$ | $2.0253\times10^{-7}$ |

The initial energy discrepancy is below $2\times10^{-15}$. The work discrepancy during the trip is below $2.1\times10^{-12}$. Charge contrast stays above 0.802 and angular inventories hold. Halving the velocity change gives about one quarter of the mixing. These are separate controls and never enter the release history.
