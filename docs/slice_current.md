# From one polarized state to an electromagnetic source

The lowest polarized spinor on a round slice carries a spatial current in a definite curl sector. **A matched change can have zero charge everywhere and still drive the retained transverse gauge mode.** Its proper-time slope also reveals a phase that the instantaneous energy and current miss. A magnetic form factor requires a separate spin and momentum comparison.

[Calculation](../src/bhsm/systems/slice_current.py) · [Independent spinor tests](../tests/test_systems_slice_current.py) · [Occupation swap](../src/bhsm/systems/paired_source.py)

## Keep both chiral populations

Use the [intrinsic lepton action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) with real positive mass parameter $m$ and proper orthonormal components. Fix the Pauli frame $\beta=X\otimes 1$, $\alpha_i=Z\otimes\sigma_i$, $\gamma_5=-i\alpha_1\alpha_2\alpha_3=Z\otimes 1$. On a signed spatial Weyl eigenvalue $p$, the kinetic-normalized Hamiltonian is $H=mX+pZ$. A unit-trace occupation $\rho=(1+xX+yY+zZ)/2$ has right and left populations $r=(1+z)/2$ and $l=(1-z)/2$. Keep the spin axis fixed. Off-diagonal entries within this left/right matrix are allowed.

Use the [neutral weak](../theory/ae3_c2_coexact_su2l_neutral_source_jet.md) and [hypercharge](../theory/ae3_c2_coexact_hypercharge_source_jet.md) generators with the [physical right-handed charge](../theory/ae31_c2_local_em_ward_identity.md). The following entries are spatially integrated coefficients per occupied mode in structural charge units.

| Generator | Charge | Current along the chosen spin field |
|---|---:|---:|
| $T_3$ | $-l/2$ | $l/2$ |
| $Y_{\rm BH}$ | $-l/2-r$ | $l/2-r$ |
| $Q=T_3+Y_{\rm BH}$ | $-1$ | $-z$ |

Thus $\delta Q=0$ and $\delta j=Q\delta z$. The name `longitudinal` in `current` refers to the spin axis. On the round slice this field is spatially divergence free. The [neutral connection rotation](../theory/ae31_c2_neutral_connection_hessian.md) gives $(J_3+J_Y)/\sqrt2$ for the unit connection axis. The table uses the generator sum, conjugate to a common variation of both hatted connections. This keeps the $\sqrt2$ convention separate from a canonical photon residue or measured electric charge.

## Which spatial gauge mode is driven?

Write $V=2\pi^2 R^3$ and $s=\pm1$ for the sign of the *spatial* level $p=s\,3/(2R)$. The [lowest Killing spinors](BHSM_AETHER_EXACT_RADIAL_SCHUR_LIFT_V15_83.md) obey, in the orientation $D=-i\sigma^i\nabla_i$,

$$
\nabla_i\chi_s=\frac{is}{2R}\sigma_i\chi_s,\qquad
\chi_s^\dagger\chi_s=1/V .
$$

The Pauli algebra gives the unit vector $K_j=V\chi_s^\dagger\sigma_j\chi_s$ and

$$
\nabla_i K_j=\frac{is}{2R}V\chi_s^\dagger[\sigma_j,\sigma_i]\chi_s
=\frac{s}{R}\epsilon_{ijk}K_k,\qquad
\operatorname{div}K=0,\quad \operatorname{curl}K=\frac{2s}{R}K.
$$

The **local matter source** is therefore $J^{\hat0}=Q/V$, $\mathbf J=jK/V$, $j=Qz$. In a changing volume $\partial_\tau(V J^{\hat0})=0$ and the spatial divergence vanishes. At fixed transported spin direction $V\delta\mathbf J=(\delta j-3j\,\delta\log R)K$. The integrated coefficient against $K$ is $j$, whereas the coefficient against the unit $L^2$ field $K/\sqrt V$ is $j/\sqrt V$.

For $s=+1$ the three polarized bilinears of a Killing doublet span the [retained curl $+2/R$ triplet](../theory/ae3_c2_coexact_gauge_form_shape.md). In its pointwise orthonormal spin frame, contraction with one axis gives the existing $\sigma_z$ insertion. This explains the spatial coefficient $4/R^2$ after squaring curl. At $s=-1$ the projected diagonal current onto the positive triplet vanishes by self-adjointness of curl on the closed slice. The signs of the two **chiral factors** multiplying the positive Weyl level in the archived calculation have a different meaning from $s$.

For the positive shell $E=\sqrt{m^2+p^2}$ the normalized left/right factor $u_s$ is real with $(x,y,z)=(m/E,0,p/E)$. The off-diagonal current between opposite signs of $p$ vanishes because $u_-=Xu_+$ and $u_+^\dagger ZXu_+=0$. Inside the same spin doublet the two eigenvalues of the chosen spin insertion are $+1,-1$. This diagonalizes the first-order minimal spatial perturbation even in the degenerate lowest positive shell.

Take $A=aK$ in generator units, with signed curl amplitude $B=2sa/R$. The Hamiltonian perturbation is $-\int\mathbf J\cdot A$. For the chosen spin the coefficient of $-B$ and its variation are

$$
b_K=\frac{3j}{4p},\qquad
\delta b_K=\frac{3}{4p}\left(\delta j-j\,\frac{\delta p}{p}\right).
$$

For the positive shell $b_K=3Q/(4E)$ and the opposite spin reverses this sign. This finite spatial harmonic has its own momentum and normalization. It does not give a rest-frame Pauli moment. The archived negative-axis boundary response supplies neither the Lorentzian normalization nor the time evolution of the field driven by this source.

A single charge requires compensation on a closed Maxwell slice. In the matched spin-polarized example, subtract the orthogonal occupation $(-x,-y,-z)$ on the same spinor. This cancels the charge pointwise, doubles $j$, and cancels the Killing momentum that is independent of the left/right occupation. For the instantaneous positive-minus-negative shell this is the particle and hole contribution relative to that reference. A spin-balanced doublet instead cancels the spatial current. A complete physical configuration still needs the other constraints, fields and backreaction.

## Recover the missing phase

In the free, fixed Pauli frame, proper time evolution gives $\dot z=2my$ and $\dot y=2(px-mz)$. For a **single polarized mode** with known $m,p,\dot m$,

$$
j=Qz,\qquad \dot j=2Qmy,\qquad \ddot j=2Q\dot m y+4Qm(px-mz).
$$

The determinant in $(x,y,z)$ is $-8Q^3m^2p$. The [inverse](../src/bhsm/systems/slice_current.py) recovers all three components when $mp\ne0$ and rejects an impossible occupation. Divide matched opposite-occupation readings by two before applying this inverse. A moving chiral frame requires its connection term. Extra interactions, loss of polarization or unresolved mode mixtures change the inversion. For the control $m=4,p=3,(x,y,z)=(3/5,\pm4/5,0)$, the current is zero while its slope is $\mp32/5$. This separates the otherwise hidden $Y$ direction of the [signed-level test](signed_modes.md) using time evolution.

## A separate local magnetic readout

To isolate the magnetic vertex use the [two-tensor convention](../theory/muon_minimum_pauli_readout_20260930.md) with $Q$ factored outside $F_1,F_2$. Assume an independent on-shell tangent-frame interpretation, a real spacelike vertex and no extra tensor contributions to the two readings. Use the local Dirac representation with spin up along $z$ and momenta $\mp p\,\hat x$ for incoming and outgoing legs respectively, $p>0$. The unit-norm legs are

$$
u_\pm=\sqrt{\frac{E+m}{2E}}
\binom{\xi}{\pm p\sigma_x\xi/(E+m)},\qquad \xi=(1,0)^T.
$$

With $q^\mu=(0,2p,0,0)$ and $\tau=p^2/m^2$, direct contraction gives

$$
J^0=Q\frac mE(F_1-\tau F_2),\qquad
J^y=iQ\frac pE(F_1+F_2),\qquad J^x=J^z=0.
$$

Let $G_E=E J^0/(Qm)$ and $G_M=E\,\mathrm{Im}\,J^y/(Qp)$. Then

$$
F_2=\frac{G_M-G_E}{1+\tau},\qquad
\delta F_2=\frac{\delta G_M-\delta G_E-F_2\,\delta\tau}{1+\tau},
\qquad F_1=G_M-F_2 .
$$

The implementation differentiates all the displayed normalizations, including $\delta E=(m\,\delta m+p\,\delta p)/E$. The derivative follows the changing spacelike transfer $q^2=-4p^2$. It is a fixed-transfer derivative only when $\delta p=0$. The tests independently differentiate both spinors and the vertex and check $q_\mu J^\mu=0$ and $\delta q_\mu J^\mu+q_\mu\delta J^\mu=0$ also for a nonzero energy transfer. The minimal tree case returns $F_1=1,F_2=0$ with both variations zero. A transverse perturbation with $\delta F_2=1/3$ passes the same Ward contraction and is correctly distinguished by the two readings.

The compact levels do not approach zero momentum at fixed $R$. A physical magnetic moment still needs a controlled soft limit, normalized photon, physical pole and renormalized transverse vertex on the same state. No finite-mode or boundary value has been used in their place.
