# Mixed response and the positive population test

[Physical result](BHSM_THREE_MODE.md) · [Interaction code](../src/bhsm/systems/triad.py) · [Ray equations](triad_optical.md) · [Stability](triad_stability.md) · [Intensity code](../scripts/bhsm_triad_light.py) · [Bounds](../scripts/bhsm_triad_analysis.py)

## Response of one spatial harmonic

Use one-based labels $1,2,3$ for the poles near $m=(1,-3,-1)$, in that order. The stability implementation indexes arrays from zero. Time dependence is $e^{-izt}$, so $\lambda_j=-iz_j$ has positive real part $\sigma_j$. Each linear column $w_j$ has its largest charged coefficient normalized to one. A negative label denotes the conjugate spatial field and frequency $-\bar z_j$. The driver checks the three poles in one common response, the linear constraints and dipole. The older pure-mode comparison uses each separate dominant charged coefficient.

The six sums $i+j$ drive the second spatial harmonic. The three self-products and three independent cross beats $\bar i+j$ drive the spatial mean. Cross beats have nonzero real frequency. The other terms follow by conjugation. The same metric and matter equations determine all twelve responses, with the [optical advection](triad_optical.md) evaluated at each actual composite frequency. The scale, lapse, shift, both shear families, Maxwell variables and signed pair participate in the solves. Each quadratic solution feeds the cubic response along with the direct third variation. No change was made to the saved 1432-trip histories.

There are eighteen products $P_p=A_i A_j\bar A_k$ with $i\le j$ that return to the first spatial harmonic. The ordered decompositions of each product account for multiplicities. Store the rows as $(-k,i,j)$. The forced solution at $Z_p=z_i+z_j-\bar z_k$ satisfies $(Z_p G-H)x_p=f_p$. Coefficients for the amplitude equations $\dot A=\lambda A+F(A)$, $F_j=\sum_p v_{jp}P_p$, use three conventions.

- For charged or shear readings, let $L$ be the least-squares left inverse of the corresponding three linear columns, using the physical scale for shear. The rate is $v_{jp}=-i(Z_p-z_j)(Lx_p)_j$ with $x_p$ restricted to the same variables. The difference follows by differentiating the measured amplitude and subtracting its linear evolution.
- For the pole projection use $-i w_j^T f_p(z_j)/(w_j^T G w_j)$ in the symmetric pencil. Only the last optical inverse in the drive is evaluated at the receiving frequency. For a brightness source $S$ and orbital harmonic $l$, the replacement of $B=S/(Z_p-l)$ is $B+(Z_p-z_j)B/(z_j-l)$. The parent histories of the beat and the matter response retain their own frequencies. The transpose is bilinear.
- All three conventions are local. A cubic change of variables changes higher-order predictions when the equations are truncated again. Only a small transformation with controlled remainder could make a finite-amplitude conclusion insensitive to that choice.

The carrier-frame average retains twelve entries out of 54. Nine give self and cross changes. The other three depend on $2\arg A_3-\arg A_1-\arg A_2$. Its linear rate is about $0.000510$ at order 24. See [the turning and locking tests](triad_stability.md). Direct unaveraged integrations retain every entry in the original carrier frames. At the refined section, start with phases $(\delta,-\delta,0)$ for $\delta=0,\pi/4$ and repeat with amplitude factors $(1.01,0.99,1.01)$. Integrate three slow periods with DOP853 in rotating coordinates, maximum step 0.6, at relative tolerances $2\times10^{-9}$ and $2\times10^{-10}$. Report 2048 sampling intervals per nominal period. End differences at a common time include phase slip.

## Do the same amplitudes describe the same motion?

At order 24 compare two observable choices $X,Y$ by evaluating the cubic correction
$
A^Y_l-A^X_l=\sum_p \frac{v^Y_{lp}-v^X_{lp}}{\lambda_i+\lambda_j+\bar\lambda_k-\lambda_l}P_p(A^X)+O(\|A^X\|^5).
$
The denominators are nonzero. For a fixed-phase root set the first phase to minus the combination phase and the others to zero. For the running section set all three to zero. These are sample orientations, not extrema.

| Starting state | Other reading | Magnitude of correction divided by leading amplitude, in frequency order |
|---|---|---|
| Charged running section | Shear | 5.925, 4.373, 1.016 |
| Pole locked root | Charged | 0.679, 14.161, 0.404 |
| Shear locked root | Charged | 0.689, 126.381, 0.326 |

Large fractional changes of the tiny near $-3$ component need not imply a large change of the whole field. The [comparison](../tests/test_systems_triad.py) also finds substantial corrections to the dominant component. These expansions have lost their ability to identify a common motion reliably at the formal balances.

## A local test for any mixture

Let $U_{ij}=A_iA_j$ for $i\le j$. Form a six by six matrix by adding $v_{lp}$ to the entry with row the sorted pair $(l,k)$ and column $(i,j)$ for each product. Denote the Hermitian part by $M$. The diagonal matrix $D$ has entries $\sigma_i$ on repeated pairs and $\sigma_i+\sigma_j$ on distinct pairs. Then

$$
\frac{1}{2}\frac{d}{dt}\|A\|^2
=\sum_j\sigma_j|A_j|^2+U^\dagger M U,\qquad
U^\dagger D U=\|A\|^2\sum_j\sigma_j|A_j|^2 .
$$

Thus for $\mu=\lambda_{\min}(M,D)<0$ every nonzero state inside radius $1/\sqrt{-\mu}$ moves outward in this norm. The cutoff 24 radii are 0.000228, 0.000406 and 0.0000367 for pole, charged and shear readings respectively. The norm is not the signed canonical energy. The bound on the specific running branch below reaches much further.

## Optical obstruction independent of temporal phase

Fix the plane coordinates $p,q$ of an optical ray and its orbit angle $\tau$. Rotate the ray and position together in the first spatial azimuth $\alpha$. Write $b_i$, $b_{-i,j}$ and $b_{i,j}$ for the first-order, mean and second-harmonic brightness responses divided by the positive background $I_0$. Each second-order coefficient includes the induced metric solution exactly once. The even part of the response through third order is

$$
\frac{I(\alpha)+I(\alpha+\pi)}{2 I_0}
=1+\sum_i b_{-i,i}|A_i|^2
 +2\Re\sum_{i<j} b_{-i,j}\bar A_i A_j
 +2\Re\left(e^{2i\alpha}\sum_{i\le j} b_{i,j} A_i A_j\right)
 +O(\|A\|^4).
$$

Every product of three spatial labels $\pm1$ has odd sum. The paired observable therefore removes both the first and third harmonic, including any cubic change in the first. Positive intensity on the surface requires a nonnegative pair average for every $\alpha$. Negative signed charge is allowed and is distinct from negative optical intensity.

Set $a=|A_1|$ and take $|A_i|\le r_i a$ for $r=(1,0.018,0.27)$. Choose $\alpha$ so that $\alpha+\arg A_1=\psi$ at that instant. Keep the sign of $b_{-1,1}$ and of $2\Re(e^{2i\psi} b_{1,1})$. Bound every other mean diagonal by its positive part times $r_i^2$, and every other pair by twice its absolute coefficient times $r_i r_j$. This gives an upper bound $1+\gamma a^2$ through cubic order. This azimuth is a location for testing positivity, never a requirement on the temporal phase.

At cutoff 24 the [witness](../artifacts/systems/triad_light_24.json) has $(p,q,\tau)=(-0.97160072,0.99925986,2.43171354)$ and $\psi=7\pi/16$. The mean coefficient is $-189.19235$, the second harmonic is $89.20750+39.68360i$ and the allowance for all other quadratic terms is $+0.12955$. Thus $\gamma=-384.26928$. One ray pair suffices. A separate test retaining the linear term and discarding all higher than quadratic gives $1-11.40372a-384.26928a^2$ as an upper bound at one of those locations. Its sharper limit 0.03829 does not include third order. The code also checks independent amplitude intervals enlarged by 1% from the sampled slow-cycle extrema. This sampling does not certify continuous containment.

## Growth with every fast interaction retained

Use the original unaveraged **charged** amplitude equations. Write $W_p=r_i r_j r_k$ and $g_l=\sum_p|v_{lp}|W_p$. Then $|F_l|\le g_l a^3$. Separate terms in component one according to whether $m_i+m_j-m_k=m_1$. Let $S$ be the sum of $|v_{1p}| W_p$ for those slow terms. For the others form

$$
h_p=\frac{v_{1p}}{\lambda_i+\lambda_j+\bar\lambda_k-\lambda_1},
\quad H(A)=\sum_{\mathrm{fast}}h_p P_p,
\quad B=A_1-H(A).
$$

The derivative identity $\dot B=\lambda_1 B+F_{1,\mathrm{slow}}-D H(A)[F(A)]$ is exact for the cubic system. Keep the fifth-degree residual of this operation. Set

$$
K=\sum_{\mathrm{fast}}|h_p|W_p,\qquad
D_*=\sum_{\mathrm{fast}} |h_p|W_p
\left(\frac{g_i}{r_i}+\frac{g_j}{r_j}+\frac{g_k}{r_k}\right).
$$

The correction satisfies $|H|\le K a^3$ and the residual is bounded by $D_*a^5$. For $0<Ka^2<1$,

$$
\frac{d}{dt}\log |B|\ge
\sigma_1-\frac{S a^2+D_*a^4}{1-Ka^2}.
$$

At cutoff 24, $(S,K,D_*)=(0.06656613,0.03424855,1.30726832)$. This lower bound decreases with $a$ and remains positive up to the optical limit. If the mixture stays in the stated proportions forever and the truncated brightness remains nonnegative, $|B|$ must grow exponentially while bounded. Hence there is no such nonzero forward motion in this region. This conditional exclusion holds for arbitrary phases, including wandering or reversing phase. Separately the direct triangle inequality on $\dot A_1$ using signed diagonal rates and magnitudes for all other terms gives the growth floor for the stricter quadratic-only test.

The derivative identity retains the fifth-degree term generated by differentiation. It provides no estimate of the unknown physical fifth-order forces. Fourth-order intensity, higher-order dynamics, substantial excursions outside the specified ratios and other active modes can alter the conclusion. An exact finite-amplitude transport calculation could maintain positivity while producing different forces.

## Numerical scope

| First cutoff | Quadratic fields, matter, plane, half-orbit orders | Largest longitudinal residual | Largest omitted quadratic row | Largest cubic dipole residual |
|---:|---|---:|---:|---:|
| 16 | 24, 30, 50, 72 | 0.0169 | $5.62\times10^{-5}$ | 0.137 |
| 20 | 28, 34, 58, 88 | 0.00110 | $5.81\times10^{-5}$ | 0.0120 |
| 24 | 30, 38, 62, 104 | $5.04\times10^{-6}$ | $4.56\times10^{-5}$ | 0.000120 |

Absolute residuals refer to unscaled polynomial coefficients at unit amplitude. The largest cubic dipole failure is the self term near $-3$ at each cutoff. At 24 the largest retained cubic equation residual is $1.91\times10^{-8}$ and the separate Maxwell check reaches $3.14\times10^{-6}$. The older $5\times10^{-8}$ threshold is not met across all checks. The near $-3$ self growth correction in the original dominant charged coordinate changes from −601.66 to −473.08 to −504.01. Numerical agreement of the signs of the bounds across these cutoffs supplies evidence only for the discretized tests. No certified continuum error interval has been obtained.
