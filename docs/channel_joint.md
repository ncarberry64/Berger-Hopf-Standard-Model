# A joint test of the charged mass term and both kinetic responses

[Charged channels](BHSM_CHARGED_CHANNELS.md) · [Calculation](../src/bhsm/systems/channel_joint.py) · [Checks](../tests/test_systems_channel_joint.py)

**Even an arbitrary complex combination of the two charged vertices misses the original mass comparison when both kinetic responses use the saved inverse-channel shapes.** At least one ratio remains off by 0.10217% in this class. The test allows unequal left and right responses and destructive interference. It constrains a mechanism for changing the rest poles. It supplies no measured mass or chosen mixture to the action.

## Put both effects in the same pole equation

The [intrinsic and composite vertices](../theory/ae31_c2_lepton_composite_mixing_structure.md) couple to the same chirality-changing bilinear with family factors $Y$ and $I$. Use the original [Operation Muon](../artifacts/systems/operation_muon_family_pauli_20261215.json) hierarchy $t=(a,b,1)$ in electron, muon and tau order, with $a=0.000297291064565$, $b=0.06007447093261$. A common pair of scalar expectations gives a numerator $N_i=\alpha t_i+\beta$ with arbitrary complex coefficients. This includes a signed auxiliary contribution. The auxiliary field rewrites an interaction already in the action. Counting that interaction again would duplicate it.

Assume stable positive rest poles on fixed family slots with a common state and clock. Set $p_i=M_i/M_\tau$, $z_i=p_i^2$, $v_i=(1,t_i)^T$. For $X=L,R$ use positive semidefinite channel forms $K_X(z)$ nondecreasing in matrix order through $z=1$, with finite positive contractions at the poles. The [earlier spectral class](encapsulation_kinetic.md) has this property. Normalize each leg by its own tau contraction,

$$
 G_X(z)=\frac{K_X(z)}{v_\tau^\dagger K_X(1)v_\tau},\qquad
 D_{Xi}=v_i^\dagger G_X(z_i)v_i,\qquad d_i=\sqrt{D_{Li}D_{Ri}}.
$$

The rest determinant gives $|N_i|/|N_\tau|=p_i d_i$. This uses kinetic factors at the pole. A residue would also require derivatives. Define

$$
 w=\frac{b-a}{1-a},\qquad
 \bar G=\tfrac12[G_L(1)+G_R(1)],\qquad f(t)=(1,t)\bar G(1,t)^T.
$$

The numerator obeys $N_\mu=(1-w)N_e+wN_\tau$. Monotonicity and the arithmetic mean bound the geometric mean, so $d_i\le f(t_i)$. For the archived targets $e=p_e$, $m=p_\mu$ to be possible,

$$
 w\le m d_\mu+(1-w)e d_e \le m f(b)+(1-w)e f(a).
$$

This combines the [affine phase condition](systems_mass.md) with both kinetic changes on the same legs.

## How much interference is necessary?

Write $k=\bar G_{11}$ with indices starting at zero. If $k=0$, positivity gives $f=1$. Otherwise let $B=-\mathrm{Re}\,\bar G_{01}/k$ be the minimum's position. The tau normalization and positivity imply

$$
 f(t)=1+k(1-t)(2B-1-t),\qquad k(1-B)^2\le1.
$$

For $B\le1/2$ both light contractions are at most one. The [scalar trace and responding surface](encapsulation_channels.md) have centers 0.3534573 and 0.3368831 respectively when used as inverse forms. Positive mixtures, additional nonnegative diagonal terms and independent positive normalizations of both legs keep their average center below one half. A zero quadratic coefficient contributes only a constant. This assumes those shapes at the tau endpoint. A finite state-dependent propagator can have another shape.

Now insert $e=0.0002875853753250115$ and $m=0.05946353426831603$ only as a comparison. The necessary inequality fails by at least

$$
 g=w-m-(1-w)e=0.00006103288561\ldots .
$$

At fixed $e$ the muon ratio must be at least 0.05952456715, **0.10264% high** to rounding. If both relative errors are at most $\epsilon$, then $w\le(1+\epsilon)[m+(1-w)e]$ and $\epsilon\ge0.0010217458$.

A sharper test allows any positive forms. Put $T=m(1-b)+(1-w)e(1-a)$ and $U=mb(1-b)+(1-w)ea(1-a)$. Then $g\le k[(2B-1)T-U]$. Because $g>0$, the bracket must be positive and $g(1-B)^2\le(2B-1)T-U$. The smaller root gives

$$
 B\ge B_*=\frac{T+U+g}{T+g+\sqrt{T^2+g(T-U)}}=0.53001340331\ldots .
$$

This threshold is sharp among the allowed forms. With identical static rank-one forms $f(t)=(B_*-t)^2/(1-B_*)^2$, all three contractions are positive. Opposite endpoint phases $N_e/N_\tau=-e f(a)$ give $N_\mu/N_\tau=m f(b)$ by equality in the triangle. This is a witness for the bound only. For the inverse of a weighted vertex Gram matrix with equal light weights the condition requires a tau weight at least $(2B_*-a-b)/(1-B_*)=2.12698628\ldots$ times either light weight. No such weight is selected.

## What must a new chirality-changing term supply?

Keep the low centers and let $N_i=\alpha t_i+\beta+\Delta_i$, using the **total** $N_\tau$ for normalization. The same triangle requires

$$
 \frac{|\Delta_\mu-(1-w)\Delta_e-w\Delta_\tau|}{|N_\tau|}\ge g.
$$

A static quadratic $C t_i^2$ alone therefore needs $|C|/|N_\tau|\ge g/[(b-a)(1-b)]=0.00108626312\ldots$. The mixed contact $2Y$ of the squared pencil is affine. It cannot supply the required curvature. A new quadratic mass operator does not follow from this bound.

### Optional common spectral test

Use units of the tau mass. Suppose the spectral parts of the kinetic legs are $\int dP_X/(\lambda-z)$ and the odd response has the same higher modes with kernel $\int\sqrt{\lambda}\,dS/(\lambda-z)$. Require support $\lambda\ge\Lambda>1$, nonnegative residual kinetic terms and a positive block measure

$$
 \begin{pmatrix}dP_L&dS\\dS^\dagger&dP_R\end{pmatrix}\succeq0.
$$

Use the same vertices on both sides. Only the subtracted odd integral need converge. Its kernel changes from zero frequency to $z_i$ by $z_i/[\sqrt{\lambda}(\lambda-z_i)]$. For each leg let $r_{Xi}$ be the fraction of the full pole contraction contributed by its spectral part and $\rho_i=\sqrt{r_{Li}r_{Ri}}\le1$. Cauchy applied to the positive block measure bounds the subtracted odd numerator divided by $|N_\tau|$ by $z_i d_i\rho_i/\sqrt{\Lambda}$. The normalization follows from $|N_\tau|$ equaling the geometric mean of the two full tau contractions in these units.

If the static numerator has only an affine part and a quadratic coefficient $C$, the low-center bound implies

$$
 g\le (b-a)(1-b)\frac{|C|}{|N_\tau|}
  +[m^2+(1-w)e^2+w]\frac{\max_i\rho_i}{\sqrt{\Lambda}} .
$$

With an affine static numerator this requires $\max_i\rho_i\ge0.00096371346\sqrt{\Lambda}$ and $\sqrt{\Lambda}\le1037.653$ in tau mass units. This last bound depends on the common spectral hypothesis. The action has yet to establish this representation, its gap or its finite terms.

The [recorded comparison](../src/bhsm/systems/channel_joint.py) uses rational arithmetic and outward decimal enclosures on the saved inputs. These intervals do not include physical or experimental uncertainties. The historical $8/9$ diagnostic changes the starting numerator and lies outside this tree test.
