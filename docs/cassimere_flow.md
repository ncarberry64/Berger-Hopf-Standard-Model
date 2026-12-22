# The same twist seen by the compact scalar modes

[Study](BHSM_SURFACE_FLOW.md) · [Metric response](compact_twist.md) · [Calculation](../src/bhsm/systems/cassimere_flow.py) · [Tests](../tests/test_systems_cassimere_flow.py) · [Separate obstacle force](surface_casimir.md)

## Preserve Norman's distinction

Project NightCrawler, *7x10 The Codex*, PDF pp. 95–96, section 6, equations 73–81, and PDF p. 136, section 7, equations 89–99, define **Cassimere** as the difference between the vacuum energy densities of a compact curved space and a matched flat space. The [boundary determinant](surface_casimir.md) instead changes the distance between objects and subtracts their separate responses. Both ask how allowed waves change. Their reference systems differ.

The scalar frequencies in that source, also given in *HARA / Supplementary_Materials_v1.0 / Supplementary_Materials_v1.0 / J fix.tex*, use $\lambda_n=n(n+2)/R^2$ with multiplicity $(n+1)^2$. For the present finite test take $c=\hbar=1$, external $k=0$, $\nu_n^2=\lambda_n(1+B\lambda_n)$, $B\ge0$ the historical dispersion coefficient. The zero mode has no azimuthal derivative. This is a separate scalar comparison. The [existing BHSM vacuum calculation](bhsm_quantum_effective_action_casimir_backreaction_v5_10.md) had a different, homogeneous determinant. Nothing here adds these modes to its energy ledger.

## Recover one matrix element by two paths

Place a test scalar on exactly the [same closed polar example](compact_twist.md) with $u=\sin\chi$, radius $R$, lapse one and zero direct normal-frame current. Assume the ordinary normal kinetic term, so the shift couples through $\omega\partial_\phi$. The two lowest $l=1$ radial functions have shape $u$ and $u\cos\chi$. Their normalization uses $u^2d\chi$. Write $I_j=\int_0^\pi u^j d\chi$ with $I_4=3\pi/8$. The rotation matrix element for $|m|=1$ is

$$
 U_{12}=\frac{\sqrt6}{I_4}\int_0^\pi u^4\cos\chi\,\omega\,d\chi
       =-\frac{\sqrt6}{5I_4}\int_0^\pi u^5\omega'\,d\chi.
$$

A rigid rotation contributes zero. Evaluate the second integral directly using $\omega'=-3\kappa[J_c-(2/3)Qa]/(4\pi R^3u^4)$. Alternatively, $Q=q u^3$ and Maxwell's equation imply $(Z/R)La=-Q\omega'/(4\pi)$. By self-adjointness and $L u^2=4u^2$,

$$
 \boxed{U_{12}=\frac{16\pi Z\sqrt6}{5 I_4 Rq}\int_0^\pi u^2a\,d\chi .}
$$

This is a relation between the scalar-mode mixing and a **weighted magnetic flux** on the same geometry. It requires nonzero $q$ and removal of any direct-current contribution to equation (1) of the [metric calculation](compact_twist.md). Its inversion fails when $q=0$ even though the geometry can still twist. The two paths give $0.39532101769680134$ in the stored orientation control. This is a first-order coefficient.

## The spectral effect has a different reversal law

In a real cosine and sine basis the two radial levels give two equal cross-pairs of oscillators. For each pair the shift couples through $\epsilon U_{12}(p_1 x_2-p_2 x_1)$ up to a choice of sign. Here $\epsilon$ tracks the strength of the perturbation. The characteristic squared frequencies have sum $\nu_1^2+\nu_2^2+2w^2$ and product $(\nu_1^2-w^2)(\nu_2^2-w^2)$ with $w=\epsilon U_{12}$. Expanding half the sum of all four positive frequencies at zero gives the energy coefficient

$$
 \Delta E^{(2)}_{12}=-\frac{(\nu_2-\nu_1)^2 U_{12}^2}
                                  {2\nu_1\nu_2(\nu_1+\nu_2)} .
$$

For $B=0$ it is about $-0.00418273$ in the comparison units. A direct Hamiltonian eigenvalue test confirms the coefficient. Reversing orientation flips the magnetic field and leaves this scalar term unchanged. A constant shift mixes only equal frequencies and has zero such correction. The test holds the spatial metric and lapse fixed. Terms from second-order changes in them, matter and the other modes are outside this coefficient.

## Why the full vacuum energy needs a subtraction

For the explicit leading twist $\omega=\Omega\cos\chi$, adjacent levels at the same $l,m$ have squared coupling

$$
 \Omega^2 m^2\frac{(n-l+1)(n+l+2)}{4(n+1)(n+2)} .
$$

To see this, the radial eigenfunctions are proportional to $u^l C_{n-l}^{l+1}(\cos\chi)$ by the radial Laplace equation. Multiplication by $x$ on $C_k^\alpha(x)$ has raising and lowering coefficients $(k+1)/[2(k+\alpha)]$ and $(k+2\alpha-1)/[2(k+\alpha)]$. The product of the two opposite matrix entries gives the squared normalized overlap. Summing over $m=-l,\ldots,l$ and $l=1,\ldots,n$ yields $\Omega^2 n(n+1)(n+2)(n+3)/72$. The real-pair formula already accounts for both $m$ signs. In the shell sum use **half** the all-sign weight with that formula.

For $B=0$ the unsubtracted contribution per adjacent shell pair grows as $-\Omega^2 Rn/576$. At fixed $B>0$ it tends to $-\Omega^2 R^2/(144\sqrt B)$. A finite set therefore demonstrates mode sensitivity but cannot determine the Cassimere density. A matched regularization, the flat response, all necessary local counterterms and their metric variation are still required. In the historical formula with a dimensionless multiplier, $\hbar c/R$ has units of energy. A density requires the spatial volume normalization or another dimensionful input. This study makes no conversion from that formula to an electron mass or a pressure at the parent poles.
