# What part of the gravitational source does one lepton supply?

A normalized lowest spatial mode gives a local energy, pressure and directed momentum density. Its electric current and its momentum density can differ even in where they vanish. This difference matters on a closed spatial slice. A charge-balanced variation can still fail the momentum constraint.

The calculation uses the [intrinsic lepton action](../theory/ae31_c2_intrinsic_m4_lepton_action.md), [round-slice spectrum](../theory/ae31_c2_lr_susceptibility_factorization.md) and [earlier charged comparison](systems_charged.md). It is the finite state-dependent, minimally coupled Dirac contribution on a regular interior slice. The [full action](../theory/ae4_stratified_dirac_zeta_induced_owner.md) still needs a state, interactions, matching, the remaining stress and a metric solution. A single occupied mode here is a test of the source operator.

## From one normalized occupation to energy and pressure

Use $c=\hbar=1$, proper time, a homogeneous real $v>0$, $m=g v$ with $g=Y_f/\sqrt 2$, radius $R$, volume $V=2\pi^2R^3$ and $H=\dot R/R$. The slice rescaling by $R^{3/2}$ removes the volume connection from the mode equation. In a fixed oriented frame set

$$
h=mX+pZ,\qquad p=s(n+3/2)/R,\qquad s=\pm1.
$$

Write $X,Y,Z$ for Pauli matrices on the two chiral components. A trace-one occupation $\rho$ has components $(x,y,z)=\mathrm{Tr}\,\rho(X,Y,Z)$. Positivity requires $x^2+y^2+z^2\le1$. Use a common parent, clock, frame and subtraction when comparing states. For the earlier covariance convention $C=\langle\psi\psi^\dagger\rangle$ the occupation is $I-C$. Take **differences after evaluating both occupations**. The conjugate copy of the same Dirac data contributes no second independent count.

In lapse $N$, the reduced action contains $-N h$ between canonically normalized spinors. Varying $N$, $\log R$ and $m$ at fixed canonical data gives the energy, integrated spatial stress trace and integrated scalar density

$$
E=mx+pz,\qquad \Pi=3V P=pz,\qquad S=x .
$$

Here $P$ means the volume average of one third of the spatial trace. This follows also from $-\partial_{\log R} h=pZ$. For general $n$ further angular data are needed for an individual local tensor. Complete isotropic multiplets allow division by $V$ after summing. The Lorentz trace in signature $(+---)$ integrates to $E-\Pi=m x$.

The [implementation](../src/bhsm/systems/slice_stress.py) returns `energy`, `trace` and `mass_source` in these units. A state change and an operator change must both enter

$$
\delta E=x\delta m+m\delta x+z\delta p+p\delta z,\qquad
\delta\Pi=z\delta p+p\delta z,\qquad \delta S=\delta x .
$$

For a fixed signed harmonic $\delta p=-p\,\delta\log R$. To differentiate a density include the volume term, e.g. $V\delta(E/V)=\delta E-3E\,\delta\log R$. Differentiating only the normalized matrix element misses it.

## Local tensor at the lowest level

Choose a normalized Killing spinor $\chi$ with $\nabla_i^{(3)}\chi=i s\sigma_i\chi/(2R)$ in the proper spatial frame. The spin matrices $\sigma_i$ act on the independent spin index. Define $K_i=V\chi^\dagger\sigma_i\chi$. The spinor has constant norm $1/\sqrt V$. Pauli multiplication gives $\sigma\cdot K\,\chi=\chi$, $|K|=1$ and $\nabla_i^{(3)} K_j=(s/R)\epsilon_{ijk}K_k$.

Take $\alpha^i=Z\otimes\sigma_i$, $\beta=X\otimes I$. For the spatially homogeneous background, in a nonrotating orthonormal frame the covariant derivatives on this product mode act as

$$
\nabla_0=-3H/2-i h,\qquad
\nabla_i=i s(I\otimes\sigma_i)/(2R)+H\alpha^i/2 .
$$

The symmetric on-shell tensor from metric variation of the canonical action is

$$
T^{ab}_D=\frac{i}{4}\bar\psi
 \left(\gamma^a\overleftrightarrow{\nabla^b}+
       \gamma^b\overleftrightarrow{\nabla^a}\right)\psi .
$$

The terms in $H$ cancel in the symmetric bilinear. The two spatial contributions use the Pauli anticommutator. In the momentum density the spatial derivative contributes $s/(4R)$ along $K$ and the time derivative contributes $p/2$ because $\{h,Z\}=2pI$. Thus, for $p=3s/(2R)$,

$$
V T_D^{00}=E,\qquad V T_D^{ij}=\tfrac13\Pi\delta^{ij},\qquad
V T_D^{0i}=\frac{2p}{3}K_i .
$$

The code's `flux` and `d_flux` are the coefficient $2p/3$ and its variation for fixed spin orientation **only at this lowest level**. Changing the spin direction requires also differentiating $K$. A signed sum of occupations scales the flux with their net trace on this spinor. Equal occupation of the two opposite spin orientations gives zero flux. For a trace-one occupation the flux survives at $z=0$, where the [minimal current](../src/bhsm/systems/slice_current.py) $VJ^i=QzK_i$ vanishes. The current projection $J_K=\int J^iK_i\,dV$ satisfies $pJ_K=Q\Pi$ on this common mode.

### Why a closed spatial slice matters

The generator $\xi=R K$ of a dimensionless rotation angle gives $\int \xi_i T_D^{0i}dV=s$. This agrees with the spinorial Lie derivative. In the spatial convention above,

$$
-i\mathcal L^S_\xi\chi=-i\left(\xi^i\nabla_i^{(3)}
  +\tfrac14\nabla_i^{(3)}\xi_j\,\sigma_i\sigma_j\right)\chi=s\chi.
$$

The spin term supplies half of this generator. As $R$ changes the local momentum density dilutes as $R^{-4}$, preserving the integrated angular charge.

Consider the additional hypothesis of a metric momentum constraint $D_j A^{ij}=\kappa j^i_{\rm tot}$ on the closed round slice, with $A$ symmetric and $\kappa\ne0$, as in the Einstein constraint. Against any Killing vector $\xi$, integration by parts gives $\int \xi_i j^i_{\rm tot}dV=0$ because $A^{ij}D_{(j}\xi_{i)}=0$. The same calculation applies to the linearization around a homogeneous slice with $A$ proportional to the metric by first subtracting that constant multiple of the full inverse metric. A single polarized occupied mode fails this necessary condition in isolation. Other sources or the appropriate gravitational terms have to balance it. This argument uses the stated constraint and symmetries. It supplies no general solution for a deformed slice or a different metric equation.

For a compact charge-neutral check, deposit the positive-energy projector and remove the negative-energy projector on the **same** $K$ at fixed $p$. The two traces subtract to zero, so charge and angular flux cancel. The Pauli vectors have opposite signs and their difference doubles the spatial current, energy and pressure. Removing the negative-energy projector on $-K$ instead would double the angular flux and cancel the spatial current. A physical pair still needs its preparation, gauge field and returned stress.

## Time dependence gives another state measurement

The unitary mode equation yields

$$
\dot x=-2py,\qquad \dot y=2(px-mz),\qquad \dot z=2my .
$$

Hence $\dot E+H\Pi=\dot m\,x$ and $\dot\Pi+H\Pi=2mpy$. At known $m,p,H$ one can work backward from the energy, spatial trace and its proper-time slope,

$$
x=\frac{E-\Pi}{m},\qquad z=\frac{\Pi}{p},\qquad
y=\frac{\dot\Pi+H\Pi}{2mp}.
$$

This requires a single resolved mode with the known free generator. A common trace and energy alone lose the imaginary chiral coherence $y$. At $m=4,p=3,H=1/3$, the pure states $(3/5,\pm4/5,0)$ have $E=12/5,\Pi=0$ and the same flux. Their spatial trace rates are $\pm96/5$. These are dimensionless controls. The inversion also rejects a recovered vector outside the unit ball.

### Close the energy exchange on the restricted scalar sector

At fixed $g$ in the homogeneous radial sector let $U(v)=\lambda_H(v^2/2-\nu^2)^2$. The scalar contributes

$$
E_v=V(\dot v^2/2+U),\qquad
\Pi_v=3V(\dot v^2/2-U),\qquad
A=V(\ddot v+3H\dot v+U').
$$

Its work $\dot E_v+H\Pi_v=\dot v A$ cancels the particle work $g\dot v x$ when the scalar equation $A=-gx$ holds. Sum over all source occupations before solving a common scalar equation. The code tests both the equation and the energy balance. At zero speed the balance alone cannot test the equation. On a prescribed background, the uncancelled work belongs to the sector maintaining that background. A change of the Yukawa coefficient adds $v\dot g x$ and needs its own source. Angular Higgs, gauge, interaction, vacuum and boundary terms remain outside this restricted balance.

## Reuse the saved family contrast

The [earlier exchange calculation](systems_charged.md) changed the covariance by $X$ on both signs of one complete multiplet. The occupation changes by $-X$, giving $\Delta x=-2$ per mode, $\Delta y=\Delta z=0$. At the common initial slice, with $d_n=(n+1)(n+2)$ per sign,

$$
\Delta E_D=-4d_n m,\qquad
\Delta\Pi_D=\Delta\dot\Pi_D=0,\qquad
\Delta\ddot\Pi_D=4p^2\Delta E_D .
$$

The last equality follows by differentiating the pressure once more. Terms with derivatives of the background multiply the vanishing initial $y,z,\dot z$ differences. The total Killing flux change vanishes by complete spin balance. The negative sign compares two occupations in the stated order. It has no interpretation as a negative particle mass.

The normalized energy difference $\Delta E_D/(2\sqrt2\,d_n v)$ and pressure acceleration $\Delta\ddot\Pi_D/(8\sqrt2\,d_n v p^2)$ both give $-Y_f$. This is the same diagonal as the earlier motion difference and the negative of the earlier scalar filter, each after its own stated scale removal. The [audit](../src/bhsm/systems/slice_stress.py) checks the three family entries against the [saved coefficients](../artifacts/systems/baseline.json). The earlier probe energy being held fixed does not imply equal total occupation energies. This comparison uses a common Yukawa weight. It makes no identification of the retarded two-vertex kernel with stress, and adds no second copy of the interaction.

[Independent tensor, conservation and rejection tests](../tests/test_systems_slice_stress.py) · `python -B -m pytest -q tests/test_systems_slice_stress.py`
