# Which three states does the electron belong to?

BHSM puts the electron, muon and tau in one charged-lepton family space. **The electron has the smallest retained tree mass and the highest of the three internal mode costs.** The three spatial directions of the lowest circulating electromagnetic field can probe those particles. They cannot create the mass hierarchy through the shared current alone.

[Calculation](../src/bhsm/systems/electron_families.py) · [Tests](../tests/test_systems_electron_families.py) · [Saved family data](../artifacts/systems/baseline.json)

## Counting, selection and ordering

The [frozen family attachment](bhsm_generation_projector_action_attachment_v8_2.md) imports one base and two excitations per charged sector. Triality is a proposed realization of the same slots. Taking an additional product with three triality copies would count them twice. The [primitive closure argument](../theory/theorem_discharge_phase_orientation_cyclic.md) gives the first orders of identity, balanced orientation and a non-involutive cycle under its assumptions. It leaves higher orders possible. The [three geometric roles](BHSM_CANONICAL_SYNTHESIS_v11_0.md) concern core, wall and depth.

Two index calculations answer different questions.

- The [visible twisted index](../theory/twisted_dirac_index_report.md) counts one lepton, one up and one down sector representative. Its [closure report](../theory/twisted_dirac_index_closure_report.md) leaves the full topological density and hidden modes open.
- The [auxiliary Callias calculation](bhsm_junction_eft_sheet_index_closure_v6_9_0.md#gate-c-auxiliary-callias-index) gives one normal mode per supplied slot. Three chosen slots give net index three on that noncompact collar. The compact physical cap requires its own operator and boundary domain.

Even an exact index three fixes a difference. A chiral map with kernel and cokernel dimensions $(3,0)$ has the same index as one with $(4,1)$. The block Dirac kernels then have dimensions three and five. A physical count needs the correct representation multiplicities and exclusion of additional modes in the relevant domain.

The [operational lepton rule](../theory/boundary_operator_scaffold.md) treats the base separately and uses $q=k-2j\ge0$ and $2j-q=3$ for excitations. The target already uses a family index. All nonnegative solutions are

$$
 (k,j,q)=(5+4n,2+n,1+2n),\qquad n=0,1,2,\ldots .
$$

For $K=k(k+2)+(a^2-1)q^2$, the cost increment is $(24+8a^2)n+56+8a^2>0$. This proves the first two choices without a finite scan cutoff. Dropping the orientation convention would admit $(k,j,q)=(1,1,-1)$ as well. The rule supplies no upper cutoff. Its next candidate $(13,4,5)$ would be even lighter under the same exponential law. Keeping the two lowest excitation costs therefore requires the separate retained-slot assumption. This calculation adds no fourth physical lepton.

The [internal heat operator](../theory/ae3_c2_hopf_semigroup_transport.md) and [AE3.1 lepton action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) give
$Y_f=16\sqrt{2\pi}\exp[-K_f/(4\pi)]/3969$ and $m_f=Y_f |v|/\sqrt2$ for a common positive neutral amplitude. The recorded internal shape $a=1.157054135733433$ has a [historical charge anchor](../src/bhsm/interface/master_action/topographic_profile_component_selection.py). The table preserves the actual computation order.

| Family | $(k,j,q)$ | Internal cost | $Y$ used in the current calculations | Tree mass relative to tau |
|---|---|---|---|---:|
| Tau | $(0,0,0)$ | $0$ | 0.0101048254961 | 1 |
| Muon | $(5,2,1)$ | $34+a^2$ | 0.000607042045546 | 0.06007447093 |
| Electron | $(9,3,3)$ | $90+9a^2$ | 0.00000300407432898 | 0.00029729106 |

The audit checks that the saved ratio intervals and prefactor round to the 12 significant digits used by the state calculations. Both versions are retained separately. The common scalar can change every mass while preserving the ratios. A zero amplitude collapses this tree ordering. The [round internal Dirac seeds](BHSM_AETHER_DIAGONAL_FIBER_DIRAC_LIFT_V15_55.md) instead rise as $(k+3/2)/L_F$. The spatial spinor used in the [current study](slice_current.md) can have external level zero for every row. None of these labels alone defines a measured pole mass.

## Why three spatial axes cannot split the families

In the [positive curl triplet](../theory/ae3_c2_coexact_gauge_form_shape.md) any real spatial combination acts on the lowest spin doublet by $\mathbf b\cdot\boldsymbol\sigma$. Its square is $|\mathbf b|^2 I_2$. Extending by the [common electromagnetic charge](../theory/ae31_c2_local_em_ward_identity.md) gives two spin eigenvalues, each repeated three times. The test vector $(2,3,6)$ gives $-7,+7$ and the extended matrix commutes with all nine family matrix units.

More generally, if the entire generator has the form $I_F\otimes h(t)$ on a common domain, uniqueness gives $U(t)=I_F\otimes U_h(t)$ even for noncommuting spin directions at different times. Family-independent boundary conditions and elimination of a common complement preserve this factorization. Feedback through one common field history leaves the same conclusion for that history. Assigning different polarizations or preparations to each family supplies a distinction through the input.

With the existing unequal $Y_f$ the full operator is instead block diagonal in the three family projectors. It resolves the masses but does not transport amplitudes between families. Currents can change one another through the shared background while the projectors remain fixed.

## How a current can read an existing hierarchy

At local positive-energy formation, with zero spatial gauge potential, a matched particle and hole give integrated current $-2p/\sqrt{p^2+m_f^2}$ along the chosen spin field. With a common polarization, the three Cartesian readings at a single $p$ are one vector times one row of family coefficients. This has rank one. If three independent, known polarizations were assigned by family, their directions could label the populations, by construction.

Consider instead three separately prepared round environments with the same nonzero scalar amplitude, the same unknown relative occupation weights $w_f$ and the same directed polarization. Let $p_i=3/(2R_i)>0$. The three readings satisfy

$$
 j_i=\sum_f M_{if}w_f,\qquad M_{if}=\frac{-2p_i}{\sqrt{p_i^2+m_f^2}} .
$$

**Any three distinct positive momenta distinguish the three weights for distinct positive masses.** Divide each row by $-2p_i$ and write $x=p_i^2$, $a_f=m_f^2$. A null combination would give three zeros of a combination of $(x+a_f)^{-1/2}$. Divide by the first function. The other two become $g_i=\sqrt{(x+a_1)/(x+a_i)}$ with $g_i'=(a_i-a_1)/(2\sqrt{x+a_1}(x+a_i)^{3/2})$. Their derivative ratio is strictly monotone. A nonzero combination of the derivatives has at most one zero, contradicting Rolle's theorem unless all original coefficients vanish.

The code bounds determinants and infinity-norm condition numbers using rational intervals. The condition number measures worst-case relative sensitivity to errors in the current vector for a fixed matrix.

| Formation momenta | Determinant | Condition number |
|---|---:|---:|
| $m_\tau(1/2,1,2)$ | 0.00519946 | 3982.64 |
| $(m_e,m_\mu,m_\tau)$ from the saved action weights | 2.46488949 | 13.06 |

The first choice nearly saturates both light currents at $-2$. The second spans their separate changes in response. These are model-scale controls. They assume the mass ratios and a common preparation across three experiments. They cannot establish a family count or a measurement protocol. On one evolving history, the [transported state](BHSM_STATE.md) generally differs from the local formation state.

## A possible internal mixing mechanism

A [scalar harmonic selection rule](BHSM_HOPF_PHASE_FLAVOR_CROSS_GRAM_V14_34.md) applies if the action couples an internal scalar profile through these harmonic matrix elements. The axial Hopf weight must equal the charge difference. The degree must satisfy the angular momentum triangle and parity rules.

| Direct link | Required absolute Hopf weight | Allowed degree |
|---|---:|---|
| Tau to muon | 1 | 5 |
| Muon to electron | 2 | 4, 6, 8, 10, 12, 14 |
| Tau to electron | 3 | 9 |

A neutral internal profile gives no off-diagonal element here. A real profile with only one nonzero weight pair connects at most one pair of slots. Two weight pairs can connect all three through an intermediate slot. This conclusion concerns the projected first-order operator. Omitted harmonics and higher-order processes require separate tests.

There is an explicit nonzero example. On the unit internal sphere in $\mathbb C^2$ take the normalized highest components proportional to $1$, $z_1^3\bar z_2^2$ and $z_1^6\bar z_2^3$. A degree-four bridge proportional to $z_1^3\bar z_2$ takes the muon representative into the electron representative. With unit Haar measure the squared norm of $z_1^{k-j}\bar z_2^j$ is $1/[(k+1)\binom{k}{j}]$. Normalizing each function gives squared overlap $10/7$. This is a multiplication matrix element, with no probability bound. Adding the degree-five muon representative and both complex conjugates gives a real profile with a connected chain.

For comparison the [identity-frame components](bhsm_topographic_profile_component_selection_v8_5.md) give $100/147$ for the squared degree-four element. At minimum degree $\ell=k'-k$, the right Clebsch–Gordan square is $c=\binom{k}{j}\binom{\ell}{j'-j}/\binom{k'}{j'}$. The left square is one for the highest components and $c$ for the identity-frame components. Both include the factor $(k+1)(\ell+1)/(k'+1)$. The difference demonstrates why the action must select the components and the profile. A physical mixing observable also needs an independently specified comparison basis. No such internal source, mixing angle or new interaction is adopted here.
