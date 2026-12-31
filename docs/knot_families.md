# The same electron, a different muon

[Main study](BHSM_KNOT_COUPLING.md) · [Retained families](electron_families.md) · [Archived Operation Muon numbers](../artifacts/systems/operation_muon_family_pauli_20261215.json) · [Calculation](../src/bhsm/systems/knot_families.py) · [Tests](../tests/test_systems_knot_families.py)

Norman’s proposal is that the environment constrains a detached knot to the same electron everywhere. The family work changes the question. **Can one environmental law select a reproducible state within each internal family, while allowing a muon and a tau to share the electron’s charge?** This requires comparing responses on each branch. Variation between materials and variation between families are different experiments.

## Reuse the mass work

The [previous calculation](electron_families.md) separates the spatial spinor, its common electromagnetic charge and the internal projectors. Here $q_H=k-2j$ labels the internal direction. The electric charge $q$ is the same on all three. At the retained shape $s_B=1.157054135733433$, the input is $m_f\propto\exp[-K_f/(4\pi)]$ with a common positive multiplier.

| Retained branch | $(k,j,q_H)$ | $K_f$ | Tree $m_f/m_\tau$ |
|---|---|---|---:|
| Tau | $(0,0,0)$ | 0 | 1 |
| Muon | $(5,2,1)$ | $34+s_B^2$ | 0.06007447093 |
| Electron | $(9,3,3)$ | $90+9s_B^2$ | 0.00029729106 |

The electron is the lightest retained state and has the largest internal cost of these three. The [next mathematical label](electron_families.md) would be lighter still under the same rule. A physical cutoff and stability calculation must explain which labels survive. A common spatial operator proportional to the identity in family space cannot do that alone. Nor does a fixed family projector describe a muon decay.

For $t=\log(m_\mu/m_e)$ and $u=\log(m_\mu/m_\tau)$ the [existing sum rule](../theory/ae31_charged_lepton_scale_free_sum_rule.md) gives $\mathcal R=-t-8u-54/\pi=0$. Both a common mass multiplier and the shape $s_B$ drop out. The [pole comparison](../theory/ae31_charged_lepton_pole_dressing_invariant.md) requires $\mathcal R=+0.05880357568$ at its frozen reference ratios. With $M_f=Z_f m_f$ the missing factor is $Z_e Z_\tau^8/Z_\mu^9=1.060566899$. These effective ratios differ from the Maxwell stiffness $Z$ and from kinetic pole residues.

The archived one-photon shift under the common-scale mass hypothesis is $-0.05988948833$. In that truncation the remaining log difference is $+0.1186930640$. Even allowing a family-independent additive amplitude leaves the separate [affine obstruction](systems_mass.md) with canonical kinetics. A response that acts on each internal mode through the same law may still give different answers for the modes. The numbers here are comparison targets only.

## What follows if the environment preserves a common shape?

In the [magnetic projection](knot_current.md) fix the profile and polarization $s$, the upper normalization, the Maxwell stiffness and the electric charge. Write

$$
 D_f=d\,m_f,\qquad
 \gamma_f=\frac{2q^2}{Z D_f R_f},\qquad
 \mu_f=\frac{qs}{D_f}\,\mathcal M(c,\gamma_f).
$$

Assuming a common positive $d$, equal nonzero gain requires **$m_f R_f$ constant**. Conversely that scaling gives the same dimensionless magnetic equation and solution. For example the test $d=2$, $m_fR_f=1$, $2q^2/Z=0.2$, $c=1/2$ uses the already calculated response at $\gamma=0.1$. Only the unit of length and the ordinary moment scale change.

| Branch | Trial $R_f/R_\tau$ | $2m_f\mu_f/(qs)$ |
|---|---:|---:|
| Tau | 1 | 0.9240257 |
| Muon | 16.6460 | 0.9240257 |
| Electron | 3363.7069 | 0.9240257 |

Thus $R_e/R_\mu=\mu_e/\mu_\mu=m_\mu/m_e=202.0729113$ **for the retained tree ratios in this trial**. These are mathematical profile widths. Neither an absolute size nor a measured lepton radius follows. The number 0.9240257 comes from a prescribed upper spinor that [fails the full stationary test](detached_surface.md). It cannot be used as a measured gyromagnetic factor.

This also gives a test of possible changes to the environment. Denote $L=R_eR_\tau^8/R_\mu^9$. The common-gain condition gives $\log L=-54/\pi$ at tree level. If the same scaling were to hold with the comparison masses substituted for the tree masses, $L$ would have to change by a factor $\exp(-0.05880357568)=0.9428919579$. A common rescaling of all three widths cancels from $L$. Allowing $D_f/m_f$, the gain or the normalized profile to vary changes the test. No comparison number was used to choose the trial.

## What Operation Muon adds

[The new shared pressure comparison](BHSM_LEPTON_ENVIRONMENT.md) lets the radius and current respond together, checks two candidate energy references and compares the stored weak transitions.

The [minimum Pauli readout](../theory/muon_minimum_pauli_readout_20260930.md) factors out charge. Its local tree result is $F_1(0)=1$, $F_2(0)=0$, $g=2$. The Pauli term is transverse, so charge conservation alone leaves it free. The 15 December 2026 Operation Muon calculation compared spin and orbital frequencies at the same nonzero speed in a uniform weak transverse field. On its projected branch, with Lorentz factor $\gamma_v$,

$$
 a_\mu=\frac{\partial_B(f_s-f_c)}{\gamma_v\,\partial_B f_c}.
$$

The nine speed controls reproduced that extraction to within $3.91\times10^{-16}$. This is a numerical consistency check. It assumes a calibrated photon and an isolated relativistic branch. Matching to an actual finite-lived state remains open.

Using the [archived coefficients](../artifacts/systems/operation_muon_family_pauli_20261215.json) for the projected local lepton sector, write $x=\alpha/\pi$ and $a_f=x/2+C_{2f}x^2+O(x^3)$. The saved values $C_{2\mu}=0.758461579404$ and $C_{2e}=-0.328478419444$ imply

$$
 \frac{a_\mu-a_e}{4a_e^2}=1.08693999884836+O(x).
$$

The leading term in $a_\mu-a_e$ alone is $5.864574178\times10^{-6}$ with the archive’s separate charge calibration. In contrast, rescaling a single classical profile gives **zero** difference between the two mass-normalized trial moments. The common profile can describe at most a shared part of the response under these assumptions. The quantum comparison would require matched, charge-normalized states. Adding this number to the table would mix two calculations with different normalizations.

The [saved response matrix](BHSM_SHARED_RESPONSE.md) tells us which change the muon detects. A variation $(\delta t,\delta u)=(8,-1)\epsilon$ preserves $\mathcal R$, yet the saved integrals give

$$
 \delta C_{2\mu}=(8D_{\mu e}-D_{\mu\tau})\epsilon
 =2.575220118\,\epsilon
$$

at fixed charge. Here the two $D$ entries are derivatives of loop integrals. This value lies inside the [independent earlier interval](lepton_response.md). An independent transverse interaction can mask this change. A common change of units leaves both tests invariant.

## Which current carries the spin information?

Operation Muon’s 14 December current and torque study identifies the moments $q_1j_3,q_2j_3$ for a field on axis 3 in its finite spherical model. Here $q_i$ are spatial functions. In the local flat limit take $T_{ij}=\int X_i j_j$, $Q_{ij}=\int X_i X_j\rho_e$ on a fixed volume and $\Phi_{ij}=\oint X_i X_j\mathbf j\cdot d\mathbf S$. Integrating continuity and using the magnetic moment definition yields

$$
 T_{ij}=\epsilon_{ijk}\mu_k+\tfrac12(\dot Q_{ij}+\Phi_{ij}).
$$

A stationary closed current therefore gives $(T_{13},T_{23})=(-\mu_y,\mu_x)$. The aligned axial trial has zero transverse components. Tilting a closed loop exposes both. A moving source or flux through the local envelope adds the symmetric part even at fixed instantaneous dipole. This is why the parent and local balances must both be retained. The tests use an exactly integrated tilted loop and a moving point charge. Applying this flat identity to the spherical trial would require the frame, geometry and clock factors used there. The full spin evolution also contains propagated response terms.

## Record for continuation

The [preserved result](../artifacts/systems/operation_muon_family_pauli_20261215.json) is the original `operation_muon_family_pauli_20261215/RESULT.json`, verified against its replay receipt with SHA-256 `27be8933c02a605c0ddc92d5a362f3af00f6da96e057c79fc69a05e78e31b99d`. The earlier `operation_muon_current_torque_20261214/README.md` has LF-normalized SHA-256 `d9feb8b370f036532b5a73c70a3d4d4f83951e2e64afa53224ab486f74c8fed8`. Its finite-model conclusion is context for the independent flat calculation. The new checks compare saved outputs and do not regenerate either earlier experiment.

The next comparison must use one responding state per family with the same action, boundary prescription, clock and charge calibration. Obtain the mass poles, the current variation and the transverse response on those same states. Test the two log ratios and the independent magnetic response before relaxing the common-shape assumption. The [five projections](lepton_response.md) spell out what must be retained when all three transverse terms can vary.
