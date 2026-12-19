# Alexander Novickis’s Hopf soliton and the BHSM electron

[BHSM coupling study](BHSM_KNOT_COUPLING.md) · [Material constraints](BHSM_MATERIALS.md) · [Comparison and PDF digests](../src/bhsm/systems/novickis_comparison.py) · [Tests](../tests/test_systems_novickis_comparison.py)

**The closest agreement is the idea that a particle can be a persistent pattern of linked field lines.** In [Novickis’s account of the fibers](https://zenodo.org/records/21000088) the soliton and the organization of the field describe the same object. Norman’s knot proposal similarly directs attention to what is linked and how the surroundings respond. A useful distinction in both projects is whether the lines are level sets of an internal direction, magnetic field lines or actual paths of moving charge.

The [author’s publications page](https://www.circuit-design.space/publications/) links to older editions. This comparison uses **[Paper I, version 63, 25 September 2026](https://zenodo.org/records/22966145)**, [the gauged model, 27 June 2026](https://zenodo.org/records/20963184), [Paper XIII, 17 April 2026](https://zenodo.org/records/19625984) and [Paper XCI, version 7, 28 August 2026](https://zenodo.org/records/22136864). Page numbers refer to those deposited PDFs. These are the author’s proposals. Below we test specific equations independently. No parameters or physical claims are transferred to BHSM.

## Linking and electric charge

For a unit two-component lift $z$, define $n=z^\dagger\boldsymbol\sigma z$, $b=-iz^\dagger dz$ and $\Omega_{\mu\nu}=n\cdot(\partial_\mu n\times\partial_\nu n)$. The linking number on a closed three-sphere is

$$
 H=\frac{1}{4\pi^2}\int b\wedge db
   =\frac{1}{16\pi^2}\int A_H\wedge dA_H,\qquad A_H=2b,\quad dA_H=\Omega .
$$

[Paper I, p. 10, Eq. (3.1)](https://zenodo.org/records/22966145/files/Toroidal_Electron_Full_Paper.pdf?download=1#page=10) gives both normalizations. The sign depends on orientation. A fixed sector obstructs smooth unwinding with the boundary held fixed. Rescaling within it still changes the energy. The proposed positive two-term balance $aR+b_4/R$ gives a minimum at $\sqrt{b_4/a}$ for this one dilation if both coefficients are positive. It does not prove stability against other perturbations. Paper I, pp. 1 and 47–49, discusses the incomplete constrained minimization and the assumed overall scale.

In [Eq. (4.1), pp. 14–15](https://zenodo.org/records/22966145/files/Toroidal_Electron_Full_Paper.pdf?download=1#page=14) Novickis assigns $Q=eH$, with $H=-1$ for the electron there. He explicitly calls the assignment a postulate. For a static $n$, $\Omega_{0i}=0$, so the electric flux of that curvature is zero even for $|H|=1$. A globally smooth lift also has zero magnetic monopole flux. The Abelian gauge field $C_\mu$ of the Cho–Faddeev–Niemi decomposition can have independent sources. Paper I, [Eq. (12.8), p. 30](https://zenodo.org/records/22966145/files/Toroidal_Electron_Full_Paper.pdf?download=1#page=30), presents a stronger claim for the total charge. Its [status table on p. 49](https://zenodo.org/records/22966145/files/Toroidal_Electron_Full_Paper.pdf?download=1#page=49) retains the postulate and the missing current derivation. BHSM must still show which physical current supplies Gauss’s law.

## Check the proposed electromagnetic field

[Paper I, pp. 28–29, Eqs. (12.1–12.4)](https://zenodo.org/records/22966145/files/Toroidal_Electron_Full_Paper.pdf?download=1#page=28) makes two checks possible.

1. **Normalization.** Put $z=(\cos(\theta/2),e^{i\phi}\sin(\theta/2))$. Then $b=\sin^2(\theta/2)d\phi$ and $db=\tfrac12\sin\theta\,d\theta\wedge d\phi=\Omega/2$. Equation (12.2) misses the half for the choice in (12.1). The earlier Eq. (3.1) convention is consistent. Also, any smooth pullback of a two-form from a two-dimensional target satisfies $\Omega\wedge\Omega=0$, since the target has no four-form. This implies $\mathbf E\cdot\mathbf B=0$ if that pullback alone is the electromagnetic field. The stronger nonzero dot product discussed on p. 28 needs another contribution. The other invariant $B^2-E^2$ can still be nonzero.
2. **Propagation.** Near constant $n$, use small transverse components $u,v$ and $n_3=\sqrt{1-u^2-v^2}$. The curvature starts at $du\wedge dv$, quadratic in amplitude. At first order its Maxwell equations therefore hold trivially. At the first nonzero order choose $u=\epsilon\sin(t-x)$ and $v=\epsilon\sin(t-y)$. Both satisfy the linear scalar wave equation. The curvature is closed, yet $\sum_i\partial_i\Omega_{0i}=\epsilon^2\sin(y-x)$ at this order. At $x=0,y=\pi/2$ this equals $\epsilon^2$. The scalar waves alone do not imply the source-free Maxwell equation (12.4a). A separate Maxwell field can obey its own equation.

## Which phase couples?

The [gauged model, pp. 11–12, Eqs. (6.1–6.8)](https://zenodo.org/records/20963184/files/The%20Gauged%20Faddeev-Niemi%20Soliton%20-%20g-Factor%20and%20Magnetic%20Moment.pdf?download=1#page=11) takes $Dz=(d-iea)z$. Both components have the same electromagnetic weight. For weights $w_1,w_2$, the planar component $n_1+i n_2=2\bar z_1z_2$ has weight $w_2-w_1$. With a common phase the induced derivative of $n$ is just $dn$, by the product rule. Consequently the quartic term built from that derivative cannot supply an independent gauge current. [Samoilenka and Shnir, p. 4, Eqs. (3–4)](https://arxiv.org/pdf/1806.00604#page=4) instead gauge a rotation of the target, charging the planar component. That requires a relative phase. It is a different physical choice.

For the unprojected kinetic term in Eq. (6.4) one has componentwise

$$
 |Dz|^2=\tfrac14|dn|^2+|b-ea|^2.
$$

The last term couples to the mismatch of the two connections. If one projects using $1-zz^\dagger$, that term disappears. If retained with the unit norm everywhere and a positive kinetic coefficient, it gives screening. For time-independent $z$ with no other source, the electrostatic equation in the positive static energy convention is $(-\Delta+\kappa_2 e^2)a_0=0$. Multiplication by $a_0$ and integration for smooth decaying fields gives $a_0=0$. An applied potential, independent matter, a time-dependent phase or different asymptotics changes this problem.

There is also an exact test of Eq. (6.5). On $S^3$ choose a smooth electromagnetic potential $ea=tA_H$. Its curvature is exact, so every closed two-surface has zero net magnetic flux. Using the induced derivative above, the shifted integral in that equation becomes

$$
 H_{\rm shifted}=\frac1{16\pi^2}\int(A_H-ea)\wedge(\Omega-e\,da)=(1-t)^2H .
$$

At $H=1$ and $t=0,1/2,1$ the results are $1,1/4,0$. The direction $n$ never changes. Zero monopole flux therefore cannot justify identifying this integral with the original integer. This tests the expression off shell, without assuming that all three potentials solve the dynamical equations.

## Can a topological current directly source Maxwell?

[Paper XIII, Appendix A.5, p. 42, Eq. (A.13)](https://zenodo.org/records/19625984/files/Antenna_Impedance.pdf?download=1#page=42) uses a helicity current. In Berry normalization write its three-form as $J_H=b\wedge db/(4\pi^2)$. It is closed since $db\wedge db=0$. Under $b\to b+d\chi$ the local change is $d(\chi\,db)/(4\pi^2)$. Integration on a closed slice removes it. Coupling $a\wedge J_H$ to a spatially varying probe leaves a bulk term proportional to $\chi\,da\wedge db$ in addition to a boundary term.

A local witness uses a periodic cube of side $2\pi$ with $z=(\sqrt{1-f},e^{iy}\sqrt f)$, $f=(1+d\sin x)/2$, $0<d<1$, and $\chi=\sin z_{\rm coord}$. Then $b=f\,dy$. The density change times $4\pi^2$ is $d\cos x\cos z_{\rm coord}/2$. Its mean is zero. Weighting by a probe potential $\cos x\cos z_{\rm coord}$ gives mean $d/8$, or $1/16$ at $d=1/2$. The integrated label survives while the response of a local probe depends on the lift. A separate gauge-invariant source prescription is necessary.

## A material test that distinguishes one and two gradients

[Paper XCI, p. 10, Eqs. (3.7–3.9)](https://zenodo.org/records/22136864/files/Condensed%20Matter%20Analogs%20of%20Hopf%20Vacuum%20Solitons.pdf?download=1#page=10) distinguishes parity-even Skyrme stabilization from the chiral Dzyaloshinskii–Moriya interaction. In three dimensions their dilation powers are $R^{-1}$ and $R^2$ respectively. Pages 29–30 use graphene’s Dirac cones as an analogy and propose measuring forces between textures. A signed chiral response of the host can distinguish handedness even if the isolated parity-even energy gives equal magnitudes. The [earlier material tests](BHSM_MATERIALS.md) require orientation, site and preparation information. They do not supply either coefficient.

The sign of a proposed stabilizer matters. [Paper XCI, p. 24, Eq. (6.1)](https://zenodo.org/records/22136864/files/Condensed%20Matter%20Analogs%20of%20Hopf%20Vacuum%20Solitons.pdf?download=1#page=24) proposes a negative quartic correction to spin-spiral dispersion. [Rybakov et al., PDF p. 4, Eq. (4)](https://uu.diva-portal.org/smash/get/diva2%3A1716540/FULLTEXT01.pdf#page=4) warn that a negative coefficient makes that truncated continuum dispersion unbounded at high wave number. Higher orders or lattice physics can alter this conclusion. More directly, any single spiral $n=n(\mathbf k\cdot\mathbf r)$ has parallel spatial derivatives, hence $\Omega_{ij}=0$ exactly. Its dispersion cannot identify the Skyrme coefficient of $\Omega_{ij}\Omega_{ij}$.

To test a two-term comparison, impose the periodic texture

$$
 n=(\sin(px)\cos(qy),\sin(px)\sin(qy),\cos(px)),\qquad p,q>0 .
$$

Then $\Omega_{xy}=pq\sin(px)$. In fixed units the full-period mean energy density for $\kappa_2|\nabla n|^2/2+\kappa_4\sum_{ij}\Omega_{ij}^2/4$ is
$\mathcal E(p,q)=\kappa_2(p^2+q^2/2)/2+\kappa_4p^2q^2/4$. With all host conditions fixed, take four measurements and form

$$
 \mathcal E(p,q)-\mathcal E(p,s)-\mathcal E(r,q)+\mathcal E(r,s)
 =\tfrac14\kappa_4(p^2-r^2)(q^2-s^2).
$$

The [tests](../tests/test_systems_novickis_comparison.py) recover $5$ from a synthetic $\kappa_4=5$ at $(p,r,q,s)=(2,1,3,1)$ with $\kappa_2=3$. A separate $|\nabla n|^4$ term gives a mixed signal too. Thus this experiment isolates a mixed gradient response only under the stated hypotheses. The texture tests local curvature and does not establish nonzero three-dimensional linking. A convincing material comparison needs a resolved direction field, additional texture shapes to distinguish the quartic terms, controlled boundaries, and independent current and force measurements. Neither a scalar gap map nor a stationary Hopf label provides that full information.
