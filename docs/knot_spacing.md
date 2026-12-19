# Separation and orientation of two held Hopf profiles

[Interpretation and materials](BHSM_KNOT_SPACING.md) · [Calculation](../src/bhsm/systems/knot_spacing.py) · [Direct spatial quadrature](../tests/test_systems_knot_overlap.py) · [Spin and response tests](../tests/test_systems_knot_spacing.py)

Use the [flat magnetic seed](hopf_zero.md#can-a-field-gradient-define-the-local-boundary) and [its charge density](hopf_bending.md#use-the-actual-earlier-spinor-as-a-second-independent-test) with $|q|=1$, Maxwell stiffness $Z>0$ and fixed length $L$. This is a superposition of externally prescribed profiles in flat space. No linked relation between the two centers is imposed. Linking refers to the lines of each seed separately.

## A vector overlap, including the sense of twist

In dimensionless coordinates $r=(X-c_i)/L$ around center $c_i$ let the unit vector $n$ be the seed axis and $\sigma=\pm1$ its spatial hand. Put

$$
 B_{n,\sigma}(X)=\frac{12}{L^2}
 \frac{(1-r^2)n+2r(n\cdot r)+2\sigma\,n\times r}{(1+r^2)^3},
 \qquad \rho(X)=\frac{q}{\pi^2 L^3(1+r^2)^2}.
$$

Here $r^2=r\cdot r$. Reversing $n$ reverses the magnetic vector everywhere. Changing $\sigma$ reflects the twist. In this comparison neither operation changes charge. Each magnetic energy is $9\pi^2 Z/L$. The field energy of the sum minus the two single-field energies is $Z\int B_1\cdot B_2\,d^3X$. Define the normalized cross term $K$ by dividing this by $18\pi^2 Z/L$.

Take $L=1$ for the transform with kernel $e^{-ik\cdot r}$. For $p=|k|$ the Fourier transforms of $(1+r^2)^{-2}$ and $(1+r^2)^{-3}$ are $\pi^2 e^{-p}$ and $\pi^2(1+p)e^{-p}/4$. These follow by radial integration or by differentiating the transform of $(a^2+r^2)^{-1}$, $2\pi^2 e^{-ap}/p$, with respect to $a^2$. Differentiating in $k$ generates the coordinate factors. With $[v]_\times n=v\times n$ and $P=I-\hat k\hat k^T$,

$$
 \widehat B=6\pi^2 p e^{-p}(P+i\sigma[\hat k]_\times)n .
$$

The Hermitian matrices in parentheses have product zero for opposite hands and square to twice themselves for equal hands. Translation only multiplies by a scalar phase. Thus the integrated magnetic cross term vanishes for opposite hands at every spacing. Local fields can still overlap.

For equal hands, set $w=(c_1-c_2)/(2L)$, $u=|w|$, $x=u^2$. Substitute $t=2k$ in the unit-scale inverse transform. Let

$$
 J=\int e^{-|t|+it\cdot w}d^3t=\frac{8\pi}{(1+x)^2},\qquad
 D=\int |t|e^{-|t|+it\cdot w}d^3t=\frac{8\pi(3-x)}{(1+x)^3}.
$$

Then $K=n_1^T T n_2$ where

$$
 T=\frac{-I\Delta J+\nabla\nabla^T J+\sigma[\nabla D]_\times}{64\pi}
 =\frac{(1-2x)I+3ww^T+\sigma(x-5)[w]_\times/2}{(1+x)^4}.
$$

Swapping the two centers transposes $T$. Its rotationally scalar part is $\operatorname{tr}(T)/3=(1-x)/(1+x)^4$. Thus even a directional overlap can give the same scalar part at all bond directions with the same length. The tensor is a Maxwell integral. Equating it to a fitted exchange Hamiltonian would require a derivation of state, source work and coupling to the site axes.

## Which constraints make a preferred distance appear?

With equal axes along $w$, $K=(1+x)^{-3}$. With equal axes perpendicular to $w$,

$$
 K_\perp=\frac{1-2x}{(1+x)^4},\qquad
 \frac{d K_\perp}{dx}=\frac{6(x-1)}{(1+x)^5}.
$$

This magnetic term alone has a minimum at $x=1$, or $d=|c_1-c_2|=2L$. But for $w=e_z$, $n_1=e_x$, $n_2=e_x\cos\theta+e_y\sin\theta$ and $\sigma=1$, the angular derivative at $\theta=0$ is $+1/8$. The directions need support to stay there.

At fixed separation, minimize over $n_1$ first. The minimum is $-|T n_2|$. The longitudinal singular value is $(1+x)^{-3}$. In the perpendicular plane use

$$
 (1-2x)^2+x(x-5)^2/4=(1+x)^2(1+x/4).
$$

The two transverse singular values coincide and exceed the longitudinal one for $x>0$. Any local minimum in both axes must have $n_1=-T n_2/|T n_2|$ and $n_2$ in that transverse plane. This is because $T$ is invertible and the squared norm is a quadratic form on the unit sphere. These minimizing axes continue smoothly along any positive radial ray. The relaxed magnetic cross term is

$$
 K_{\min}=-\frac{\sqrt{1+x/4}}{(1+x)^3}.
$$

## Add the electric field of the same unit profiles

The density transform is $q e^{-L|k|}$ before translation. For like charges the electric cross energy is the integral of $e^{-2L|k|+ik\cdot(c_1-c_2)}/(Z|k|^2)$ with measure $d^3k/(2\pi)^3$. Radial integration yields $\arctan(u)/(4\pi^2 Z L u)$, with the continuous limit at zero. In magnetic units the combined relaxed cross energy is

$$
 H(x)=-\frac{\sqrt{4+x}}{2(1+x)^3}
 +\lambda\int_0^1\frac{dt}{1+xt^2},\qquad \lambda=\frac{1}{72\pi^4 Z^2}.
$$

Write $H'=A-\lambda B$ where

$$
 A=\frac{23+5x}{4\sqrt{4+x}(1+x)^4},\qquad
 B=\int_0^1\frac{t^2}{(1+xt^2)^2}\,dt .
$$

Logarithmic differentiation gives $A'/A<-3/(1+x)$, while $B'/B\ge-2/(1+x)$ by averaging the derivative of the log integrand. Hence $A/B$ decreases strictly from $69/8$ to zero, the latter since $B\ge1/[3(1+x)^2]$. For $0<\lambda<69/8$ the only positive stationary point is a maximum. For larger $\lambda$, including equality, the energy decreases for $x>0$. Opposite hands leave only the decreasing electric term.

**There is no local minimum at positive spacing with freely varying axes in this stored field energy.** Coincident centers need not be a permissible two-electron state. The result omits the cost of maintaining the profiles, possible constraints on spin, material and field relaxation, and exchange and correlation in a joint electronic state. In particular a field energy derivative without the appropriate sources is insufficient to infer a measured force.

## What if two electrons are sampled at the same point?

Use the positive-hand [seed spinor](hopf_zero.md) for each center. Its normalized local spinor is $U(r)\xi$, $U(r)=(1+i r\cdot\boldsymbol\sigma)/\sqrt{1+r^2}$ and $\xi^\dagger\boldsymbol\sigma\xi=n$. The local Bloch vector equals the seed field direction by the Pauli product. For equal incoming spin labels at the midpoint, the two local spinors are $U(-w)\xi$ and $U(w)\xi$. Their Gram determinant is

$$
 D_{\rm spin}=1-|\xi^\dagger U(-w)^\dagger U(w)\xi|^2
 =\frac{4|w\times n|^2}{(1+x)^2}.
$$

This is the local spin weight of an [antisymmetrized product](https://www1.udel.edu/pchem/C444/spLectures2011/qmmanyelec_v1_04212011.pdf#page=13) after factoring out the two spatial densities and before global normalization. It is zero for axial alignment and one for transverse alignment at $d=2L$. A normalized determinant of nonorthogonal orbitals also needs the inverse of $1-|\langle\psi_1,\psi_2\rangle|^2$ for distinct independent orbitals. Identical orbitals cannot be normalized this way. This test yields neither the probability of an exact point in a continuum nor the full pair distribution. It uses fermionic antisymmetry as input and does not derive it from the knot.
