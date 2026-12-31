# Two ways to recover a mass ratio from a possible exit

[Main study](BHSM_LEPTON_ENVIRONMENT.md) · [Calculation](../src/bhsm/systems/lepton_opening.py) · [Checks](../tests/test_systems_lepton_opening.py)

**At the first free energy crossing, two allowed current strengths reveal the electron and muon mass ratio.** Combining that crossing with a continuum partial width gives a second test that loses nearly four digits of relative precision. Both tests use the [saved weak outputs](../artifacts/systems/weak.json) before looking at [Operation Muon](../artifacts/systems/operation_muon_family_pauli_20261215.json). The family inputs are shared. Agreement checks consistency across calculations and provides no independent experimental evidence.

Let $M=m_\mu>m=m_e>0$, $L=M/m$, $t=\log L$ and $r=L^{-2}$. Assume the same masses across the separate limits below. The [ideal weak-field orbit](knot_families.md) gives $|\gamma\,\partial_B f_c|=|q|/(2\pi m_f)$ in a common clock. With equal charges and the same local field calibration, the electron slope divided by the muon slope, including the indicated Lorentz factors, is $L$. Operation Muon's retained $t$ gives **202.072911342**. This interpretation assumes an isolated branch for each particle.

## The spatial current when energies coincide

Use the [lowest free levels](weak_levels.md) on a static round parent of radius $R$. This is the radius of the full spatial spectrum. No equality to a local envelope width is assumed. For $p=3/(2R)$ and $E_f=\sqrt{m_f^2+p^2}$, a muon and its three daughters, an electron and two massless neutral modes, first reach

$$
 E_\mu-E_e=2p,\qquad (MR_*)^2=\frac{18(1+r)}{(1-r)^2}.
$$

The reverse spontaneous transition has insufficient energy at every $R$ for a lowest electron and no work from the medium. This protects that electron against this particular exit. Other channels, incoming energy and lower charged states require separate tests. Free energy equality permits resonant exchange. Irreversible loss requires dynamics and sufficient outgoing states. The [charged field](transition_crossing.md) can encounter an earlier resonance and the [contact interaction](transition_motion.md) can shift the location of transfer.

By the [slice current](slice_current.md), the absolute chiral factors $z_f=p/E_f$ at this crossing are

$$
 z_\mu=\frac{1-r}{3+r},\qquad z_e=\frac{1-r}{1+3r}.
$$

They are 0.3333224491 and 0.9999020483. The charges agree while the finite currents differ. On each polarized mode's own matching curl harmonic, $b_K=3Q/(4E_f)$ for the chosen spin. Thus

$$
 H=\left|\frac{b_{K,e}}{b_{K,\mu}}\right|=\frac{z_e}{z_\mu}
   =\frac{3+r}{1+3r}=2.99980409664,\qquad
 L-H=\frac{(L-1)^3}{L^2+3}.
$$

The allowed transitions have **opposite** spatial signs. Projecting both onto just the positive curl triplet would erase the negative-sign contribution. The ratio of separately matched harmonic magnitudes approaches three even as the soft orbital slope ratio grows without bound.

## Recover the mass ratio from the two signs

The saved spin sums are $0,8,2,0$ in spatial sign order $++,+-,-+,--$. For sign $s$ the left probability is $(1-s z_f)/2$. At the same crossing the common squared contact strength and volume cancel, giving

$$
 S=\frac{|\mathcal M_{+-}|^2_{\rm summed}}{|\mathcal M_{-+}|^2_{\rm summed}}
 =4\frac{(1-z_\mu)(1+z_e)}{(1+z_\mu)(1-z_e)}
 =\frac{(1+r)^2}{r}=(L+L^{-1})^2.
$$

The direction of energy release selects the larger root $L=(\sqrt S+\sqrt{S-4})/2$. The stored strengths give $S=40835.4615229$ and **$L=202.072911342$**. The logarithmic inverse sensitivity is $(1+r)/(2(1-r))\simeq0.50002449$. These are free-level matrix elements. Distinct propagators, occupations or field transfer in the two channels could spoil the cancellation.

## A second inversion from a partial width

Use the [local tree approximation](weak_rates.md) with canonical external legs, distinct massless neutrinos and common coefficient $C=2/v^2$ for left-projected currents. The flat continuum partial width is $\Gamma_{\mu e}/M=(CM^2)^2 f(r)/(1536\pi^3)$. Compare it with the **separate** free compact crossing using the same scalar normalization. Eliminating $M/v$ gives

$$
 B=\frac{32\pi^3}{27}\frac{\Gamma_{\mu e}}M(vR_*)^4
  =\frac{(1+r)^2}{(1-r)^4} f(r).
$$

Here $B$ denotes a dimensionless product. The field used for the orbital measurement does not enter it. An independent contact strength multiplies the right side by $(Cv^2/2)^2$.

Set $x=r+(1-r)s$ in $f(r)=12\int_r^1 (1-x)^2(x-r)^2\,dx/x$ and average the transformed integrand at $s$ and $1-s$. Then

$$
 B=24(1-r^2)\int_0^1
 \frac{s^2(1-s)^2}{1-[(1-r)/(1+r)]^2(2s-1)^2}\,ds .
$$

The prefactor strictly decreases, the positive integrand never increases, and the endpoint values of $B$ are 1 and 0 by continuity. The inverse is unique. The printed values $\Gamma_{\mu e}/M=2.85068477128\times10^{-18}$ and $vR_*=9884.35719806$ give 0.999951079589. The orbital ratio gives 0.999951079591. Inversion of the first value before further rounding gives **$L\simeq202.072907$**. The slope $d\log B/d\log L\simeq9.7742\times10^{-5}$ amplifies input rounding by a factor of about 10,231 in the inverse.

## What remains independent

The [local lepton projection](family_magnetic.md) gives $(a_\mu-a_e)/(4a_e^2)=C_{2\mu}-C_{2e}+O(\alpha/\pi)$, with saved leading term **1.08693999885**. Neither inversion fixes a transverse vertex or supplies the separate tau mass ratio required by this projection. The finite harmonic, orbital slope and spin precession probe different observables.

The 14 December 2026 Operation Muon inclusive-motion argument (archive revision `f3a9238d`, `artifacts/operation_muon_inclusive_motion_20261214`) is consistent with this separation. For one resolved parent momentum $P$, let $D$ be its decay rate matrix and $M_i$ the rate weighted by each daughter's four-momentum. Local conservation gives $\sum_i M_i=P D$ before spin contraction. The same loss factor divides out of the mean momentum of survivors at that momentum. A spread can leave $-\operatorname{Cov}(P,d)$ for conditional rate $d$. Field work, spin transport and other channels still need accounting. These diagnostics do not give a physical lifetime.
