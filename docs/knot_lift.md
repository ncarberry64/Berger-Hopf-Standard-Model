# Which surface does the electron spinor see?

[Coupling study](BHSM_KNOT_COUPLING.md) · [Earlier zero mode](hopf_zero.md#can-a-field-gradient-define-the-local-boundary) · [Calculation](../src/bhsm/systems/knot_lift.py) · [Independent checks](../tests/test_systems_knot_lift.py)

**For the saved zero mode, the charge-weighted potential is exactly three halves of a compact Hopf connection in a specified gauge.** The normalized spinor itself gives a different connection. We can vary the magnetic field at fixed helicity while preserving the spatial zero. This lets us test which conclusions depend on topology and which need the shape and the surrounding material.

## Invert the charged spatial equation

Use the local [charged action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) with the [electromagnetic generator](../theory/ae31_c2_local_em_ward_identity.md), in the same flat comparison as the earlier spatial zero. Write $\mathbf X=\mathbf x_{\rm physical}/L=(x,y,z)$, $d=1+|\mathbf X|^2$ and $\Omega=2/d$. All derivatives here act on $\mathbf X$. The connection $\mathcal A=qL\mathbf A_{\rm physical}$ already includes the signed charge $q$, and $\mathcal B=\nabla\times\mathcal A=qL^2\mathbf B_{\rm physical}$. This uses one spatial spinor block. The full massive Dirac current and the current supporting a prescribed field are separate tests.

For any nonzero smooth two-spinor $\psi$, put $\rho=\psi^\dagger\psi$, $\zeta=\psi/\sqrt\rho$, $\mathbf n=\zeta^\dagger\boldsymbol\sigma\zeta$ and $a=-i\zeta^\dagger\nabla\zeta$. Let $r=\boldsymbol\sigma\cdot(-i\nabla-\mathcal A)\psi$. Then

$$
 \operatorname{Im}(\psi^\dagger r)=-\tfrac12\nabla\cdot(\rho\mathbf n),
 \qquad
 \operatorname{Re}(\psi^\dagger\sigma_i r)=
 \rho(a_i-\mathcal A_i)+\tfrac12[\nabla\times(\rho\mathbf n)]_i .
$$

The Pauli product gives both relations. The four spinors $i\psi,\sigma_1\psi,\sigma_2\psi,\sigma_3\psi$ are mutually orthogonal under the real inner product and all have squared norm $\rho$. They therefore test every real component of $r$. A real electromagnetic potential realizing the spatial zero exists locally exactly when $\nabla\cdot(\rho\mathbf n)=0$, and then

$$
 \boxed{\mathcal A=a+\frac{\nabla\times(\rho\mathbf n)}{2\rho}.}
$$

The inverse is undefined at nodes. Regularity through a node and matching between patches would require additional checks. Under $\psi\mapsto e^{i\chi}\psi$, $a$ and $\mathcal A$ both acquire $\nabla\chi$, while $\rho,\mathbf n$ and $\mathcal B$ are unchanged. This determines the required connection for the supplied spinor. It does not select $q$ or generate a source for Maxwell's equation.

## Separate the two lifts

Take $h=\pm1$ for spatial handedness and $s=\pm1$ for the Pauli eigenvalue of $e_s$ along the third axis. With the right-handed Cartesian orientation define

$$
 U=\frac{I+ih\boldsymbol\sigma\cdot\mathbf X}{\sqrt d},\qquad
 W=U^2=\frac{(1-|\mathbf X|^2)I+2ih\boldsymbol\sigma\cdot\mathbf X}{d}.
$$

The saved dimensionless spinor is $\psi_0=Ue_s/(\pi d)$ for $h=s=+1$. The other signs test reflections and reversed orientation. Its unit spin vector and the two connection forms in these representatives are

$$
 \mathbf n=\frac{s}{d}\big(2(xz-hy),\,2(yz+hx),\,1-x^2-y^2+z^2\big),
 \qquad a=-i e_s^\dagger U^\dagger\nabla U e_s=\frac{s}{d}(-y,x,h),
$$

$$
 \alpha=-i e_s^\dagger W^\dagger\nabla W e_s=h\Omega\mathbf n,
 \qquad
 \mathcal A_0=\frac32\alpha,\qquad
 \mathcal B_0=3\Omega^2\mathbf n .
$$

The last two equalities follow by inserting $\rho=1/(\pi^2d^2)$ in the inverse and taking the curl. This recovers the earlier magnetic field independently of its energy minimization. Reversing $s$ reverses the forms and the field together. Reversing $h$ changes the sign of the oriented linking integral. The lift $W$ tends to $-I$ in every direction and is smooth through infinity, as seen by substituting $\mathbf X=\mathbf Y/|\mathbf Y|^2$. It is the inverse stereographic parametrization of the unit three-sphere with orientation $h$. The projected line of $We_s$ gives a Hopf map whose fibers run along $\mathbf n$.

By contrast, $U$ tends to $ih\boldsymbol\sigma\cdot\hat{\mathbf X}$. Even the spin lines of $Ue_s$ disagree on the positive $x$ and $z$ rays at infinity. Squaring is a property of this chosen representative in this frame. Reconstructing $U$ from a rephased spinor and then squaring can change the compact projected line. For example $(U\exp(i\pi\sigma_3/2))^2$ need not have the same projected connection as $U^2$, even though the input column has undergone only a constant phase change. Gauge covariance belongs to the inverse above. The square is no universal gauge prescription.

## Count the helicities with the correct boundary

For $H[b]=\int b\cdot(\nabla\times b)\,d^3X/(4\pi^2)$, the pointwise densities before dividing by $4\pi^2$ are $2h/d^2$ for $a$ and $2h\Omega^3$ for $\alpha$. Thus

| Form | $H$ | Interpretation |
|---|---:|---|
| $a$ | $h/2$ | Integral in the flat spinor chart with the specified phase at infinity |
| $\alpha$ | $h$ | Integer of the compact Hopf map |
| $\mathcal A_0$ | $9h/4$ | Helicity of the charge-weighted field needed for this spatial zero |

The first number is sensitive to the boundary convention. A smooth change of phase on the open chart by $\chi=c z/\sqrt d$ adds $\lim_{R\to\infty}\oint_{|\mathbf X|=R}\chi\,(\nabla\times a)\cdot d\mathbf S/(4\pi^2)=2hsc/(3\pi)$ to $H[a]$. The angular limit excludes this transformation from smooth compact gauges. Smooth single-valued compact gauges have zero boundary term. In particular the half value in the table gives no proof of half-integer spin. The charged spin representation was supplied at the start.

On a complete oriented Hopf fiber $\int\alpha=\pm2\pi$. Consequently $\exp(i\oint\mathcal A_0)=-1$ for the held connection. The fiber integral is taken on the compact sphere or on an ordinary closed fiber avoiding the point at infinity. This is an electromagnetic loop phase. It does not establish the sign under physical spatial rotation or particle exchange. The [rotation test](rotor_selection.md) remains a separate question.

## Change the surface profile while keeping the spatial zero

An exact family follows from the inverse. Define a function constant on the Hopf fibers,

$$
 \eta=(We_+)^\dagger\sigma_3(We_+)
      =1-\frac{8(x^2+y^2)}{d^2},
 \qquad -1\le\eta\le1,\qquad
 \mathbf n\cdot\nabla\eta=0 .
$$

The extrema occur on the third axis including the point at infinity and on the unit circle in the equatorial plane. For real $t$ multiply the spinor by $e^{t\eta}$ and renormalize. The factor is everywhere positive and bounded for each finite $t$. It preserves the divergence condition and the spin line. The new potential and field are

$$
 K=\nabla\eta\times\mathbf n,\qquad
 \mathcal A_t=\frac32\alpha+tK,\qquad
 \mathcal B_t=(3+8t\eta)\Omega^2\mathbf n .
$$

Here $\nabla\times K=8\eta\Omega^2\mathbf n$ follows by ordinary Cartesian differentiation. The tests also apply the Weyl operator directly to the dressed spinor. The magnetic direction stays oriented along $\mathbf n$ everywhere on the round slice for $|t|<3/8$. At equality the field vanishes on one extremal fiber. Above the threshold there is a null surface and the field reverses across it. The spin line and compact map remain smooth. A regular oriented magnetic foliation no longer exists everywhere.

Since $K\cdot\mathbf n=0$, $K$ contributes no circulation along a fiber. Both $K\cdot\nabla\times K$ and $K\cdot\nabla\times\alpha$ vanish pointwise. The other mixed term $\alpha\cdot\nabla\times K=8h\eta\Omega^3$ integrates to zero. All terms in the deformed helicity have therefore been included. The full result is

$$
 H[\mathcal A_t]=\frac94 h,\qquad
 U_B(t)=\frac{\pi^2 Z}{L q^2}\left(9+\frac{64}{3}t^2\right).
$$

For the integrals, $\int\Omega^3\,d^3X=\int\Omega^4\,d^3X=2\pi^2$, both corresponding first moments of $\eta$ vanish and $\int\Omega^4\eta^2\,d^3X=2\pi^2/3$. The code expands the powers of $\eta$ and integrates each $(x^2+y^2)^j/d^p$ by the beta integral. Independent angular and radial quadrature checks the field energy and helicity for both signs of the deformation.

At fixed $L$ the restoring derivative $-\partial_t U_B=-128\pi^2 Zt/(3Lq^2)$ is the force conjugate to this particular shape parameter. A physical force on a sheet additionally needs the map from its displacement into the spinor and all other contributions to the energy. Even with this positive shape stiffness the energy still decreases with $L$. Every member has $\mathcal B_t=O(|\mathbf X|^{-4})$, so none has an asymptotic dipole. Neither linking nor this amplitude change by itself supplies the magnetic scale of the [material comparisons](BHSM_MATERIALS.md).

The calculation concerns the compactification of a **three-dimensional spatial chart**. It neither selects the electromagnetic direction of the parent bundle nor trivializes the [obstruction to a global Abelian axis on the quaternionic Hopf base](BHSM_HOPF_U1_OBSTRUCTION_DIAGONAL_LOCKING_V14_73.md). The [previous holding-current failure](hopf_zero.md#reverse-the-calculation-and-ask-for-the-actual-source) remains relevant. A full charged state would have to provide its own electric and magnetic sources, support the geometry and select an occupation.
