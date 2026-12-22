# From a localized spin direction to a conserved current

[Main study](BHSM_KNOT_COUPLING.md) · [Charge and dipole code](../src/bhsm/systems/knot_current.py) · [Return code](../src/bhsm/systems/knot_return.py) · [Independent checks](../tests/test_systems_knot_current.py)

## One integer and one unit of charge have different densities

For the [earlier flat example](knot_lift.md), take positive hand and unit length. Write $\Omega=2/(1+r^2)$ and $\eta=1-8(x^2+y^2)/(1+r^2)^2$. The normalized charged density and the canonical unit Hopf measure are respectively

$$
 dP=\Omega^2\,d^3X/(4\pi^2),\qquad
 dH=\alpha\wedge d\alpha/(4\pi^2)=\Omega^3\,d^3X/(2\pi^2).
$$

They have the same integral but pointwise ratio $dH/dP=4/(1+r^2)$. This is more than a choice of phase. The orientation test $\eta$ is constant along each Hopf fiber. Consequently $\int\eta\,d\chi\wedge d\alpha=0$ for a smooth change of lift on the compactified chart, by integration by parts and $d\eta\wedge d\alpha=0$. Yet $\int\eta\,dP=1/3$ while $\int\eta\,dH=0$. The [code](../src/bhsm/systems/knot_current.py) uses exact radial moments and the [tests](../tests/test_systems_knot_current.py) integrate both distributions separately. No such rephasing can make this topological density equal to this electric density.

## The coupling already in the charged equation

Take the local, minimally coupled [Dirac block](../theory/ae31_c2_intrinsic_m4_lepton_action.md) with a scalar mass on the chosen branch. In flat stationary coordinates write the upper and lower two-spinors as $u,w$, $\boldsymbol\pi=-i\nabla-q\mathbf A$, and $D=E-q\Phi+m>0$. The lower equation gives $w=(\boldsymbol\sigma\cdot\boldsymbol\pi)u/D$. Write $u=\sqrt{\rho}\,\zeta$ with unit $\zeta$, $\mathbf n=\zeta^\dagger\boldsymbol\sigma\zeta$, $a=-i\zeta^\dagger\nabla\zeta$. The [Pauli projection](knot_lift.md) gives the exact current

$$
 \boxed{\mathbf j=q(u^\dagger\boldsymbol\sigma w+w^\dagger\boldsymbol\sigma u)
 =\frac{2q\rho}{D}(\mathbf G-q\mathbf A),\qquad
 \rho\mathbf G=\rho a+\tfrac12\nabla\times(\rho\mathbf n).}
$$

Under $\zeta\mapsto e^{iq\chi}\zeta$ both $\mathbf G$ and $q\mathbf A$ change by $q\nabla\chi$. The current is unchanged. This separates the common spinor phase, the curl of its oriented density and electromagnetic feedback. There is no gravitational suppression factor. In a regular patch $da$ is half the target sphere area pullback. The density and its gradients still matter. At the saved spatial zero, $\mathbf G=q\mathbf A$ and the very state made stationary by the field supplies no holding current.

For the magnetostatic part, $Z\nabla\times\nabla\times\mathbf A=\mathbf j$ with no other currents. The scalar Gauss source would be $q(\rho+|w|^2)$ plus all other charges. The following calculation solves the magnetic projection and the lower equation with prescribed upper data and fixed $D$. It tests the **upper equation separately**. Normalizing the upper data alone is a working convention. It does not normalize the whole state.

## A released texture with its own center

Let $x=r/R$ and $0<c<1$. The spin direction is built from $\zeta=W\chi_s$ with $\sigma_z\chi_s=s\chi_s$, $s=\pm1$,

$$
 W=\cos f+i h\,\boldsymbol\sigma\cdot\hat r\,\sin f,\qquad
 f=\frac{\pi}{8}(15t-10t^3+3t^5),\quad t=\min(x/c,1),\qquad h=\pm1 .
$$

This is a test deformation of the compact lift, with a constant outer orientation and two continuous derivatives at the join. The hand $h$ and polarization $s$ are independent. The degree in our orientation is $h(2/\pi)\int f'\sin^2 f\,dx=h$ regardless of $c$. An exterior continuation of the direction is specified even where the amplitude vanishes. A vanishing amplitude by itself does not prescribe a continuation. The trial upper density is $\rho=R^{-3}p(x)$ with $p=3465(1-x^2)^4/(512\pi)$ for $x<1$ and zero otherwise. The chosen support models a question about detachment. Its radius and profile are not physical measurements.

With derivatives now in $x$, the components of $R\mathbf G$ are
$(hs\,g_r\cos\theta,hs\,g_\theta\sin\theta,s\,S\sin\theta/(px))$, where

$$
 g_r=f'+\sin(2f)/x,\quad
 g_\theta=-\sin(2f)/x-f'\cos(2f)-p'\sin(2f)/(2p),\quad
 S=2p\sin^2 f-\tfrac x2(p\cos(2f))'.
$$

The tests differentiate the Cartesian spinor for both hands and both polarizations using a nonzero vector potential. These are the current coefficients before the Maxwell adjustment.

## The part that reaches the surface as a magnetic dipole

Let $\gamma=2q^2/(ZDR)$ and $qR A_{\hat\phi}=s\,a_1(x)\sin\theta/x$. Maxwell's equation reduces to

$$
 -a_1''+(2/x^2+\gamma p)a_1=\gamma S,\qquad
 a_1=O(x^2)\text{ at }0,\quad a_1'(1)+a_1(1)=0.
$$

The finite-energy exterior is $a_1(1)/x$. The operator is positive, including the boundary term. Matching $A_{\hat\phi}=\mu_z\sin\theta/(4\pi Zr^2)$ gives $\mu_z/(qs/D)=8\pi a_1(1)/\gamma$. If $v$ solves $v''+4v'/x=\gamma pv$, $v(0)=1$, $v'(0)=0$, then $x^2v$ is the regular homogeneous solution and the Wronskian yields

$$
 \frac{\mu_z}{qs/D}=\frac{8\pi\int_0^1 x^2 v S\,dx}{3v(1)+v'(1)} .
$$

At vanishing feedback integrate by parts to obtain
$\mu_z/(qs/D)=1-\frac23\langle\sin^2 f\rangle_p$, with mean taken using $4\pi x^2p\,dx$. It lies between $1/3$ and $1$. The term arises from the sum of orbital and spin contributions. The sign is sensitive to $qs$ and is unchanged on reversing $h$ in this family.

| Core fraction $c$ | Zero feedback limit | $\gamma=0.1$ | $\gamma=1$ |
|---:|---:|---:|---:|
| 0.25 | 0.98938 | 0.98683 | 0.96464 |
| 0.50 | 0.92630 | 0.92403 | 0.90424 |
| 0.75 | 0.80325 | 0.80118 | 0.78318 |

These are ratios for imposed upper data. They are neither electron $g$ factors nor fitted material moments. Independent quadrature iterates the free inverse kernel $\min(x,t)^2/[3\max(x,t)]$ against $\gamma(S-pa_1)$ to check the Wronskian result.

## The return current

The uncorrected current is generally not conserved. Its divergence contains $hs\cos\theta\,[(x^2pf')'-p\sin(2f)]/x^2$ in scaled units. Introduce the azimuthal field $q R^2 B_{\hat\phi}=hs\,y(x)\sin\theta/x$. Ampère's equation gives a current in the meridional plane proportional to $(2y\cos\theta/x^2,-y'\sin\theta/x)$, with zero divergence identically. Substitution back into the curl of the potential gives

$$
 -(y'/p)'+(2/(p x^2)+\gamma)y=\gamma[(xg_\theta)'+g_r] .
$$

Take $y=x^2(1-x^2)^5 v=\omega v$. This removes singular endpoint behavior, gives regular fields at the center, and matches zero exterior azimuthal magnetic field. For a test function $w$, the weak form is

$$
 \int\frac{\omega^2}{p}v'w'
 +\int\left(34 x^2\omega/p(0)+\gamma\omega^2\right)vw
 =\gamma\int [g_r\omega w-xg_\theta(\omega w)'].
$$

Here $-(\omega'/p)'+2\omega/(px^2)=34x^2/p(0)$. The left side is strictly positive on nonzero regular functions. The code expands $v$ in shifted Jacobi polynomials and checks the energy identity. For $c=1/2,\gamma=0.1$, 18, 36 and 72 basis functions give quadratic forms 0.0099338849, 0.0099340000 and 0.0099340049. An independent grid with 8,192 intervals solves the original singular equation and agrees at the sampled radii. These checks assess a numerical projection, without a rigorous spectral error bound.

The calculation exhibits the two magnetic roles of this texture. The return field can keep information about the hand inside the core and envelope. The dipole that reaches the distant surface is determined by oriented current and radial structure. The [upper equation and support tests](detached_surface.md) show why solving the magnetic part does not yet make this particular excitation a stationary electron.
