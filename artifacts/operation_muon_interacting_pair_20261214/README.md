# Operation Muon | Hamiltonian, magnetic variation and the rest-state test

14 December 2026

**The stored spin pair cannot be used directly as a massive muon at rest.**
The two trial energies can be made equal in the local momentum symbol,
but they split to first order in every momentum direction. There is also
an algebraic obstruction to selecting a different rest pair anywhere in
that same six-component symbol. This finding concerns the frozen
homogeneous representation. A larger interacting theory can change it.

The calculation starts from the BHSM lepton action, fixed family coupling
and saved gauge and Higgs fields. It uses no Pauli subtotal, measured
moment, assigned pole mass or production history. The [matrix output](RESULT.json)
contains the canonical Hamiltonian, charged and neutral bases, field
insertions on three axes, reduced Hamiltonians, kinetic matrices and their
magnetic variations. All complex entries have a final [real, imaginary]
axis. All quantities use the proper coframe and trial units.

## 1. The operator and the interaction that was evaluated

Use the stored incoming-hi slice. The canonical coefficient is
chi = R^(3/2) psi, with the positive current Gram in Haar coordinates.
The spinor order is two weak left spinors and one right spinor. In the
unit three-sphere frame E_i, with lapse N, the proper-time operator is

    alpha_i = diag(-sigma_i, -sigma_i, +sigma_i)
    H = [-i sum alpha_i (E_i+Omega_i) + diag(-3/2,-3/2,+3/2) x I2]/R
        - i Omega_t/N + M
    M_LR = y H_Higgs x I2,   M_RL = M_LR^dagger.

Here x I2 denotes a tensor product. The gauge matrices are in the original
unit-trace representation. R = 0.963377796276, N = 1.108427234092 and
y = 0.000607042045546. The local mass coefficient is 0.000648368999.
This Hamiltonian contains spin connection, spatial and temporal gauge
interactions and both orientations of the Yukawa interaction. It describes
a fermion in the supplied classical fields. Its neutral-state return
does not include the full quantum self-energy.

The angularly constant six-component block is reconstructed and checked
against the original 84-component operator. The first angular harmonic
adds 24 states. A single linear insertion from the first six states reaches
only these 24. For that derivative we use the [previous coupled solution](../operation_muon_transverse_probe_20261214/README.md)
for the **held total field**, including the temporal field and intrinsic
Higgs response. Each drive already has unit reduced curl at the observation
point. Neither a new photon normalization nor an incident exterior load
is assigned. The derivative at fixed geometry is

    V = -i sum alpha_i delta Omega_i/R - i delta Omega_t/N + delta M.

The archived voltage and Higgs rows enter once. An independent check of
the rotation from complex to real harmonics caught a transposed basis
index during construction. Using the inverse rotation restores the unit
curl on every axis, with largest combined curl residual 9.57e-14.

## 2. Energy and charge normalization with the moving Higgs frame

Let P and Q inject the charged and neutral coordinates. C=P P^dagger is
the positive charged projector. The signed lepton charge in units of e
is -C. Repeated harmonic blocks are understood. A change in Higgs
direction changes C. The anti-Hermitian generator S=[C_B,C] obeys
[S,C]=C_B. In a frame that follows C, the insertion is

    Vc = V + [H,S].

For A=H_cc, D=H_nn, T=H_nc and G=(E-D)^(-1), the exact finite return is

    Hc(E) = A + H_cn G T
    X = G T,    Y = H_cn G
    Rf = P + Q X,    Lf = P^dagger + Y Q^dagger
    Z = I - partial_E Hc = I + Y X
    partial_B Hc = Lf Vc Rf
    partial_B Z = (partial_B Lf) Rf + Lf (partial_B Rf).

Both orders of neutral propagation and the internal derivative of D are
included. The code constructs the left and right maps separately. At the
two actual energies it stores the complete constant-harmonic Hc,Z and
the first-harmonic by constant-harmonic blocks of both derivatives.
The inverse-slope norms equal one to rounding. Lifting the differentiated
solutions, including S, agrees with the full 24-row magnetic solves to
1.25e-15. Independent field stencils check both reduced derivatives to
relative 1.70e-14 or better. The commutator equation for the spectral
projector has residual 2.40e-15 or smaller.

**Charge check.** The simultaneous temporal phase change of the
background supplies a commutator, since C does not commute with H.
For Df(E)=E-H and w=E'-E,

    Df(E') C - C Df(E) = w C + [C,H].
    Lf(E') [w C + [C,H]] Rf(E) = w Lf(E') Rf(E).

This follows by eliminating Q from each side. The right side is also
the difference of the two reduced inverse symbols. In the coincident
limit the coefficient is Z. We checked the differentiated identity
including [C,Vc] and both moving legs. The unequal-energy derivative
residual is below 9.61e-15. This accounts for the missing neutral weight
in a bare charge projection. It is a longitudinal finite gauge identity.
A transverse physical photon and the residue of a decaying particle still
need to be established.

## 3. What the magnetic field does on this slice

The proper energies are 1.557091738542 and 1.556951722809. A first
harmonic has zero matrix element between two angularly constant legs.
The nonzero state derivatives therefore reside in the other angular
sector. The norms for the two legs together are about 0.4044, 0.4044
and 0.8084. Zero first-order mean energy change here is a selection rule
of the chosen finite drive.

The local spin interaction is accessible even when that mean vanishes.
Squaring the spatial Dirac-plus-mass operator gives the following local
terms besides the covariant Laplacian, scalar mass square and fixed
spin curvature. For cyclic i,j,k define

    F_i = 2 Omega_i + E_j Omega_k - E_k Omega_j + [Omega_j,Omega_k]
    W_F = -i sum Sigma_i F_i / R^2
    W_H = -i sum alpha_i (E_i M + [Omega_i,M]) / R.

The 2 Omega_i term uses the right coframe bracket. At a point, removing
the connection by a normal frame leaves its curvature. Projecting W_H
on the positive plane of M gives -m sum sigma_i J_i/R, where
J_i = Im(H_Higgs^dagger D_i H_Higgs)/|H_Higgs|^2. The frame derivative
is included. This is the same Higgs coupling already in H.

| Drive axis | Curvature spin coefficient | Higgs-current coefficient | Sum |
|---|---:|---:|---:|
| 1 | 0.3606754632 | -0.0002085920 | 0.3604668711 |
| 2 | 0.3606754632 | -0.0002085920 | 0.3604668711 |
| 3 | 0.0096772151 | -0.0002177898 | 0.0094594253 |

These are diagonal spin coefficients of the variation of the local
squared operator on the positive mass plane. The direct unresponsive
field control gives the unit Pauli matrices to 2.39e-14.

The actual formed legs are distinct from this normal comparator. On those
Haar-normalized legs the point derivative is the variation of
U^dagger (W_F+W_H) U with U evaluated at the point. It contains the
direct insertion and the derivatives of both legs. For the third drive
the second-minus-first diagonal difference is

| Local density | Direct insertion | Motion of the two legs | Total |
|---|---:|---:|---:|
| Curvature | 0.0221187182313 | -5.57886184e-7 | 0.0221181603451 |
| Higgs gradient | -3.24084044e-7 | 8.05817601e-7 | 4.81733557e-7 |

The summed derivative is **0.0221186420787 in trial units** at the
point. Independent spatial first-jet and spinor variations reproduce
the local matrices to 1.71e-16. Gauge rotations and pure gradient jets
give residuals below 3.52e-16. No spatial density is identified with
a signed pole energy, a dimensionless anomaly or an SI moment.

## 4. Test for a massive rest pair

The local proper momentum symbol in the saved homogeneous frame is
H(p)=H6+sum alpha_i p_i. This is a local test. There is no assignment of
continuous laboratory translation eigenvalues to the compact harmonics.

At zero momentum the two axial energy derivatives are -0.9999999366 and
+0.9999998195. They cannot both vanish after subtracting one common
drift. The code also computes the derivatives of the two-dimensional
spectral plane in a parallel frame, excluding denominators inside the
pair. For the local current J_i=C alpha_i it evaluates the curl of

    U(p+q/2)^dagger J_i U(p-q/2).

The spin part of this raw curl changes under a common momentum-dependent
phase because the projected current has a large traceless part. The
same procedure on the positive local mass plane gives zero rest velocity,
kinetic curvature I/m and sigma_i/(2m) without entering a magnetic
coefficient. That normal-frame control omits the interaction return.

### Moving the momentum origin

Solving the two-by-two reduced pole equation as four real conditions
gives a common energy 1.557021730671 at local p approximately
(0,0,0.0000700078753). The full six-row null residual is 1.62e-15 or
smaller. The three singular values of the traceless velocity at that
crossing are all about 0.999999878. Direct eigenvalue differences give
linear splitting slopes about 1.999999756 on all three axes. A common
massive spin pair at rest would instead have zero linear splitting.

For clarity, in this paragraph P denotes the two fixed trial eigenvectors
and Q the other four. Let r be the original pair separation, g the
distance of the pair midpoint to the remaining spectrum, and restrict
(energy shift,p) to the Euclidean ball of radius r. The lifted lower
component has norm at most eta=r/(g-2r). For a unit direction, the
change of the projected velocity before kinetic normalization is at
most 2 eta + eta^2, since the norm of alpha dotted with that direction
is one. The smallest traceless velocity singular value stays above
0.99981. A common-drift dispersion requires all three projected
derivatives proportional to the same energy metric. Their span has
dimension three here. Even an invertible change of the energy
normalization cannot make that span one-dimensional.

The reduced equation is solved by freezing its four-by-four linear
part at the original pair. In scalar and Pauli coordinates, its inverse
norm times (r/2 + r eta) bounds the image radius, and the inverse norm
times hypot(2 eta + eta^2, eta^2) bounds the contraction factor. The
evaluated bounds are 7.003e-5 and 0.000183, respectively. The radius
is 0.000140016. These are finite-block estimates evaluated in floating
point. No continuum or directed-rounding enclosure is claimed.
### Checking every possible two-spin plane in this symbol

Write a candidate isometric plane as three two-by-two spin matrices
(L1,L2,Rc) stacked vertically. Vanishing velocity for both spin states
in every direction, including all superpositions, requires

    sum_j Lj^dagger sigma_i Lj = Rc^dagger sigma_i Rc   (each i).
    sum_j Lj^dagger Lj + Rc^dagger Rc = I.

Expand two-by-two matrices in the identity and three Pauli matrices.
For every two-spin density X these conditions imply

    sum_j Lj X Lj^dagger = Rc X Rc^dagger + tr(D X) I,
    D = I/2 - Rc^dagger Rc.

D is positive semidefinite. For a pure input evaluate the output on a
vector orthogonal to the right output. The matrix of this map formed
by stacking its matrix-unit outputs in blocks has rank at most two on
the left, one outer product per Lj. On the right it is the sum of
the corresponding outer product for Rc and D transposed tensor I.
A rank-two D already gives rank four. A rank-one D would require the
Rc vector in its tensor range, so Rc would annihilate the kernel of D.
On that kernel Rc^dagger Rc is I/2, a contradiction. Thus D vanishes,
Rc is unitary divided by sqrt(2), and Lj = l_j Rc with |l|=1.

Now decompose H6 into scalar spin blocks A_L, A_R, Yukawa column b
and spin-vector blocks G_Li,G_Ri as stored in RESULT.json. A scalar
eigenenergy on this plane requires simultaneously

    p_i = -G_Ri,     (G_Li+G_Ri I) l = 0,
    (A_L - E I) l = -b,     E - A_R = b^dagger l.

The stacked left spin matrix has smallest singular value 0.9124767.
Independently, the scalar equations require
sigma_min(A_L-A_R I) <= 2 |b|. The actual numbers are **3.11404313
and 0.001296738**. The latter comparison includes the coframe connection
in the former number. No exact rest plane can satisfy these equations
at any real p within this symbol. The result applies in the chosen
homogeneous representation with its canonical momentum derivative.
It does not exclude a dressed state with additional angular components,
a momentum-dependent self-energy or an independently justified
translation representation. The large scalar offset is not a physical
mass counterterm to be inserted by hand.

## 5. What is still needed for a physical Hamiltonian

The appropriate pole operator is generally energy dependent. In the
original current convention it has the form

    D^R(E,p,B) = E I - H_can(p,B) - Sigma_net^R(E,p,B).

Here Sigma_net must contain only interactions outside H_can, with
the native and relative terms on one domain and the local overlap
subtracted once. If the other sectors are eliminated, their Schur
return and its derivative enter once. The classical held field and a
stationary positive-factor inverse do not furnish the quantum return.

For an isolated semisimple pair with independent null legs L and R,
normalize with Z=L D_E R. The magnetic Hamiltonian on the normalized
pair is -Z^(-1) L D_B R, including movement of the reduced domain. At
a decaying pole use the real energy response for the spin gap. A width
derivative has a separate meaning. For a uniform field that first mixes
orbital sectors at order sqrt(B), also keep the second-order virtual
term in the [weak-field reduction](../operation_muon_weak_field_20261214/README.md).

The first unresolved application is the **same-state retarded two-point
return** on the charged spin plane and its complement. It must supply
the energy and three momentum derivatives as well as the pole rows.
A candidate must restore the common rest response or justify a different
physical translation map before using a spin splitting. Only then can
the first magnetic insertion on those same legs be calibrated with the
matched electromagnetic current. The older affine normal calculation
uses a local expansion with no identified exterior pole. The
[physical pole and photon audit](../operation_muon_incominghi_20261120/evidence/PROJECTED_PAULI_POLE_PHOTON_INPUTS.md)
and [action and domain audit](../operation_muon_incominghi_20261120/evidence/SAME_DOMAIN_GAUGE_SEAM_M4_OWNER_AUDIT.md)
document why it cannot replace this application. A bare amplitude
rescaling cannot repair the rank test. No full formation history is
required by this diagnostic.

## Reproduction

From the repository root, with the pinned evidence and the preceding
transverse source result present, replace SITE with the inspected
NumPy package root under the Python runtime.

    python -I -S artifacts/operation_muon_interacting_pair_20261214/verify_pair.py --site-packages SITE --output REPLAY.json

See [SOURCE_LEDGER.json](SOURCE_LEDGER.json) and [REPLAY_RECEIPT.json](REPLAY_RECEIPT.json).
No anomaly or calibrated result is supplied to the verifier. Hashes of
offline scientific sources document provenance. They require no access
to those sources for replay. The 2e-10 guard and the earlier temporal-only
t=2^-9 checkpoint are unchanged. These numerical tests do not certify
physical admission or give a total uncertainty.
