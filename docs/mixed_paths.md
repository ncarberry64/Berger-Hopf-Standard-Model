# The twist belongs to the excitation

[Study](BHSM_MIXED_FLOW.md) · [Previous local result](spike_knot.md) · [Original field history](redistribution_current.md) · [Calculation](../src/bhsm/systems/mixed_paths.py) · [Tests](../tests/test_systems_mixed_paths.py)

**Norman P. Carberry identifies the electrical twist as part of the excitation's geometry.** The [saved four-leg comparison](cycle_rank.md#compare-with-the-driven-electric-and-magnetic-field) contains an oriented pattern already. Its spinor geometry fixes a leading direction. Paths through the surrounding spacetime would have to carry that orientation as the fields change. This reading assigns no distance or clock to the pure-energy arrangement.

## Find the orientation before splitting the flow

On the unit angular comparison sphere write $W=uI+i(x\sigma_1+y\sigma_2+z\sigma_3)$, $X=(x,y,z)$, and use the earlier invariant frame $e_i$. Set $v=(y,-x,u)$, $g=\nabla(-z)=(y,-x,-u)$ and $h=v-g/3$. The third dual form is $e^3=u\,dz-z\,du+y\,dx-x\,dy$. Thus
$$
 v^\flat=-dz+2u e^3=N\cdot dX,\qquad
 N=(2uy+2zx,\ -2ux+2zy,\ 2u^2+2z^2-1).
$$
The second equality follows by adding $2z(u\,du+X\cdot dX)=0$. The unit vector $N$ is precisely the Pauli vector of $\zeta=W^\dagger(1,0)^T=(u-iz,y-ix)^T$. Its connection $-i\zeta^\dagger d\zeta=-e^3$ has curl eigenvalue $-2$. In the [compact normalization](knot_lift.md#count-the-helicities-with-the-correct-boundary) the connection integral $\int(-e^3)\wedge d(-e^3)/(4\pi^2)$ is $-1$. This uses the orientation of the saved sphere and its volume $2\pi^2$. The coefficient map and the relative winding of the occupied blocks have different definitions. The electrical current is a separate one-form and need not have integer helicity.

The saved identities $\operatorname{curl}v=-3h$ and $v\cdot g=x^2+y^2-u^2$ give
$$
 v\cdot\operatorname{curl}v=-2(x^2+y^2+2u^2),\qquad
 \langle v\cdot\operatorname{curl}v\rangle=-2 .
$$
Reversing the current reverses its curl too and preserves this sign. Reflecting $u\mapsto-u$ and pulling back the one-form changes the orientation and reverses the twist sign, as well as the sign of the Hopf integral. Both checks are independent of the choice of paths.

## Follow the orientation through the saved cycle

Use the additional conserved source $J$ required in the [inverse winding example](spike_contact.md). In that chart
$$
 J=a(\tau)v+b(\tau)g+r,\qquad
 a=4d\omega\sin(\omega\tau)+j_{T,h},\qquad b=j_{T,g}-j_{T,h}/3 .
$$
Here $j_{T,g},j_{T,h}$ are the total required source coefficients in the $g,h$ basis. Both are sums of integer sine harmonics and integrate to zero. The [previous uniform estimates](spike_knot.md#test-the-local-direction-before-averaging) give $|r|\le R=0.00402$, $|\operatorname{curl}r|\le L=0.455$ at every time by the same polynomial norm bound. The spatial mean twist $H(\tau)=\langle J,\operatorname{curl}J\rangle$ satisfies
$$
 |H+2a^2|\le 2\sqrt6\,|a|R+RL.
$$
Curl is self-adjoint on the closed sphere. The longitudinal term therefore drops out of this **integrated** pairing even when the field reverses rapidly. The cross terms use $\|\operatorname{curl}v\|_2=\sqrt6$. In particular the large longitudinal crossing current and the persistent mean twist can coexist.

For $A=(\int_0^1 a^2\,d\tau)^{1/2}$ we have $A\ge\int_0^1 a\,d\tau=4d(1-\cos\omega)>1.838784$. Using $\int|a|\le A$ gives
$$
 \int_0^1 H\,d\tau\le-2A^2+2\sqrt6 A R+RL<-6.72 .
$$
For the purely longitudinal returning field, $j_{T,h}=0$ and $a>0.0399$ from $\tau=0.01$ through $1$, using $\omega>1-0.00045^2/4$ and $d>0.999999$. Throughout that interval $H<-0.00056$. The general time integral allows instantaneous sign changes. All these inequalities concern the **additional** current. Its transverse part can cancel the leg current in the total source.

## How many global scalar potentials?

The earlier two-potential formula is local. Suppose the leading endpoint pattern could be written $v^\flat=k_1d\psi_1+k_2d\psi_2$ with smooth single-valued real functions on the entire sphere, allowing signed weights. Its twist three-form has a factor $d\psi_1\wedge d\psi_2$. The map $(\psi_1,\psi_2)$ would have rank two everywhere except possibly the two poles $z=\pm1$. At a regular point its image contains a neighborhood. Thus the compact image has nonempty interior and its entire boundary would consist of at most two points. This is impossible. Rays from an interior point in every direction must meet the boundary.

**Three suffice, even with strictly positive weights.** Put
$$
 \phi=[2(u^2+z^2)-1]z,\qquad P=2uy+6zx,\qquad Q=-2ux+6zy .
$$
Differentiation gives $v^\flat=d\phi+P\,dx+Q\,dy$. Since $P^2+Q^2=(4u^2+36z^2)(x^2+y^2)\le9$, choose $c=\sqrt{1+9a^2}$. At every time
$$
 av^\flat+bg^\flat=d(a\phi-bz-cx-cy)+(c+aP)dx+(c+aQ)dy .
$$
Here $d$ is the spatial derivative. The coefficient shift $c$ cancels exactly and has no physical normalization. Each term has zero self-twist. Cross terms reproduce the intrinsic sign. Three is the minimum for the leading endpoint in this representation class only. It counts neither particle families nor physical carrier populations.

## What survives the actual correction?

At $\tau=1$ put $p=\sqrt{1-z^2}$ and $H_x=J\cdot\operatorname{curl}J$. The integrated bound gives $\langle H_x\rangle<-22.57$ using $a=4d\omega\sin\omega>4B$ with $B=0.841469$. The pointwise estimate from the earlier calculation gives
$$
 H_x\le RL+(4L+16R)p-32B^2 p^2
 \le(s-p)(RL/s+32B^2 p),\qquad s=0.0842 .
$$
Thus $\langle(H_x)_+\rangle<0.00000625$ by integrating the last polynomial from $0$ to $s$ against $(4/\pi)p^2/\sqrt{1-p^2}$ and bounding $\sqrt{1-p^2}>0.996$ there.

If two strictly positive weighted gradients reproduce the corrected current, let $k=k_1+k_2$. The form $\alpha=J^\flat/k=d\psi_2+(k_1/k)d(\psi_1-\psi_2)$ has $\int\alpha\wedge d\alpha=0$ by exactness. Consequently $\langle H_x/k^2\rangle=0$. The positive and negative masses above imply
$$
 (\max k/\min k)^2\ge \langle(H_x)_-\rangle/\langle(H_x)_+\rangle
 >22.57/0.00000625>1900^2 .
$$
Here $(H_x)_-$ denotes the magnitude of the negative part. If there is no positive part, the representation fails outright. This is a necessary **weight contrast** in any proposed smooth positive two-potential representation. It gives no measured flow ratio. A punctured domain or non-single-valued potentials require new boundary terms.

**Four positive terms suffice algebraically at the corrected endpoint.** Write $r^\flat=r_u du+r_X\cdot dX$ using its tangent ambient representative. Set $R_i=X_i\partial_u-u\partial_{X_i}$. From $u\,du=-X\cdot dX$,
$$
 J^\flat=d(u r_u)+[aN+r_X+(R_i r_u)_i]\cdot dX.
$$
Each $R_i$ generates a unit plane rotation. The [lifted band estimate](recovery_margin.md#analytic-budget) bounds its derivative of the invariant-frame components of $r$ by $37R$ since the rotation preserves polynomial degree and has frequencies at most the band grade. The extra frame derivative in $r_u=-X\cdot r$ costs at most $R$. Each coefficient correction is therefore at most $39R$ and the vector correction has norm below 0.28. The bracket stays nonzero along straight interpolation from $aN$. Its normalized direction retains the Hopf class **in this chosen lift**. Subtracting $5(x+y+z)$ inside the exact term and adding five to each bracket entry makes every weight positive. The number five merely exceeds $4+0.28$.

## From representation to transmission

These smooth paths decompose the current. They do not by themselves conserve each contribution. If every $k_i\nabla\psi_i$ with $k_i>0$ were stationary and divergence free on the closed sphere, testing with $\psi_i$ would force $\int k_i|\nabla\psi_i|^2=0$ separately. Independent passive stationary paths would therefore give no current. Moving charge densities, exchange, non-potential motion or boundary transport must enter a physical realization. The [oppositely charged streams](spike_contact.md#a-constructive-test-with-two-opposite-charge-streams) conserve each population but each flux already carries twist. Their two population labels cannot be substituted for two scalar potentials. The derivation leaves the parent selection, electrical coupling and sustaining stress to the full equations.
