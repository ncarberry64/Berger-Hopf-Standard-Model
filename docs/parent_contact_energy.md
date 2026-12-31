# Removing the excitation at the moving meridian

[Parent energy study](BHSM_PARENT_ENERGY.md) · [Saved endpoint](../artifacts/systems/equilibrium_history.json) · [Calculation](../src/bhsm/systems/parent_contact_energy.py) · [Tests](../tests/test_systems_parent_contact_energy.py)

**At the end of trip 1152, removing the charged pair at the same moving contact changes the retained energy by 7.84968521 optical units.** The difference is already changing at +0.00243867 per unit optical time. Replacing only the internal mass coefficient in the occupied state changes the energy by just 0.00001208. This is an instantaneous comparison of the actual saved release. It does not provide the rest energy of a single particle.

## How to compare the two parents

Take the fine 384-cell restart after its [history synchronization](equilibrium_memory.md). Use the same optical clock, material graph including every displacement mode, layer inertia, bulk deformation and rate, and tensor sky. Keep the relative occupation and reflected vacancy together. Their rigid momenta are $(n,-n)$ at unit norm, $n=5$. The two incoming angular populations and the first material layer carry the balance. Removing the charged column without changing these populations would expose a net angular momentum in each plane.

Use the [angular constraints](preparation_dynamics.md) with $A$ diagonal, $I$ the layer inertia and $C$ the matrix of angular profiles. Let $G$ be the angular sky Gram matrix, $u$ its rigid basis vector and $\nu=u^TGu=1/6$. Denote the stored sky moments by $l,b$, the relative material rate by $v$ and the charged angular source by $B$. Then
$$
 w_1=A(k^T l+B+IC^Tv),\quad w_2=A(k^T b-B),
 \qquad \dot x=v+Cw_1 .
$$

For the empty comparison remove both charged legs, reset the scalar field by Gauss's law and keep the transverse field and its canonical rate. The paired angular source vanishes. A rigid addition to the sky changes the incoming trace and its energy but contributes zero to the nonrigid shift since $k^T G u=0$. Requiring the same coordinate velocity across the entire graph gives the unique relative rate
$$
 (\mathbf 1+I C A C^T)(v'-v)=C A B .
$$
The matrix is positive definite. Holding $v$ instead is a distinct test because the graph then has a different coordinate velocity. A third test removes the transverse field and its rate as well.

For the actual column $c$ let $N=n\|c\|^2/\sqrt Z$ with $\sqrt Z$ the angular scale. Include its small recorded norm error. Transfer the two rigid moments into the surrounding populations by
$$
 a_1=\frac{N-I(v'_0-v_0)}{\nu},\qquad a_2=-\frac{N}{\nu},\qquad
 (l',b')=(l+a_1 G u,b+a_2 G u).
$$
The sky energy changes by $a_1 l_0+a_2 b_0+\nu(a_1^2+a_2^2)/2$. All unobserved components orthogonal to the rigid basis stay fixed. This prepares a distinct parent with matched total angular inventories. In particular the transparent population's conserved rigid mean has changed between preparations. This comparison is not a forward disappearance on the old trajectory. The empty side has its own next departure at the cut.

## What moves and what is counted

Use the [existing energy](preparation_dynamics.md#check-energy-and-memory-on-the-way-forward) with the raw pressure vertices. The charged and Maxwell block $H_0$ contains the scalar Gauss energy once. The remaining contributions include the strain interaction with the matter and Maxwell stress, the constrained shift square, kinetic and elastic layer energy, the bulk strain's kinetic and potential energy, its coupling to the tensor sky and the three sky norms. The underlying optical geometry and static cost of supporting the [excess layer](preparation_skin.md) are common here. Their absolute parent energy is uncomputed. The previous accumulated angular and shear mixing, 4.84665007, measures erased organized variation. It is outside the current state energy on both sides.

| Contribution | Occupied | Empty at same coordinate velocity |
|---|---:|---:|
| Charged and Maxwell block | 7.83548097 | 0.00651286 |
| Strain coupling to this block | −0.00814412 | 0.00000744 |
| Angular constraint | 0.00680762 | 0.00139368 |
| Moving layer | 0.00117663 | 0.00138198 |
| Bulk strain | 0.00447371 | 0.00447371 |
| Strain coupling to rays | −0.00013512 | −0.00013512 |
| Sky | 0.34745957 | 0.32379949 |
| **Live energy** | **8.18711926** | **0.33743405** |

The saved incoming data are the preceding departure minus integrated transport over one flight. Insert the rigid change $a_1u$ on the empty side. With incident intensity $i$, the [material cut](preparation_skin.md#local-motion-and-recoil) acts on $g_1=i-Uv$ at the relative rate. Its impulse power on the layer including the angular constraint is $2\epsilon\,\dot x^TU^TQ g_1/T$. This power changes from −0.00013394 to −0.00217842 even though the coordinate velocity stays fixed. The shear mismatch $g_s$ is unchanged. Summing the individual rates from the instantaneous equations reproduces
$$
 \dot{\mathcal H}=-2\epsilon(1-\epsilon)(\|g_1\|_Q^2+\|g_s\|_{Q_s}^2)/T
$$
to within $10^{-9}$. The charged-block variation is checked separately against pressure work and the angular response. A positive difference of live rates means that less organized energy is disappearing from the occupied side at that moment. Restoring the separate cumulative mixing accounts would conserve the enlarged quadratic budget of each branch. No physical heat release or sustained replenishment follows from this derivative.

| Empty preparation | Occupied minus empty | Instantaneous difference of rates |
|---|---:|---:|
| Same coordinate velocity | 7.84968521 | +0.00243867 |
| Same relative velocity | 7.84979508 | +0.00177885 |
| Same coordinate velocity, transverse field removed | 7.85620552 | +0.00243867 |

The 192-cell energy-matched branch gives 7.84968527 for the first comparison. This grid change is below $10^{-7}$ and says nothing about the physical choice of reference or earlier history errors. The fixed-velocity and field choices matter more than this refinement.

## Which part can respond immediately to the family label?

The stored basis, occupancy, fields and parent variables are held fixed here. Write $x_f=m_fR$ using only the [Operation Muon retained weights](lepton_optical.md). The mass term interchanges the two mass columns $c_+,c_-$. The angular source, Gauss field and trace-free stress vertices have no explicit mass term. Thus
$$
 \mathcal H_\mu-\mathcal H_e=(x_\mu-x_e)\,4\operatorname{Re}(c_+^\dagger c_-).
$$
The expectation is 0.00013469322 and $x_\mu-x_e=0.08966577$. Directly rebuilding the Hamiltonian checks the difference. Dividing both excess energies by the same electron excess gives a ratio 1.000001539. Even the norm bound on this explicit insertion, $2\|c\|^2|x_\mu-x_e|$, is only 2.285% of the original excess. The parent here responds to removal of the pair. It has not reformed around the muon. Reusing this occupied configuration for both species cannot establish the particle mass hierarchy. The [matched-parent definition](../theory/ae3_family_mass_ontology_recovery_audit.md) requires separately prepared physical states, their corresponding parent and a consistent rest or periodic energy measurement.
