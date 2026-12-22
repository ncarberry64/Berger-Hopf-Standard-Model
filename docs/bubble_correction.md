# How the magnetic field changes the shape of the circulating state

[Bubble study](BHSM_BUBBLE.md) · [Starting pair](bubble_transport.md) · [Calculation](../src/bhsm/systems/bubble_correction.py) · [Direct derivatives and integrals](../tests/test_systems_bubble_correction.py)

**Keeping the spinors rigid gives the wrong sign for the first change in separated charge.** Allowing two extra spatial profiles removes the leading stationary residual. The circulating state then holds slightly less separated charge than it held without the fields. A localized, mechanically stable bubble would have to pass additional tests.

## Solve the first stationary equation

Keep the round metric, constant mass and no applied magnetic field. Multiply the self-potential in the Dirac equation by a bookkeeping parameter $\epsilon$. Maxwell's equations are linear in the sources on this metric. The free current fixes the potential used at order $\epsilon$. Its correction from the changed current enters the spinor equation at order $\epsilon^2$. We solve through order $\epsilon$ and give coefficients at the saved scales. No convergence to $\epsilon=1$ is assumed.

Use the [transport notation](bubble_transport.md), $E=\sqrt{k^2+\mu^2}$, $k=3/2$, $x=k/E$, $h=\mu/E$, $H_0=kX+\mu Z_{\rm P}$, $r=H_0/E$ and $q^2=1$. The dimensionless field multiplication is

$$
 U=v c-g s u\sin\theta\,\alpha_\phi,\qquad
 v=h/(3\pi^2 Z),\qquad g=x/(4\pi^2 Z).
$$

Here $\alpha_\phi$ is the orthonormal azimuthal matrix. Put $F=(N,S)$ and $K=s\cos\theta\,\sigma_r-1/3$, using $K$ on each rest component. Introduce two column pairs

$$
 C=((c-1/4)N,(c+1/4)S),\qquad
 L=((1-c)K N,(1+c)K S).
$$

Their integrated Gram matrices are $3/16$ and $1/6$ times the identity. Cross Gram matrices between $F,C,L$ vanish. Use $\langle c^2\rangle=1/4$, the angular mean of $\xi^\dagger K\xi$ being zero, and the angular mean of $\xi^\dagger K^2\xi$ being $2/9$.

In the radially parallel Cartesian frame,
$R D=-i\sigma_r[\partial_\chi+(c-1-\sigma\cdot\mathbf L)/u]$ with $\mathbf L$ the orbital angular momentum on the two-sphere. On $\xi,\sigma_r\xi,K\xi,\sigma_r K\xi$ the $\sigma\cdot\mathbf L$ eigenvalues are $0,-2,-3,1$, by differentiating the unit radial vector. The three pairs are preserved by the free Dirac operator, with matrices $H_i=k_i X+\mu Z_{\rm P}$, $k_i=3/2,5/2,-5/2$. Direct multiplication gives the entire forcing

$$
 UF=F U_0+C U_C+L U_L,\qquad
 U_0=vZ_{\rm P}/4-gX/2,\quad
 U_C=v\mathbf1+(2g/3)Z_{\rm P}X,\quad U_L=g X .
$$

For example $s\sin\theta\,\sigma_\phi\xi=i\sigma_r(2/3-K)\xi$. The $L$ term supplies the angular dependence missed by a spherical amplitude. The two off-subspace squared norms sum to $3v^2/16+g^2/4$, the earlier residual.

Write $F_\epsilon=F+\epsilon(C T_C+L T_L)$. Since $H_i^2-H_0^2=4\,\mathbf1$ on the two extra pairs, each displaced component has a unique solution,

$$
 H_i T_i-T_i H_0=-U_i,\qquad
 T_i=-(H_i U_i+U_i H_0)/4,\qquad
 T_C=(g/6-\mu v/2)Z_{\rm P}-vX,\quad T_L=g\mathbf1/4 .
$$

Consequently the full Dirac operator maps $F_\epsilon$ to $F_\epsilon(H_0+\epsilon U_0)$ through first order. The columns stay orthonormal through that order. Use the signed positive and negative eigenprojector difference of the resulting matrix. Its variation is $\delta r=\delta x X+\delta h Z_{\rm P}$ where

$$
 \delta h=x(xv/4+hg/2)/E,\qquad
 \delta x=-h(xv/4+hg/2)/E .
$$

The rigid two-state approximation includes only this last rotation of occupations.

## Return to the observable at each point

Compute charge and current from $F_\epsilon(r+\epsilon\delta r)F_\epsilon^\dagger$. With $M=T_Cr$, the diagonal entries coincide and the off-diagonal entries have opposite signs. The $C$ terms add $3M_{11}/2$ to the separation coefficient and $-M_{12}/2$ to the loop coefficient, with indices starting at 1. In the $L$ density terms the two diagonal contributions carry equal weights $1-c^2$ and opposite signs. The real azimuthal matrix element with $K$ is $-1/3$ times the original one. Radial and meridional matrix elements give zero real contribution. Thus through first order

$$
 \rho=\frac{2q}{V}(h+\epsilon\,\delta h_{\rm loc})c,\qquad
 j_{\hat\phi}=\frac{2qs}{V}(x+\epsilon\,\delta x_{\rm loc})u\sin\theta,
 \qquad j_{\hat r}=j_{\hat\theta}=0,
$$

$$
 \begin{aligned}
 \delta h_{\rm loc}
 &=\delta h+3M_{11}/2
 =\frac{h}{\pi^2 Z}\left[\frac{5x^2}{24E}-\frac{7x}{16}-\frac{\mu h}{4}\right],\\
 \delta x_{\rm loc}&=\delta x-M_{12}/2-gx/6
 =\delta x-gx/4-vh/8 .
 \end{aligned}
$$

Since $0<x\le1$ and $E\ge3/2$, the bracket is strictly negative. At any positive mass and field stiffness $\delta h>0$ while $\delta h_{\rm loc}<0$. At zero mass both vanish. The loop coefficient decreases for either spin orientation. These are signs of derivatives at zero loading. Substituting these coefficients into Gauss and the axial Maxwell equation gives the corresponding field changes without another radial source.

| Northern charge divided by the signed unit $q$ | Saved scales |
|---|---:|
| Free aligned pair | 0.000126174241 |
| Rigid pair with fields, solved inside the projection | 0.000126285312 |
| Pair allowed to change shape, through first order | 0.000125935648 |

The last two rows use different approximations. The sign test compares their derivatives at zero loading. The field-driven correction to the loop coefficient is about $-0.000395786$. A small angular correction matters even if a charge or current plot keeps its previous shape. Higher orders, time-dependent perturbations, constraints on the reference state and the responding geometry remain open.
