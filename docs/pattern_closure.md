# How much agreement counts as recovery?

[Parent patterns](BHSM_PARENT_PATTERNS.md) · [Trip 1158](../artifacts/systems/moving_response_history.json) · [Calculation](../src/bhsm/systems/pattern_closure.py) · [Tests](../tests/test_systems_pattern_closure.py)

**Two preparations can agree on the instantaneous charge, energy, circulating currents, magnetic field, directional pressure and even the initial material acceleration. The field and pressure can still diverge immediately.** There is a way to resolve this ambiguity locally in the retained single-column problem. It uses the rates of the spatial currents alongside the values.

## What a parent velocity change generates immediately

Start with the [moving layer](preparation_dynamics.md) at 1158. Change only the four strain rates, as in the [fixed-speed test](../src/bhsm/systems/pattern_history.py). Write $q$ for strain coordinates and $d=s q$ for the coefficients in the Hamiltonian, with $s=0.0324873667181$ in these trials. Use $x$ for the real and imaginary components of the charged column and the transverse Maxwell coordinates $(p,v)$. The four [pressure loads](../src/bhsm/systems/preparation_force.py) $\Pi_i(x)$ enter the energy as $d_i\Pi_i$. Denote the Hamiltonian vector field of each load by $F_i$. The instantaneous dependence is

$$
 \dot x=f(x,\text{angular and material data})+\sum_i d_i F_i(x).
$$

The material variables in $f$ exclude the four strain rates. Changing them leaves the first rates of the angular variables entering $f$ unchanged at the cut. Therefore if $u=\Delta\dot d$, both $\Delta x$ and $\Delta\dot x$ vanish initially and the following differences hold exactly at the cut,

$$
 \Delta\ddot x=\sum_i F_i u_i,\quad
 \Delta\ddot\Pi=B u,\qquad B_{ji}=D\Pi_j F_i=\{\Pi_j,\Pi_i\}.
$$

These are the coefficients of twice the quadratic term in elapsed optical time. The pressure matrix is skew because each load drives its conjugate response through the same antisymmetric Hamiltonian matrix. In particular $u^T B u=0$. A change along one strain initially redistributes pressure into other directions. This does not determine the sign of work over a whole circuit.

The transverse **coordinate** law is $\dot p=(I+\sum_i d_i W_i)v$, where $v$ is the canonical rate variable. The resulting $\Delta\ddot p=\sum_i u_i W_i v$ includes the reciprocal Maxwell stress. For the charged column, project the complex acceleration orthogonally off the reference line with $I-cc^\dagger/(c^\dagger c)$. The table gives the smallest singular values of the three real linear maps from $u$, using Euclidean coefficient norms. The pressure columns use the four retained load coordinates. The potential uses the 27 raw transverse coefficients, without curl weights.

| Cut at 1158 | Charged profile | Transverse potential | Pressure |
|---|---:|---:|---:|
| Electron | 3.043083 | 0.00138151 | 13.175844 |
| Muon trial | 3.047988 | 0.00138037 | 13.370207 |
| Tau trial | 2.305474 | 0.00138374 | 0.114152 |

**Every nonzero change of strain rate therefore generates all three responses at second order** in the tested finite model. These bounds also apply on the three-dimensional tangent space of a fixed-speed rotation. Multiply by $\|\Delta\dot d\|$ for a bound on each acceleration. This is an initial response test. It establishes neither damping nor complete restoration. The pressure brackets are checked for antisymmetry before any symmetrization and tested by independent polynomial polarization.

## The instantaneous data

At each occupied cut keep the incident history, all canonical parent and Maxwell variables, the mass input and the reflected vacancy rule fixed. The added column $c$ has 42 complex entries in the real radial basis of the [moving calculation](response_flight.md). Its norm is fixed by the release. The rows below include the norm to make the dimension count in the full real space transparent.

Use the bilinears $c^\dagger Qc$ for real symmetric matrices $Q$. The [angular](../src/bhsm/systems/opposing_pair.py) and [pressure](../src/bhsm/systems/preparation_force.py) constraints simplify once the electric density is known. The Gauss contribution to the pressure, the field-only terms and the charge-dependent angular improvement are then fixed. Subtract them before reading the matter matrices. The free column energy is known if the total energy and all the other rows are known, because the potential, stress and constrained angular energies follow from those rows and the fixed parent.

| Information | Real rows |
|---|---:|
| Column norm | 1 |
| Odd electric density moments | 13 |
| Bare magnetic current moments | 25 |
| Angular matter moments | 7 |
| Directional matter loads at current potential | 4 |
| [Even local scalar exchange moments](response_projection.md) | 13 |
| Free column energy including the mass term | 1 |
| **Total** | **64** |

The transverse potential has 27 modes. Only the first 25 bare source matrices contribute here. In the [linked basis](circulation_moving.md), the diagonal spin density has degree at most 25 and the cross density after division by $\sqrt{y(1-y)}$ has degree at most 24. Reflection adds the diagonal density at $1-y$, canceling its highest power. The cross part is the difference of two reflected cross densities times $1-y$, also of degree at most 24. The last two Jacobi projections vanish. The four pressure loads include spatial derivatives beyond this current information. Their **magnetic variations** are multiplicative. All 108 such matrices are verified within $10^{-10}$ to lie in the span of the first 25 current matrices. Thus agreement also fixes the instantaneous transverse momentum derivative including stress. Charge contrast across the torus follows from the odd density moments.

## A pair of preparations that begin to separate

At the cut compare $c$ to its coefficient-wise complex conjugate $\bar c$ in this real basis. The spatial winding and angular basis stay fixed. This changes an internal phase relation and keeps time moving forward in both comparisons. It changes neither the particle's charge assignment nor the direction of the incoming rays. These are two Cauchy preparations. There is no assertion that a collision, the earlier history or a physical scalar profile can generate the conjugated one.

Every row above agrees exactly by symmetry. In particular the real instantaneous Hamiltonian $H$ also agrees. The two derivatives $-iHc$ and $-iH\bar c$ are negatives of each other's conjugates. The rates of frozen real bilinears therefore have opposite signs. When the probes depend explicitly on the material variables, their common explicit rate cancels in the difference.

For example, write $p,v$ for transverse potential and canonical rate coefficients, $q$ for the four strain coordinates, $d=s q$ for their scaled values, and $\Pi$ for the load vector. The reciprocal pressure terms give $\dot p=(I+\sum_i d_i W_i)v$. Write $F=\dot v$ for the full magnetic momentum equation, including the Gauss improvement, rotation and stress. The [material equation](../src/bhsm/systems/preparation_history.py) is $\ddot q=-\Omega^2 q-s\Pi-K^T m$ with $m$ the pressure sky moment. At the cut $F,\dot p,\ddot p,\ddot q$ and $\dot m$ agree. With $\Delta$ denoting original minus conjugate and $D_c$ the derivative in both real column components at fixed other variables,

$$
 \Delta\dot\Pi=2 D_c\Pi[-iHc],\qquad
 \Delta q'''=-s\,\Delta\dot\Pi,\qquad
 \Delta p'''=\left(I+\sum_i d_iW_i\right) 2D_c F[-iHc].
$$

The field and strain therefore start separating at cubic order in elapsed time, while the currents and pressure already differ to first order. The table uses optical time and Euclidean norms of the full coefficient vectors for the last two columns.

| Cut at 1158 | Hopf current rate difference | First load rate difference | $\|\Delta p'''\|$ | $\|\Delta q'''\|$ |
|---|---:|---:|---:|---:|
| Electron | 1.850434 | 57.226813 | 0.060976 | 3.636396 |
| Muon trial | 1.903040 | 57.414953 | 0.059152 | 3.627969 |
| Tau trial | 3.230221 | 61.168719 | 0.052665 | 3.221793 |

The derivative calculation uses a complex step in **real** polynomial coordinates. A separate test evaluates both preparations by real polarization, including common field motion. No new return is required.

## A sufficient local test

Let $Q_j$ be the bare current matrices in ascending Jacobi order. On a level set of the 64 readings, $H$ is fixed at the cut. Consequently the current rates are just the bilinears of $i[H,Q_j]$ there. Equivalently, in the derivative of a rate on the full space the contribution from changes in $H$ is a linear combination of the original measurement rows. Those terms can be eliminated by row operations.

For a fixed Hermitian matrix $Q$ the real derivative row is $2(\mathrm{Re}(Qc),\mathrm{Im}(Qc))$. Normalize each row by its Euclidean norm at the cut, after the eliminations above. The shared phase direction $ic$ is always invisible. The numerical ranks at all three cuts give the following local results, conditional on the finite matrices and rank estimates.

* The 64 instantaneous rows are independent. Their common level set has dimension $84-64=20$ near the cut by the implicit function theorem. Removing global phase leaves **19 distinct column directions within this model**.
* Adding just the first 19 bare spatial current rates (indices 0 through 18) raises the rank to 83. On a transverse phase slice the inverse function theorem gives local uniqueness. Nineteen is minimal for a regular differential inverse given these 64 starting rows.
* With all 25 bare current rates the rank remains 83. The conditioning improves. These are condition numbers of the normalized, eliminated derivative rows. They are not noise bounds for external measurements.

| Cut | Least singular value of original rows | Least with 19 rates | Condition with 19 rates | Condition with 25 rates, excluding phase |
|---|---:|---:|---:|---:|
| Electron | $2.08\times10^{-6}$ | $2.59\times10^{-8}$ | $1.08\times10^8$ | $2.65\times10^7$ |
| Muon trial | $1.06\times10^{-5}$ | $3.23\times10^{-7}$ | $8.66\times10^6$ | $3.70\times10^5$ |
| Tau trial | $8.78\times10^{-4}$ | $5.53\times10^{-6}$ | $5.96\times10^5$ | $2.50\times10^4$ |

The electron inverse in particular is sensitive to errors. These are floating-point rank checks without directed rounding. Equal readings and rates in the local neighborhood, **with the full parent state and incoming trace matched**, identify the charged column up to global phase. Deterministic evolution then gives the same future for the same inputs. The test cannot substitute for matching the parent, establish global uniqueness, or prove that any such recovery occurs. The [occupation ambiguity](response_occupation.md) concerns a larger class of states than the single released column here.
