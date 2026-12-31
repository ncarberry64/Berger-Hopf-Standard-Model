# Can the two fields correct their own source?

[Charged channels](BHSM_CHARGED_CHANNELS.md) · [Source bounds](channel_source.md) · [Calculation](../src/bhsm/systems/channel_reaction.py) · [Checks](../tests/test_systems_charged_channels.py)

**A common positive static response can imitate the two original mass ratios only at the cost of a large downward change in the tau scale.** This is a test of an entire class of responses. The action has yet to supply a physical member of this class or establish that a static description applies.

## Forward calculation with the parent allowed to adjust

Consider one compensated occupation at a time, each measured relative to the corresponding empty parent. Use the stationary value $F(y)$ with the moving material, field and charged column re-equilibrated at each $y$. Let $v_f=(1,t_f)^T$ be the two [normalized vertices](channel_impulse.md), and $x_f=Xs_f$ the initial mass in optical units, with $X=x_\tau\simeq1.5$. Initially $s_f=t_f$. Below we also test the alternate [historical numerator](bhsm_eta_projection_no_overfit.md) at unchanged vertices.

Assume a real, homogeneous, positive quadratic cost for departures from the same empty scalar reference. After normalizing that cost, write $h=Lz$, $G=LL^T$. This allows arbitrary mixing, including a negative off-diagonal entry and singular $G$. Use the same $L$ for each preparation. The total excess and the stationarity equations are

$$
 E_f(z)=F(y)+\tfrac12 z^Tz,\qquad y=x_f+v_f^TLz,
 \qquad z=-L^Tv_f F'(y),\qquad h=-Gv_f F'(y).
$$

Both fields respond, including a component transverse to the visible input when $Gv_f$ is oblique. Only $g_f=v_f^TGv_f$ acts back on this family. The equation for the adjusted coefficient and the cost of keeping the fields there are

$$
 \boxed{y+g_f F'(y)=x_f}, \qquad \tfrac12 g_f F'(y)^2 .
$$

The [uniform source bounds](channel_source.md) give $F'(0)=0$ and $F''>.088$ in the retained interval. The left side increases strictly from zero, so each positive input has a unique solution $0<y\le x_f$. The reduced Hessian is $I+F''L^Tv_f v_f^TL\succeq I$. This checks stability in the reduced scalar variables only. The cost models the net response once. It supplies no extra copy of the gauge interaction.

At the minimum, $F(0)\le E_f\le F(x_f)$ by positivity and comparison with $z=0$. Since $|F'|\le2$, $F(0)\ge F(x_e)-2x_e$. Using the [saved energies](../artifacts/systems/parent_energy.json) with a numerical allowance of $10^{-7}$ on each side gives **$E_\mu/E_e<1.000165$**, far below 206.768283. The following test instead asks if the adjusted coefficient $y$ could give the rest mass with a common clock and canonical kinetic terms.

## Work backward from two independent comparisons

Use the archived [Operation Muon ratios](parent_mass_reference.md) $p_e,p_\mu$ to the tau only after bounding the source. Write $R=(a,b,1)=(s_e/p_e,s_\mu/p_\mu,1)$, $\sigma=y_\tau/X$ and $k(y)=F'(y)/y$. Matching both ratios requires $y_i=X\sigma p_i$ with $p_\tau=1$, hence

$$
 q_i=\sigma g_i=\frac{R_i-\sigma}{k(y_i)},\qquad 0<\sigma\le1.
$$

Use $[l,h]=[.3078,.30815]$ for both light inputs and $[L_0,H_0]=[.2996,.3085]$ for the tau. Set $e=t_e$, $m=t_\mu$, $w=(m-e)/(1-e)=.05979495637\ldots$. On the original inputs $a=1.033748897\ldots$ and $b=1.01027414\ldots$. At both endpoints of $0\le\sigma\le1$,

$$
 \frac{a-\sigma}{h}>\max\left(\frac{b-\sigma}{l},\frac{1-\sigma}{L_0}\right).
$$

The inequalities extend by linearity, so $q_e$ exceeds both other values. The quadratic $q(t)=\sigma(1,t)G(1,t)^T$ must have strictly positive curvature. Its minimum $B=-G_{01}/G_{11}$ (zero-based indices) follows from two secants,

$$
 r=\frac{q_e-q_\tau}{q_e-q_\mu},\qquad
 B=\frac{1+e-wr(e+m)}{2(1-wr)}.
$$

Enclose each difference using the bounds on $k$. Ratios of the resulting affine bounds attain their extrema at the endpoints and $0<wr<1$. This requires **$0.50616<B<0.55039$**. The inverse shapes from the [stationary response and common trace](encapsulation_channels.md) give 0.336883 and 0.353457, and the [inverse of the two-trip integral](channel_impulse.md) gives 0.997191. None works alone in this static role. For $B\le1/2$, $g_e\le g_\tau$ implies $y_e/y_\tau\ge eL_0/h$, at least 0.5066% above the comparison.

## How much must the overall scale fall?

The vectors $\sqrt{\sigma}L^T v_e$ and $\sqrt{\sigma}L^T v_\tau$ have lengths $\sqrt{q_e}$ and $\sqrt{q_\tau}$. Their weighted average gives the muon vector. Because $q_e>q_\tau$ and $w<1/2$, the full necessary and sufficient condition for a positive semidefinite matrix at these three values is

$$
 (1-w)-w\sqrt{q_\tau/q_e}\ \le\ \sqrt{q_\mu/q_e}\ \le\
 (1-w)+w\sqrt{q_\tau/q_e}.
$$

Sufficiency follows by choosing the angle between the endpoint vectors. The two endpoint vertices are independent, so these two images define a linear map. This is an existence test only.

The left inequality requires the upper estimate

$$
 P(\sigma)=\sqrt{\frac{(b-\sigma)h}{(a-\sigma)l}}
 +w\sqrt{\frac{(1-\sigma)h}{(a-\sigma)L_0}}-(1-w)\ge0 .
$$

It decreases because $a>b>1$. At $\sigma=.922$ it is already $-0.0002540$. Thus **the tau must fall by more than 7.8%**. Conversely the lower estimate obtained with $l/h,l/H_0$ in place of $h/l,h/L_0$ stays positive through .920, with margin .0002351. Over this interval the other inequality has margin at least

$$
 (1-w)+w\sqrt{\frac{.08l}{(a-.920)H_0}}-\sqrt{\frac{bh}{al}}>.00115.
$$

For each $0<\sigma\le.920$ some matrix would therefore work algebraically. No matrix is selected this way. The thin interval between the two bounds is undecided. On the [existing absolute calibration](../artifacts/action_extension/BHSM_AE31_C2_INTRINSIC_M4_LEPTON_ACTION.json), even the upper limit gives $0.922(1758.930615)<1621.735$ MeV, more than 8.73% below the [archived tau](../theory/mass_scheme_audit.json) at 1776.86 MeV. A different independent scale would require its own derivation.

## Historical starting coefficients

The older $8/9$ comparison has $a=.99603467\ldots$, $b=.99989808\ldots$. Nonnegative $q_e$ requires $\sigma\le a$. Convexity requires $q_\mu\le(1-w)q_e+w q_\tau$, whereas

$$
 \frac{b-\sigma}{h}-(1-w)\frac{a-\sigma}{l}-w\frac{1-\sigma}{L_0}>.00277
$$

at both endpoints and hence throughout. Even allowing each ratio a relative error of .0004 leaves a positive margin above .000259 after replacing $a$ with $a/(1-.0004)$ and $b$ with $b/(1+.0004)$ and extending the interval accordingly. This excludes this use of the historical correction even if the scale were free.

These numerical bounds inherit the finite stationary branch assumptions. The [separate kinetic test](channel_joint.md) allows different left and right responses under different hypotheses. Its error bound cannot be added to these bounds. Neither test excludes a genuinely frequency-dependent self-energy on a responding occupied state.
