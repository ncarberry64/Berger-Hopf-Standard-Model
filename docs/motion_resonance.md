# Can a moving charged state renew the differential without mixing?

[Motion study](BHSM_MOVING_LEVELS.md) · [Level exchange](BHSM_LEVEL_EXCHANGE.md) · [Calculation](../src/bhsm/systems/motion_resonance.py) · [Checks](../tests/test_systems_motion_resonance.py)

**A numerical moving candidate closes the retained equations at 16 oscillations per flight. Its closure fails when the angular resolution is increased.** Two further candidates close the higher-resolution equations at 20 and 22 oscillations. All three keep a charge excess, produce a nonzero mean spatial differential and retain both signs of free energy. Each beats above the angular cutoff of the model in which it works. The calculation gives no rule selecting one of them or guaranteeing a solution when the cutoff is removed.

These are separate boundary-value calculations. The saved trip 432 state supplies a sign split for comparison and an energy budget. No candidate replaces that trajectory. We use the fixed optical chart, winding five, radial order ten, one moving layer with inertia $1/48$, the saved angular inventories and transparent orbit means, zero diagonal ray means, both mass blocks, all 27 transverse Maxwell modes and four raw stress modes. The two charges obey the reflected-pair restriction.

## Where to look for motion

A periodic state need not have a stationary charged column. The [angular](cycle_source.md) and [shear](cycle_shear.md) solutions give a simple mechanism. Put the changes in the source at integer multiples of a frequency $n>2J$, where $J$ is the highest angular degree and $n>4$. Each such line drives the parent without forcing a mismatch at the cut. A constant source component still produces a mean differential. This is a sufficient **frequency restriction on prescribed sources**. We need to check whether the charged equation and boundary response can generate those sources together.

Work backward from the +6.5 component with a companion at $6.5-n$. In the free comparison let $p$ be the positive weight and choose time zero to make both amplitudes real. For any vertex $O$, define $O_0=pO_{++}+(1-p)O_{--}$ and $O_1=O_{+-}$. The oscillating Fourier coefficient of its expectation is $\sqrt{p(1-p)}O_1$.

For an initial estimate, count the common electromagnetic coupling $\lambda$, the metric coefficient $\gamma=\lambda/3$ and the mass term as first order in a bookkeeping expansion. Take regular field amplitudes, with the transverse potential and velocity of first order. No coefficient is adjusted in the subsequent nonlinear calculation. Form interaction matrices $U_0,U_1$ at the mean and first line with the common $\sqrt{p(1-p)}$ removed from the latter. Use these factors on the electric, magnetic, angular and strain vertices, respectively.

* The electric scalar matrix $V$ receives $2\lambda V_j/\mathrm{gauss}$ for $j=0,1$, elementwise in the scalar index.
* The potential vertex $M$ receives $-\lambda M_j/(\omega^2-j^2n^2)$. At a zero denominator use zero for the particular solution. The [Maxwell transition rule](recurrence_maxwell.md) makes the resonant numerator exactly zero. A free homogeneous potential at a Maxwell frequency has zero secular projection between the resonant charged levels, so choosing its amplitude cannot repair a first-order phase discrepancy.
* The angular vertices $S$ receive the **difference** of the two angular fields divided by $\sqrt{2Z}$, computed with source $2S_j$. Include the inventory in the mean. At a nonzero frequency the two active inverse matrices [defined here](cycle_source.md#what-the-transparent-direction-adds) add in this difference. At a partially allowed line use only the active equations and check the remaining rows separately.
* The four pressure vertices $T$ receive $-2\gamma D_{jn}^{-1}T_j$ with the stiffness below. Electromagnetic stress in the strain, angular field momentum and products of strain with potential enter at higher order. The off-block mass term has zero diagonal projection at this order.

On the two occupied levels the corrections to the respective frequencies are
$$
 \nu_+=(U_0)_{++}+(1-p)(U_1)_{+-},\qquad
 \nu_-=(U_0)_{--}+p(U_1)_{-+}.
$$
A regular locked branch through this free pair requires $\nu_+-\nu_-=0$ to first order because the two amplitudes must acquire the same common phase shift. The difference is affine in $p$. This is a necessary condition in that expansion. It does not exclude a finite-amplitude branch elsewhere.

At degree seven, frequency 14 already fails the [bare angular test](BHSM_LEVEL_EXCHANGE.md#check-whether-the-two-apparent-exits-survive-finer-resolution). At frequency 16 the difference is about $0.00358446-0.00446031p$. At the trip 432 positive fraction 0.849104, the electric, magnetic, contacting angular, transparent angular and pressure terms contribute approximately $+0.000582,-0.002063,+0.002966,+0.003319,-0.005007$. The total is $-0.000203$. Cancellation asks for $p=0.803634$ to first order. At frequency 18 the endpoint values are both positive, excluding such a root. At degree nine, frequencies 20 and 22 have first-order roots at 0.124676 and 0.078952. The frequency 24 comparison has none.

## Solve for the motion and field together

Use a real time-reversal section for the Fourier amplitudes. The archived coefficients under each solution’s `coefficients` entry use $k=-K,\ldots,K$ for the column and $k=0,\ldots,K$ for the transverse variables. Let $U$ be the orthogonal reference basis in `exchange_levels.Levels`. With optical time $t$,
$$
 c(t)=U\sum_k C_k e^{-i(\nu+kn)t},\qquad
 p_{\rm em}(t)=p_0+2\sum_{k>0}p_k\cos(knt),\qquad
 v_{\rm em}(t)=-2\sum_{k>0}v_k\sin(knt).
$$
The common phase $\nu$ is unknown. Its offset from 6.5 allows the whole column to rotate while all observables repeat. Real coefficients restrict the search. Intrinsic charge handedness or a choice of spin is not inferred from the time section.

At every iterate evaluate the **full** charge, angular momentum including the field term, and unsubtracted pressure on these data. Use the [mean formulas](organize_flow.md#what-the-environment-can-restore). For the remaining frequencies $s=kn>0$ let $B_s$ be the full angular coefficient divided by $\sqrt{2Z}$. Use $w_{1,s}=E M_s^{-1}E^TB_s$ and $w_{2,s}=-E N_s^{-1}E^TB_s$. When $s\le 2J$ we also require the excluded rows of $B_s-R_sM_s^{-1}E^TB_s$ to vanish. The second sky has no extra translating wave in the high-frequency calculation. The first sky includes the translating wave that matches the material velocity.

The physical strain is $d_s=-\gamma D_s^{-1}P_s$. At zero use the [four mean stiffnesses](recurrence_pressure.md). Above frequency four the two degree-zero entries equal $44/5-s^2$ and the degree-two entries equal
$$
 244/5-s^2-\frac{32}{21(4-s^2)}-\frac{64}{21(16-s^2)} .
$$
These follow by eliminating the transmitted diagonal and reflected shear ray moments. Take no free diagonal translating wave. On the shear part choose the translating wave that makes the outgoing transported intensity zero, as required by the zero incident mismatch.

Write $D_k$ for the Fourier coefficient of the **interaction** Hamiltonian applied to the column after stripping its common phase, in free coordinates. Write $F_k,-iG_k$ for the coefficients of $\dot v_{\rm em}+\omega^2 p_{\rm em}$ and $\dot p_{\rm em}-v_{\rm em}$, respectively, with convention $e^{-iknt}$. Then
$$
 (H_f-6.5-kn) C_k=(\nu-6.5)C_k-D_k,\qquad
 (\omega^2-k^2n^2)p_k=F_k-knG_k,\qquad v_k=knp_k-G_k .
$$
These equations include the changes to the magnetic drive and the speed due to strain. A zero denominator leaves its amplitude unknown and requires the right side to vanish. At frequency 16 the resonant column entries are $-25.5,-9.5,+6.5,+22.5$. The Maxwell entries have frequencies 16, 32 and 48. The solver varies all seven real amplitudes and the common frequency, imposing the seven residuals and $\sum_k\|C_k\|^2=1$. At frequencies 20 and 22 the same rule automatically gives smaller systems. Nonresonant terms are updated by division. The solver uses eight inner iterations and checks the result with twelve. Numerical variable scale factors $10^{-3}$ for $\nu-6.5$ and $10^{-4}$ for the resonant potentials leave the equations unchanged.

## Check the nonlinear feedback

The main solves retain $K=4$ with $8K+1$ phase points. The pressure has harmonic order at most $4K$, the angular source at most $3K$. After reconstructing the parent, the highest product in the charged equation is strain times scalar density times column, of order at most $7K$. Thus the grid resolves the projected equations without aliasing into retained modes. A fresh $14K+1$ grid checks even the omitted harmonics. For each component we sum the absolute values of the residual Fourier coefficients. This bounds its absolute residual at every phase up to floating-point error. For charge we subtract the sum of the nonconstant coefficient magnitudes from the mean contrast.

| Angular degree | Oscillations per flight | Common phase rate | Mean positive weight | Charge contrast above | Leading mean geometric term | Live energy |
|---:|---:|---:|---:|---:|---:|---:|
| 7 | 16 | 6.503150 | 79.5622% | 0.8022 | −0.00012896 | 6.488218 |
| 9 | 20 | 6.497103 | 12.5074% | 0.2500 | +0.00000894 | −21.974991 |
| 9 | 22 | 6.494327 | 7.9222% | 0.1182 | +0.00003273 | −27.494985 |

The geometric term is the first component of $(L_1-L_2)\bar J/(\sqrt{2Z}\sqrt Z)$ after removal of the inventory term. The norm, charged and Maxwell residuals and the reconstructed parent force errors are all below $10^{-10}$ in these computations. The checks [evaluate the original stress vertices](../tests/test_systems_motion_resonance.py) independently on selected phases. At frequency 16 the first resonant potential coefficient is about $1.6952\times10^{-7}$. Omitting that coefficient while keeping the rest of the solution produces an equation error above $10^{-5}$.

The live energy is a time average of the [combined energy](preparation_dynamics.md), with the full pressure used throughout. At the mean include the static angular contribution of $\bar J$ and the credit $-\gamma \bar P^T D_0^{-1}\bar P/2$. For each positive frequency count both conjugates in the kinetic and potential terms, including layer motion and the tensor-pressure interaction. To reconstruct a sky driven by field $w_s$ and symbol coefficients $P_m$, use $h_m=-mP_m w_s/(s+m)$, then add the translating coefficient $h_{-s}$ fixing the cut. The contacting angular trace is $Uv_s$ for the intensity $h$ itself. The shear trace of $h+K^Ta$ is zero. Include the energy of each translating coefficient in the cut Gram norm even when it cannot enter a retained force. For the frequency-16 solution the bare, stationary parent and oscillatory terms are 6.460097, 0.027929 and 0.000192. Reaching this particular state from trip 432 would require shedding another 2.828313 units of live energy and moving about 5.35 percentage points of weight out of the positive free spectrum. These are requirements for the chosen wave content. Additional invisible waves could store energy.

## The angular cutoff matters

At frequency 16, lowering $K$ from four to three or increasing radial order from ten to twelve changes the reported positive weight, phase rate, live energy and contrast bound by less than $10^{-7}$. Increasing the angular degree gives a different answer. Solve the coupled equations again with the active rows only, then evaluate every missing angular equation. At degree eight the last source component misses its required value by $-3.244\times10^{-4}$ in raw $J$ units. At degree nine the two residuals are $(-3.244,2.894)\times10^{-4}$. This discrepancy **survives the electromagnetic, material and pressure corrections** in this search. The projected solutions fail the full return test. Other branches have not been excluded.

The two degree-nine candidates move most weight to the negative free spectrum, have much lower live energies and reverse the leading mean geometric contribution relative to the degree-seven example. The sign of a free energy and the sign of the charge contrast have distinct meanings. The solutions use chosen frequencies and symmetry, with no derivation of which motion the release selects. Temporal accuracy does not demonstrate a continuum branch, dynamical attraction or a physical particle.
