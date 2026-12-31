# Which current would have to come back?

[Study](BHSM_SPIKES.md) · [Original inverse field](redistribution_current.md) · [Saved result](../artifacts/systems/redistribution.json) · [Rational checks](../src/bhsm/systems/spike_knot.py) · [Tests](../tests/test_systems_spike_knot.py)

**One scalar flow cannot directly supply the missing electric current in the saved example, even if its strength varies around each tip.** A local twist of the required current survives when the imposed magnetic motion is set to zero. Two weighted potential flows can reproduce the leading shape locally, but only if their relative contributions vary in a third direction. The derivation below concerns a specific field return with uninterrupted winding. Other ways of sustaining an electron remain open.

## Read the current backward

Use the [four-leg comparison](cycle_rank.md#compare-with-the-driven-electric-and-magnetic-field) and its saved conformal clock, angular unit three-sphere, oriented frame and normalized volume. This sphere describes the **spacetime comparison**. It specifies no geometry or clock inside pure energy. Write the group coordinates as $(u,x,y,z)$ and set
$$
 v=(y,-x,u),\qquad g=\nabla(-z)=(y,-x,-u),\qquad h=v-g/3 .
$$
Then $\operatorname{curl}h=-3h$, $\langle h,g\rangle=0$, $\|h\|_2^2=2/3$. The free signed current is $-4b(\tau)v$ with $b(\tau)=d\omega\sin(\omega\tau)$. The launch dipole $d>0.999999$, $d\cos\omega<0.540303$ and $b(1)>0.841469$ follow from the [mass and weight bounds](closure_reset.md#read-the-target-backward).

The [saved inverse calculation](redistribution_current.md) prescribes a returning field throughout one breathing period with harmonic $n\ge12$, transverse amplitude of either sign up to $1/2$ in magnitude, and $|s|\le\mu_0/30$. With the extra conserved source required by Maxwell's equations the occupied blocks stay invertible and relative winding stays $-1$. The legs and surroundings do not reset. The total required current $j_T=(A''+\operatorname{curl}^2 A)/\lambda$ is a sum of integer sine harmonics. Consequently $j_T(1)=0$ and $\int_0^1 j_T\,d\tau=0$. Subtract the four actual signed leg currents to obtain the missing source
$$
 J=j_T+4b(\tau)v+r,\qquad r=j_{\rm free}-j_{\rm legs}.
$$

Here is a new use of the saved error control. In the [lifted polynomial norm](recovery_margin.md#analytic-budget) with $\sigma=1.01$, each leg differs from its free comparison by less than $e=0.00020$. The four current bilinears cost at most $R=(20+12e)e<0.00402$ in that norm. There are eight cross terms costing at most $2.5e$ each and four squares costing at most $3e^2$ each. In particular $\|r\|_\infty\le R$. Thus
$$
 \langle h,J(1)\rangle\ge 8b(1)/3-0.817R>2.24,\qquad
 \int_0^1\langle h,J\rangle\,d\tau
 \ge 8d(1-\cos\omega)/3-0.817R>1.22 .
$$
These are signed transverse projections in the original units. A globally single-valued pure gradient pairs to zero with this divergence-free $h$ on the closed sphere. A boundary could contribute a flux term, and a variable weight could spoil the orthogonality. A second test removes those loopholes locally.

## Test the local direction before averaging

On a band of degree at most $m$, each invariant frame derivative is a rotation generator of operator norm at most $m$ in normalized $L^2$. Indeed its orbit multiplies the group element by $\cos t+i\sigma_j\sin t$ with Pauli matrix $\sigma_j$, giving frequencies at most $m$. The derivative preserves the same band. Apply its supremum factor $c_m$ and use $m/1.01^m<37$ by successive ratios with maximum at 100 and 101. In this frame curl has the three derivative terms $e_j\times\partial_{e_j}$ and the frame term $-2I$. Hence
$$
 \|\operatorname{curl}r\|_\infty\le (3\cdot37+2)R<0.455 .
$$
At the endpoint put $p=|v|=|g|=\sqrt{1-z^2}$. Then $v\cdot h\ge 2p^2/3$ and $|h|\le4p/3$. Expanding the endpoint product and bounding all error terms gives
$$
 J\cdot\operatorname{curl}J
 \le -32b(1)^2p^2+(4p+R)0.455+16pR
 < -7p^2\qquad(p\ge1/8).
$$
The excluded volume fraction is $(4/\pi)\int_0^{1/8}p^2/\sqrt{1-p^2}\,dp<0.001$. Thus the sign holds over **more than 99.9% of this angular comparison volume**. This fraction says nothing about the area of actual gaps. Reversing the orientation convention reverses the twist sign. The twist measures the current's local direction and is distinct from the integer winding of the occupied states.

On any smooth open patch write the current one-form as $\alpha=J^\flat$. Its twist times volume is $\alpha\wedge d\alpha$. For a [single scalar potential route](obstacle_flow.md) with $\alpha=k\,d\psi$ this vanishes, even with variable scalar $k$. The same holds for $k$ times a locally closed form with global periods around holes. Sharp tips, boundary effects or singular sheets cannot by themselves repair an open interior mismatch. This argument also survives a smooth pullback of the one-form and multiplication by a scalar. Changing the metric used to convert a vector into the one-form, anisotropic response, averaging across depth, temporal memory and an independent induction law require their own tests. No identification of spacetime flux with electric current has been derived.

## What two paths would have to do together

If the direct return is a sum $\alpha=k_1d\psi_1+k_2d\psi_2$, then
$$
 \alpha\wedge d\alpha=(k_2dk_1-k_1dk_2)\wedge d\psi_1\wedge d\psi_2 .
$$
The coefficient relative to the oriented volume must be below $-7p^2$ on the region above. Disjoint routes, parallel gradients or a constant mixing ratio give zero there. Purely planar dependence also gives zero unless some additional direction enters in the transfer to the three-dimensional current. The author’s planar loop remains an allowed underlying pattern.

There is a constructive check for the leading current $4b(1)v$. On a patch with $a=u^2+z^2>0$ and $q=x^2+y^2>0$, take angles $\theta=\arg(u+i z)$ and $\phi=\arg(x+i y)$. In the saved frame the third dual one-form is $a\,d\theta-q\,d\phi$. Since $v=g+2u e_3$ and $a+q=1$,
$$
 v^\flat=-dz+2u(a\,d\theta-q\,d\phi)
 =a\,d(z/a)-2u q\,d(\theta+\phi).
$$
This realizes two weighted gradients locally. The factors are signed coefficients of a decomposition. They carry no assumed conductivity or microscopic geometry. The formula does not supply global matching, the correction $r$, a pressure balance or a physical law sustaining the pattern. Testing both route contributions and the spatial variation of their mixing is the next requirement for this particular return.
