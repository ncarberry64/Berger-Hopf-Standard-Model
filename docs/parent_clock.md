# Does the parent supply the clock used by the charged field?

[Moving parent study](BHSM_MOTION.md) · [Mean dynamics](parent_dynamics.md) · [Calculation](../src/bhsm/systems/parent_clock.py) · [Tests](../tests/test_systems_parent_clock.py)

**A change in the overall expansion speed cannot balance the retained local constraint.** On the round cap, the material response varies from pole to median. Changing only the radius gives the same expansion rate everywhere on the slice. One combination of the local equations measures the mismatch while ignoring both that common rate and any energy confined to the median.

Even granting the [archived one-scale calculation](BHSM_AETHER_POST_CUT_SELF_SIMILAR_PERSISTENCE_V15_47.md) its initial shear balance, the same spatial distribution of shear cannot maintain this equation at a second radius. A full solution needs a changing stress or velocity profile, a change of geometry, or other bulk response. Neither an averaged parent equation nor the separate closed four-dimensional Einstein calculation enforces these local conditions.

## What the older moving solution supplies

The [v15.86 samples](../artifacts/BHSM_aether_one_cycle_joint_residues_v15_86.json) include the reset slice, four controlled **nonround** child slices and an extension holding the last coefficients constant to a [linearized event](BHSM_AETHER_ACTUAL_DIRAC_EVENT_PENCIL_V15_79.md). The last controlled coordinate time is 0.10602. The endpoint at 0.1060372 is extrapolated. The monotone interpolation of $\log R_4$ reproduces the [v15.89 scale](BHSM_AETHER_CYCLE_SCALE_RENORMALIZATION_V15_89.md) of $1.0208277935\,\ell_\kappa$.

The sampled radius changes from $1.0116354$ to $1.0310930$ in those units, a factor of **1.01923**. At fixed scalar amplitude the first [charged field matches](BHSM_PASSAGE.md) require factors from **2.06570 to 40.75719** from their respective launches. None fits inside that interpolated fractional excursion. This is a scale comparison only. The archived branch has zero fermion mass and a nonzero vertex. Its coordinate time, reset and matching scale do not specify a proper-time history for the massive preparation. The samples impose no bound on unobserved motion or on another branch.

## A local equation that removes the median

Use the [retained local action](../src/bhsm/interface/aether_n3_exact_full_local_action_jet_v17_60.py) with 12 modes and the [material response](../theory/ae3_reciprocal_join_localization_enclosure.md) on the active identity branch. Write $r=2R_4$ in $\ell_\kappa$ units. Assume
$$
 f=\chi,\quad C=r,\quad A=r\cos\chi,\quad B=r\sin\chi,\quad
 0\le\chi\le\pi/4,\quad N=1,\quad \beta=0,\quad H=\dot r/r.
$$
Start with pure scale velocity. Set $s=\sin\chi$, $c=\cos\chi$, $P=s^3c^3$, $\theta=4\chi$ and
$$
 \Lambda=1-(\pi-\theta+\sin\theta)^2/\pi^2,\qquad
 V_o=(2\pi^2)^2,\qquad I=r^7(1+343/r^6)\int P\Lambda\,d\chi .
$$
The spatial material constraint fixes $\sigma$ independently of the lapse at fixed spatial data. Its multiplier gives no extra lapse force on this constraint. The [median](parent_enclosure.md) is fixed by reflection. Its normal speed vanishes even while its quotient grows.

For $\delta\log N=p$, the raw spatial gravity integrand after dividing out $r^5$ is
$$
 (6sc-15P)p+3s^2c^2(c^2-s^2)p'.
$$
The endpoint term vanishes at both ends and integration by parts leaves $21Pp$. Vary the DeWitt kinetic term, the local $\eta$ energy and the single inverse-inertia term $-1/(8V_o^2 I)$ in the normalized cap action. The resulting lapse variation per unit coordinate time is
$$
 \delta L=r^7\int Pp\left[\frac{21}{r^2}+21H^2-\frac{15\,5^{1/3}}8-D(r)\Lambda\right]d\chi
 -E_\Sigma p(\pi/4),
$$
$$
 F(r)=\frac{7}{2r^2}+\frac{2401}{8r^8},\qquad
 D(r)=F(r)+\frac{1+343/r^6}{8V_o^2 I^2}.
$$
The inertia integrand contains $N^{-1}$, so its contribution has the same sign as the local energy. The historical [vacuum trace](BHSM_AETHER_M4_STANDARD_MODEL_ZETA_BACKREACTION_V15_51.md) is an example of $E_\Sigma$. Any other source whose lapse variation depends only on the lapse value there enters the same way. This does not assign an arbitrary sheet of stress to the smooth material join. A distributed field requires its own variation.

The distinction matters for the [AE3.1 intrinsic lepton and scalar action](../theory/ae31_c2_intrinsic_m4_lepton_action.md). When its induced clock is $N(\pi/4)\,dt$, the direct metric variation samples that same lapse. Its spatial trace does work through $\delta\log R_4=(\delta\log A+\delta\log B)/2$ at $A=B$. A gauge field extending through the cap can contribute in the interior even when its current is intrinsic. A coupled solution must vary that field throughout the cap and vary the attachment once. On the smooth AE3 split the opposing normal terms cancel. Any separate trace action must enter the matching variation explicitly, with the fluxes on the two sides included.

Choose the admissible combination
$$
 p(\chi)=\frac{5\cos\theta+32\cos2\theta+27\cos3\theta}{64}.
$$
Then
$$
 p(\pi/4)=0,\quad \int Pp\,d\chi=0,\quad
 B_p=\int P\Lambda p\,d\chi=\frac{675392}{31216185\pi^2}>0,\quad
 \frac{B_p}{\int P\Lambda\,d\chi}=\frac{52765}{726726}.
$$
The calculation evaluates these moments by expanding $P\,d\chi=(3\sin(\theta/2)-\sin(3\theta/2))d\theta/128$. For each half-integer $m$ the integral of $\sin m\theta$ is $1/m$ on $[0,\pi]$. Its localized integral times $\pi^2$ is
$$
 \frac2{m^3}-\frac1{(m-1)^2}+\frac1{(m+1)^2}
 -\frac14\left(\frac2m-\frac1{m-2}-\frac1{m+2}\right).
$$
Consequently **$\delta L=-r^7 D(r)B_p<0$ at every positive radius**, irrespective of the expansion speed or a stop. On two identical reflected halves the bulk variations add. One common odd-sector inertia instead of separate cap inertias changes the positive coefficient of the inverse-inertia term. The local $F$ obstruction alone suffices.

## Can the archived shear maintain this balance?

The [reconstructed slice](BHSM_AETHER_POST_CUT_CHILD_CAP_RECONSTRUCTION_V15_46.md) carries a trace-free velocity $T$. Its additional term in the square bracket is $-\|T\|^2/2$. Grant any profile with $\|T\|^2=r^{-14}h(\chi)$ as a test of extending the archived mean scaling to the local equation. The necessary condition becomes
$$
 -\tfrac12\int Pp\,h\,d\chi
 = B_p\left[\tfrac72r^{12}+\tfrac{2401}{8}r^6+
 \frac{1}{8V_o^2(\int P\Lambda\,d\chi)^2(1+343/r^6)}\right].
$$
The left side is fixed and the right side strictly increases. Even if the profile balances this row at $r_i$, at $r=q r_i$ with $q>1$ the remaining deficit in the normalized variation is at least
$$
 r^7 B_p F(r)(1-q^{-6}).
$$
Indeed $q^{-14} F(r_i)\le q^{-6}F(r)$ and $r^{14}(D-F)$ increases. At all four first matches **over 98.7%** of the local $\eta$ moment would still need compensation. This tests a frozen shape only. A mean squared shear law alone does not determine its projection on $p$. Allowing shear to change the metric and readjust its profile is part of the open evolution.

## How much distributed response is needed?

Return to the pure scale continuum case. Write the missing lapse variation as $-\int p\,d\widehat E$ per cap. Its required moment is $-r^7D B_p$. A homogeneous correction proportional to $P$ or a contribution solely at the median supplies zero. For nonnegative added bulk energy, $p\ge-3/4$ gives
$$
 \widehat E_{\rm extra}\ge \frac43 r^7D B_p\ge
 \frac43 B_p \left(\tfrac72r^5+\tfrac{2401}{8r}\right).
$$
To check the bound, put $x=\cos\theta$. Then $16p=(x+1)(27x^2-11x-8)$. For $x\le0$, $16p+12\ge4-8x$. For $x\ge0$ it equals $(x-1/3)^2(27x+34)+2x/3+2/9$. Some positive response must reach the interior where $p<0$.

The last expression gives the following lower bounds, rounded for display. They use the orbit-volume-normalized action per half and omit the small positive inertia term.

| Preparation | Launch | Field match | Electron products | Muon products |
|---|---:|---:|---:|---:|
| Tau, $R_i/\ell_\kappa=1$ | 0.766 | 12.526 | 59.415 | 61.041 |
| Tau, $R_i/\ell_\kappa=0.1$ | 4.386 | 1.570 | 1.551 | 1.543 |
| Muon, $R_i/\ell_\kappa=1$ | 0.766 | 10,596,340 | 75,750,946 | — |
| Muon, $R_i/\ell_\kappa=0.1$ | 4.386 | 368.283 | 757.603 | — |

Restoring the orbit integral multiplies each number by $V_o$. Count both halves for a reflected bulk and the intrinsic trace only once. The retained code attaches $-N_\partial C_{\rm SM}/R_4$ directly in its normalized convention. Rescaling the action rescales all its terms. The figures are targets for extra distributed stress energy. They introduce no additional work term in the charged particle budget. Comparing with the particle requires a common normalization and a derived spatial distribution. Signed redistributions and changes to the geometry need their own moment test.

## Would a varying lapse remove the obstruction?

Keep zero shift and pure scale velocity with $H\ne0$. Let $n=\log N$ be any of the retained twelve-mode expansions, with the common time gauge fixed. With no other radial momentum, the shift variation is
$$
 \delta_\beta L=6Hr^7\int e^{-n}(P\,\delta\beta)'\,d\chi .
$$
The shift space contains $\delta\beta=n'$. Integrating by parts forces $\int P e^{-n}(n')^2d\chi=0$. Hence the lapse is constant. This argument applies to moving slices. It leaves an isolated static slice with free lapse open.

### Check on the retained 96-point rule

The exact Gauss–Legendre rule $Q$ can also be tested without assuming discrete integration by parts. For $\delta\beta=\sin\theta\,w(x)$, $x=\cos\theta$, the shift row requires
$$
 Q(Pe^{-n}Lw)=0,\qquad Lw=(6+10x)w-4(1-x^2)w_x.
$$
For $w=(3x^2+x-2)/32$, $Lw=p$. Thus the entire $H^2$ lapse term drops out exactly at any moving solution. More generally $L$ maps degrees $0,\ldots,11$ onto all degree-at-most-12 polynomials with zero continuum $P$ mean. Its leading factor on degree $j$ is $10+4j$ and its integral vanishes by the endpoint identity.

The following bounds make the small quadrature error independent of the unknown speed.

1. Map $\theta=\pi(1+z)/2$ and use the Bernstein ellipse of radius 4 in $z$. There $|\Im\theta|<3$ and $|\theta|<5$. The functions $P\cos k\theta$ through $k=24$, $P\Lambda p$ and the unsimplified spatial integrand above are bounded by $e^{90}$ using $|\sin u|,|\cos u|\le e^{|\Im u|}$. The degree-191 Chebyshev tail is at most $2e^{90}4^{-192}/(1-1/4)$ by the Laurent coefficient bound on the ellipse. Since the positive rule integrates polynomials through degree 191, multiplying by twice the interval length $\pi/4$ gives errors below $10^{-70}$.
2. Write $n=a u$ with $a\ge0$ and $u$ a cosine series with coefficient norm one. Put $v=u-24\int Pu\,d\chi$. The shift rows require $Q(Pv e^{-a v})=0$. The cosine coefficient absolute sum of $v$ is below 8. Thus $|Q(Pv)|<8\cdot10^{-70}$ and $Q(Pv^2)>10^{-7}$. For the latter, $\int_0^\pi (u-b)^2d\theta=\pi/2+\pi b^2$ for every constant $b$. Removing $[0,0.05]$ costs at most $0.05(24+2b^2)$. On the rest $P\,d\chi\ge(0.024)^3 d\theta/32$. The quadrature error in this square is below $64\cdot10^{-70}$.
3. The tilted moment strictly decreases in $a$ with derivative $-Q(Pv^2e^{-a v})$. Its magnitude exceeds $10^{-8}$ up to $a=10^{-60}$. Any root therefore has $a<10^{-60}$. This gives $|N-1|,|N^{-1}-1|,|N'|<10^{-56}$ since $\sup|u'|\le4\sqrt{650}$.
4. In the raw spatial term replace $p$ by $Np$. Its quadrature has magnitude below $10^{-52}$ using $|p|\le1$ and $|p'|\le12$. The cosmological moment $Q(PNp)$ is below $10^{-55}$ in absolute value. Both $Q(P\Lambda Np)$ and $Q(P\Lambda p/N)$ exceed $0.002$. For $0<r\le100$, covering all the saved comparisons, the local term alone exceeds $0.007/r^2$ in magnitude after division by $r^7$. It dominates both errors and the inertia term reinforces it.

This is an estimate for the mathematical quadrature rule. The [floating point tests](../tests/test_systems_parent_clock.py) separately check the lapse and shift derivatives against the archived full action. Nonzero bulk momentum, nonzero shift, a changing metric shape or other lapse couplings alter the equations. Those are the places to seek a physical clock.
