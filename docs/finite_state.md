# A moving finite surface can keep a link and still lose its location

[Study](BHSM_FINITE_SURFACE.md) · [Earlier launch](flow_winding.md) · [Calculation](../src/bhsm/systems/finite_state.py) · [Independent tests](../tests/test_systems_finite_state.py)

**There is an exact screened example with the same relative winding through arbitrarily many changes of radius.** Its two electric currents match point by point. A relative displacement costs electric energy. Yet at least half of the winding in the construction lies where the probability is very small. The surrounding geometry must supply angular recoil and support against positive pressure.

The construction uses one occupied state and one orthogonal state subtracted from a populated reference in the same charged Dirac space. It prescribes the round metric and real mass, holds the neutral sector fixed and retains the common Maxwell interaction. The relative degree belongs to the occupied state. This is a different preparation from the [crossing](knot_formation.md). It does not derive that preparation's late-time evolution.

## Screen the current without truncating the local equations

Use $d\tau=dt_{\rm proper}/R$, $V=2\pi^2R^3$, $\mu=mR$, and the [round spinors](bubble_transport.md) $U_\pm\xi_h$ with $h=\pm1$ the axial spin sign. The two Pauli spaces are the rest components $(X,Y,Z_r)$ and spatial spin $\boldsymbol\sigma$. The factor $V^{-1/2}$ removes the volume term of the [moving Dirac equation](slice_stress.md). At zero electromagnetic potential the rest coefficients on the two spatial signs obey
$$
 i\alpha_\pm'=H_\pm\alpha_\pm,\qquad H_\pm=\pm k X+\mu Z_r,\qquad k=3/2 .
$$
Take a unit solution $\alpha=(a,b)^T$ on the positive spatial sign and $\beta=X\alpha^*$ on the negative sign. This solves the second equation because $H_-X=-XH_+$. With $p=(1+d)/2$ and $-1<d<1$ take
$$
 \sqrt V\,\psi=\sqrt p\,\alpha\otimes U_+\xi_+
                    +\sqrt{1-p}\,\beta\otimes U_-\xi_+ .
$$
In the [four-coefficient order](flow_winding.md#what-crosses-and-what-responds), this is $(u,v,w,t)=(\sqrt p\,a,\sqrt{1-p}\,b^*,\sqrt p\,b,\sqrt{1-p}\,a^*)$. Use $(w^*,t^*,-u^*,-v^*)$ on $\xi_-$ for the deficit. Each of its rest coefficients is obtained by $iY$ times conjugation. The traceless real $H_\pm$ preserve this relation. Opposite spin signs and orthogonal spatial eigenspaces give orthogonal legs of unit norm.

Locally the deficit spinor is $(iY\otimes(-i\sigma_y))\psi^*$ since $U_\pm$ commute with spatial spin reversal. This map preserves the norm and the expectation of each $X\otimes\sigma_i$, because each Pauli factor changes sign. Thus the signed four-current is **exactly zero everywhere**. With vanishing free Maxwell data, zero field solves the full intrinsic Maxwell equation. The free evolution above is consequently exact in this control. Each leg separately obeys local continuity including the changing volume. No projection of a nonzero potential or longitudinal current is involved.

The subtraction requires a reference actually able to supply this orthogonal state. Complex conjugation is a way of choosing that state, not a second count of Dirac data. The construction mixes positive and negative energies and does not impose a vacuum spectral restriction. A positive-energy-only preparation would require a new argument.

## How much change of geometry can it tolerate?

Write $(x,y,z)=\alpha^\dagger(X,Y,Z_r)\alpha$. The upper and lower spatial-sign gaps are
$$
 |u|^2-|v|^2=(d+z)/2,\qquad |w|^2-|t|^2=(d-z)/2.
$$
For $z<-|d|$ the upper degree is $-1$ in the plus frame, and the lower degree is zero. Each column's minimum norm times $\sqrt V$ is at least $(|z|-|d|)/2$ because the sum of its two coefficient magnitudes is at most one by Cauchy–Schwarz. These are conditions on the evolving spinor, independent of a radius ansatz.

Here is one sufficient family of motions, with no mass or size fit. Let $\mu_0=mR_0$ be the saved [electron control](../artifacts/systems/flow_support.json), $E_0=\sqrt{k^2+\mu_0^2}$ and
$$
 R=R_0(1+\epsilon\sin^2\pi\tau),\qquad 0\le\epsilon\le1/8,\qquad d=-\mu_0/(2E_0).
$$
Use the negative Floquet axis of the positive spatial sign. Explicitly the one-period propagator is $U(1)=A I-i\mathbf b\cdot\boldsymbol\sigma_r$ in the rest space. Start $\alpha$ on the axis $-\mathbf b/|\mathbf b|$. The period of one in conformal time avoids degeneracy of the constant-radius phases. The following proof controls all cycles, without assuming slow motion.

Put $\mathbf n=(k,0,\mu_0)/E_0$. By integrating the evolution against the constant-radius propagator, the operator norm difference up to any time in the first period is at most $\eta=\mu_0\epsilon/2$. For two unit quaternions this norm equals Euclidean distance in four coordinates. Thus $|\mathbf b-\mathbf n\sin E_0|\le\eta$ and $|\mathbf b/|\mathbf b|-\mathbf n|\le2\eta/\sin E_0$. Evolving the same input by two such propagators changes its Bloch vector by at most $2\eta$, using trace distance of pure states. The constant Hamiltonian rotates about $\mathbf n$. The exact state therefore obeys
$$
 |(x,y,z)+\mathbf n|\le\mu_0\epsilon(1+1/\sin E_0)<0.252\mu_0 .
$$
For the saved $0<\mu_0<1/2000$, $1.5<E_0<1.501$, $\sin E_0>0.99$. It follows that $0.414\mu_0<-z<0.92\mu_0$, $x<-0.99$, and each rescaled column norm exceeds $\mu_0/25$. The one-period eigenvector returns up to phase, so the bound holds indefinitely. The nonzero margin also allows a small initial angular error in this screened family since unitary evolution preserves Bloch distances for a common $H_+$.

Let $A=\cos\lambda$, $|\mathbf b|=\sin\lambda>0$. The two rest vectors return with phases $e^{i\lambda},e^{-i\lambda}$, reversed on the deficit. This is a spatial return up to the active rotation by $-2\lambda$ in the plane of the embedding coordinates $\cos\chi,\sin\chi\cos\theta$. Its infinitesimal Killing field is $K_0$ of the [earlier calculation](flow_winding.md#what-crosses-and-what-responds). The spinorial generator has eigenvalue $\pm h/2$ on $U_\pm\xi_h$. At the north pole $K_0$ points along the third axis and its antisymmetric derivative vanishes. The Killing spinor equation there gives $-i\nabla_{K_0}=\pm\sigma_z/2$ on the unit sphere. The spin lift of this isometry preserves the Killing spinor equation and the value at that point determines the entire solution. Together these facts give the claimed phases.

## Electric contact and a direct displacement test

Each leg's probability times $V$ is $1+C\cos\chi+D\sin\chi\cos\theta$ with
$$
 C+iD=2\sqrt{1-d^2}\,(ab)^*,\qquad L^2=C^2+D^2=(1-d^2)(1-z^2).
$$
For the deficit multiply both negative spatial coefficients by $e^{i\delta}$. Its $C+iD$ is then multiplied by $e^{-i\delta}$. This is a relative isometry up to a constant phase. It preserves normalization and contact at zero normal gap. Its transverse current coefficients stay unchanged. For the initial data solve Gauss's law on the entire sphere. The first harmonic has eigenvalue 3 and mean square $1/4$ for a unit dipole. With $g=q^2/(\pi^2 Z)$ the initial field cost follows from the signed density difference,
$$
 R U_E(\delta)=\frac{g L^2}{24}(1-\cos\delta),\qquad
 R U_E''(0)=\frac{gL^2}{24}>\frac{g(1-\mu_0^2)^2}{24}.
$$
The energy derivative is for an angle at a specified time. The varying $L^2$ and the factor $1/R$ both enter in physical units. This tests contact even under perfect screening. Finite slip makes Maxwell feedback necessary. The unperturbed solution does not establish stability against such slip.

## Locate the degree on the charge distribution

In the smooth plus frame set $W=U_+^\dagger U_-$. Remove the constant phases of $a,b$ separately from the two rest columns at each time. The shifted unit column $e^{-i\arg(ab)}W\xi_+$ has a unique $SU(2)$ completion $Q=\cos\vartheta\, I+i\boldsymbol\sigma\cdot\hat n\sin\vartheta$. Its scalar part $\cos\vartheta$ is the direction of the density dipole, so $V|\psi|^2=1+L\cos\vartheta$. This is a rotated unit sphere coordinate with the same degree $-1$ as $W$.

The two column completions are normalized matrices $A_j I+B_j Q$, with $(A_u,A_w)=\sqrt p(|a|,|b|)$ and $(B_u,B_w)=\sqrt{1-p}(|b|,|a|)$. The relative product, lower inverse times upper, is therefore a rotation about $\hat n$ through the group angle
$$
 F=\operatorname{atan2}\left(-z\sqrt{p(1-p)}\sin\vartheta,
                         |ab|+\sqrt{p(1-p)}\cos\vartheta\right).
$$
Since $\sqrt{p(1-p)}>|ab|$ and $z<0$, $F$ increases strictly from 0 to $\pi$. The absolute degree measure after angular integration in this gauge is $(2/\pi)\sin^2 F\,dF$. Half lies at $F\ge\pi/2$. That region is a cap about the density minimum with angular radius
$$
 \ell=\arcsin\sqrt{\frac{z^2-d^2}{1-d^2}}<\mu_0 .
$$
On the cap $V|\psi|^2\le z^2$. Its occupied probability is below $2\mu_0^5/9<3.92\,10^{-18}$ by integrating $(2/\pi)\sin^2\vartheta\,d\vartheta$ and using $\pi>3$. This calculation uses the specified rest decomposition and zero-potential gauge. The degree integral describes the relative orientation map. It is distinct from a density of electric charge. In particular a constant global winding does not establish a knot centered on the charged core.

## Which stresses still have to be balanced?

Apply the [symmetric Dirac stress](slice_stress.md#local-tensor-at-the-lowest-level) to the two modes and subtract the reference. The momentum is resolved in the two Killing fields $K_0,K_\phi$ from the earlier calculation. In an orthonormal frame the signed densities are
$$
 T^{00}=E/V,\qquad T^{ij}=\delta_{ij}\Pi/(3V),\qquad
 \mathbf T^{0}=\frac{2}{RV}(d K_0+K_\phi),\qquad
 RE=2d(kx+\mu z),\qquad R\Pi=2dkx .
$$
For the energy, the opposite signs of $k$ cancel in the cross term and $\alpha^\dagger Z_r X\alpha^*=0$ by antisymmetry. The spatial Killing derivatives are $\pm i\sigma_i/(2R)$, so the two signs cancel in the symmetric cross stress. In the momentum, the spatial derivative similarly cancels the cross term and the time derivative uses $H_+ X+X H_-=0$. The diagonal spatial-spin directions are $K_0\pm K_\phi$. The two derivative terms give $(1/2+k)/2=1$ per sign before subtraction. Terms from volume dilution and extrinsic curvature cancel in the real symmetric tensor. The deficit reverses the stress on each mode, doubling the signed values.

Consequently $dE/d\tau=-\Pi\,d\log R/d\tau$ for fixed mass. The work over a radius period vanishes, while $0.98\mu_0<R\Pi<\mu_0$ at every instant. A freely varied scale would still need the opposite work or a dynamical reaction from the parent. The integrated angular momenta along $K_0,K_\phi$ are $d,1$ because each field has mean squared norm $1/2$. A closed solution must compensate them. Adding a separate pair with the opposite spin cancels the momentum and doubles the pressure. No such pair is assumed. The round metric and common mass here are prescribed controls. Determining them from the same matter that carries the stress, and matching that matter to both parent caps, remain open.
