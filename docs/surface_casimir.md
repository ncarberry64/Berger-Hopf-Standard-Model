# What passes through a surface, and what returns around it?

[Earlier BHSM pressure question](BHSM_BOUNDARY_SPECTRAL_PRESSURE_AND_CASIMIR_GATE_v11_2.md) · [Interval kernel](BHSM_BOUNDARY_TRIPLE_HEAT_SEMIGROUP_V14_65.md) · [Code](../src/bhsm/systems/surface_casimir.py) · [Tests](../tests/test_systems_surface_casimir.py)

A transparent obstacle leaves no separation-dependent force in this comparison. A partially reflecting one changes how disturbances return. A second route around the obstacles can oppose the contribution from the first route. **The calculation concerns the ordinary Casimir interaction between obstacles.** Norman’s *Cassimere* comparison in *The Codex*, §6, concerns a different subtraction between compact and flat backgrounds.

## What can be calculated from the existing kernel?

At inverse decay length $k>0$ take the archived zero-phase scalar interval matrix
$M(a)=k\begin{pmatrix}\coth ka&-\operatorname{csch}ka\\-\operatorname{csch}ka&\coth ka\end{pmatrix}$.
For a gap $a$ with an exterior half-line at each end, $K=M(a)+kI$. To allow a second return path of length $b$, use $K=M(a)+M(b)$ instead. These follow by adding outward fluxes at each common endpoint.

Insert **external test obstacles** $U=\operatorname{diag}(u,0)$ and $V=\operatorname{diag}(0,v)$, $u,v\ge0$, with dimensions of inverse length. These represent positive scalar delta potentials, as in [Shajesh and Schaden, §§III and V](https://arxiv.org/pdf/1103.3048#page=11). No change to the historical BHSM action is implied. Subtract the empty and individual-body contributions by forming

$$
 D=\frac{\det(K+U+V)\det K}{\det(K+U)\det(K+V)}
   =1-\frac{u v |G_{12}|^2}{(1+uG_{11})(1+vG_{22})},\qquad G=K^{-1}.
$$

For the open path $G_{11}=G_{22}=1/(2k)$ and $G_{12}=e^{-ka}/(2k)$. Hence

$$
 D=1-r_u r_v e^{-2ka},\qquad r_u=-\frac{u}{2k+u},\qquad
 -\partial_a\log D=-\frac{2k r_u r_v}{e^{2ka}-r_u r_v}.
$$

At real normal wave number $p$, continuity and a derivative jump $u\psi$ give reflection amplitude $u/(2ip-u)$ and transmission amplitude $2ip/(2ip-u)$. Their squared magnitudes sum to one. Continuing $p$ to $ik$ gives the amplitude above. The imaginary-frequency amplitudes are not probabilities. Either zero load makes $D=1$. Increasing either load at fixed positive partner increases the magnitude of the attraction.

For the second route, fix $L=a+b$ and set $z=2k\tanh(kL/2)$. Inverting $K$ gives

$$
 D=1-\frac{u v}{(z+u)(z+v)}
     \frac{\cosh^2(k(a-b)/2)}{\cosh^2(kL/2)} .
$$

The force coefficient $-\partial_a\log D$ at fixed $L$ has the sign of $a-b$. At equal lengths it vanishes even when $D<1$. As $b\to\infty$ the open result returns. This is a scalar comparison of two paths. Actual diffraction around a finite three-dimensional body requires its scattering operator. Independent checks assemble the full [four-vertex diamond](../src/bhsm/interface/completion/boundary_triple_heat_semigroup_v14_65.py), load two opposite vertices and differentiate the determinant ratio.

## Where the quantum input enters

For the open parallel-plane comparison supply the external zero-temperature vacuum measure. With imaginary frequency $\xi$, transverse wave vector $\mathbf k_\parallel$ and $k^2=\xi^2/c^2+|\mathbf k_\parallel|^2$, angular integration gives one isotropic scalar channel of the [scattering formula of Rahi et al., Eq. VI.13](https://arxiv.org/pdf/0908.2649#page=24),

$$
 \frac{E_{\rm int}}{A}=\frac{\hbar c}{4\pi^2}\int_0^\infty k^2\log D\,dk,\qquad
 P=-\partial_a(E_{\rm int}/A).
$$

Hold $u,v$ fixed under this derivative. At $ua=va=1$, the computed pressure is **6.16669%** of the ideal single-channel pressure. This fraction is specific to the test loads. Differentiating while preserving $ua,va$ would change both bodies. With perfect reflection the log series gives $E_{\rm int}/A=-\pi^2\hbar c/(1440a^3)$ per channel. Two ideal electromagnetic polarizations recover the earlier target $P=-\pi^2\hbar c/(240a^4)$. Real electromagnetic materials require their frequency and polarization responses.

The through-and-around picture supplies a question about transmission. Vacuum weighting and the physical obstacle spectrum are separate inputs. A classical steady flow alone does not derive this quantum pressure. The [existing homogeneous determinant](bhsm_quantum_effective_action_casimir_backreaction_v5_10.md) cannot replace that spectrum, and the same electromagnetic modes may be counted only once.
