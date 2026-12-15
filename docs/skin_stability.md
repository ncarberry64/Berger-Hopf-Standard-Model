# What a moving surface must change to stay enclosed

[Calculation](../src/bhsm/systems/skin_stability.py) · [Independent checks](../tests/test_systems_skin_stability.py) · [Saved cap](../artifacts/BHSM_aether_post_cut_child_cap_reconstruction_v15_46.json) · [Saved radial scan](../artifacts/BHSM_aether_post_cut_self_similar_persistence_v15_47.json)

**Keeping the same shape and changing its size cannot give a breathing orbit in the archived cap equation.** Moreover, the local constraint already requires a redistribution of stress as soon as the cap moves. This supplies a quantitative test for a proposed mechanism involving flow around and through the surface. The calculation concerns a regular seven-dimensional child cap. Its radius is distinct from the local three-dimensional electron radius.

## Which earlier minimum survives?

The [v15.34 localized rotor](BHSM_AETHER_COMPLETE_CHILD_LOCALIZED_FIBER_V15_34.md) obstructs collapse when its inertia tends to zero. The [positive curvature near the reduced minimum](BHSM_AETHER_REDUCED_CHILD_PERSISTENCE_V15_35.md) belongs to an independent wall translation. The later [v15.40 material-response law](BHSM_AETHER_ETA_SIGMA_RESPONSE_CONSTRAINT_V15_40.md) constrains that wall to the normalized material profile. Holding the profile fixed forces its wall variation to vanish. Thus the old minimum at $x\simeq-4.78752$ cannot select the physical bubble size in this later system. The [odd standing state](BHSM_AETHER_FR_ZERO_CURRENT_CHILD_V15_37.md) can still carry $\langle J^2\rangle=1/4$ with zero mean current.

## Use the saved cap without reconstructing it

On the [v15.46 cap](BHSM_AETHER_POST_CUT_CHILD_CAP_RECONSTRUCTION_V15_46.md) let $t=\sqrt[3]5$, $R_*^2=7/t$, $y=(R_*/R)^2$, and $H=\dot R/R$. The round material map is $f=\chi$ on $[0,\pi/4]$. Let $u=2\chi$, $p=(2u-\sin 2u)/\pi$. Then $\sigma=(p-1)/2$, $\Lambda=2p-p^2$, and the normalized volume weight is $(3/2)\sin^3u\,du$. Integration gives

$$
 V=\pi^4/6,\quad A=\langle\Lambda\rangle=\frac{11264}{1575\pi^2},\qquad
 \langle\Lambda^2\rangle=-4A+\frac{7223902208}{21223125\pi^4}.
$$

Here $V R^7$ is the full cap volume. The moments follow by expanding the powers of $p$ and integrating $u^j e^{imu}$ by parts, with only odd $m$ from $\sin^3u$ times powers of $\sin 2u$. Independent quadrature checks both moments.

The localized inertia is $I=V R^7 A(1+5y^3)$. With $J^2=1/4$ the combined material and rotor density is $(t/8)\Lambda F(y)$ where

$$
 F(y)=4y+5y^4+\frac{b y^7}{1+5y^3},\qquad b=\frac{25}{7^7(VA)^2}.
$$

Let $d$ denote the averaged squared shear contribution at the initial radius in the same units, $d=4\langle T_{ij}T^{ij}\rangle_*/t$. The [v15.47 average](BHSM_AETHER_POST_CUT_SELF_SIMILAR_PERSISTENCE_V15_47.md) becomes

$$
 \frac{168}{t}H^2=g(y)=15-24y+A F(y)+d y^7,\qquad
 d=\frac{168}{t}H_*^2+9-AF(1).
$$

This recovers the shear coefficient directly from the saved trace and constraint. Rational interval arithmetic bounds the continuum equation conditional on the printed trace rate within half a last digit. This is **not** a bound on errors of the original reconstruction.

## Test every positive radius

For $v=y^7/(1+c y^3)$ and $c\ge0$,

$$
 v''=y^5\frac{42+36cy^3+12c^2 y^6}{(1+cy^3)^3}>0 .
$$

Consequently $g$ is strictly convex for any nonnegative $b,d$. The allowed region is $g\ge0$. Two roots would enclose a **forbidden** interval, never the interior of a periodic orbit. A double root has $g''>0$, so nearby moving branches approach or depart from it exponentially, with no restoring oscillation. This proof extends to a positive constant, an arbitrary linear term, positive $y^4$ and nonnegative shear and rotor terms of the displayed types. New shape dynamics need not have these powers.

The threshold for a double root satisfies $7g-yg'=0$ independently of $d$. The first crossing near $y=0.881056$ gives $d=(24y-15-AF)/y^7>0$. At this $d$ strict convexity makes the tangent point the unique minimum. Increasing $d$ raises $g$ at every positive $y$. Lowering it leaves two roots for $d\ge0$. The [code](../src/bhsm/systems/skin_stability.py) checks the signs at both ends of short rational brackets for this crossing and the saved stationary point of $g$.

| Quantity | Conditional result |
|---|---:|
| Saved squared shear coefficient | 4.359113 |
| Tangency coefficient | 3.417431 |
| Relative decrease needed for tangency | 21.6026% |
| Minimum $H^2$ over every positive radius | 0.003565806 to 0.003565811 |

Changing the shear alone would also require new initial data. The percentage is a sensitivity test. On the saved contracting branch even the formal time to zero size is bounded above by $1/(4|H_*|)<1.807$ in these units. Indeed $g/y^4$ is increasing for $y\ge1$ since $3(24-4A)y-60>0$ and the remaining nonconstant terms increase. Thus $|H|\ge |H_*|y^2$ and $\dot y\ge2|H_*|y^3$. The following local test prevents interpreting this extrapolation as a physical collapse time.

## Work backward from the stresses required at each latitude

Test the stronger hypothesis that the shape of the trace-free shear stays fixed with its squared norm scaling as $y^7$ pointwise. Keep the round cap, uniform trace and material profile. Subtract the mean Hamiltonian constraint from the local one. At the initial slice the scaled shear variation must be $-(\Lambda-A)F(1)$. The residual on the right side of $21H^2$ at any later radius is therefore

$$
 \delta(\chi,y)=\frac{t}{8}(\Lambda-A)[F(y)-F(1)y^7].
$$

Since $F/y^7=4/y^6+5/y^3+b/(1+5y^3)$ decreases strictly, **only the initial radius** permits that fixed shear pattern. Any spatially uniform correction leaves this mismatch untouched. For contraction, the required additional contribution $-\delta$ increases toward the material boundary and decreases toward the pole relative to its mean. Its initial root-mean-square rate is

$$
 \frac{t|H_*|}{4}\left(39+\frac{5b}{12}\right)
 \sqrt{\langle\Lambda^2\rangle-A^2}
 \simeq 0.613567 .
$$

This is the least possible norm because a free uniform correction is orthogonal to the mean-free part. It is a required **net** response under the stated comparison. A real shear redistribution must also solve the momentum constraint. A nonuniform clock, changed material weights, transmission stress or geometry can change several terms together.

If the average still takes the form $H^2=t g/168+\Delta(y)$, a new turning point needs $\Delta<-0.0035658$ somewhere. A bounded allowed interval with two distinct endpoints needs $\Delta''\le-tg''/168$ at an interior maximum as well. A positive extra energy with these same convex powers cannot supply those changes. The [nonround continuation](BHSM_AETHER_POST_CUT_DIRAC_CONSTRAINT_REDUCTION_V15_49.md) is a separate dynamical problem. The tests here neither establish nor exclude a stable charged electron with a self-consistent material, gauge and gravitational response.
