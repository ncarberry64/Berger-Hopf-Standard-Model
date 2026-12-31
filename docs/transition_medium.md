# When does a population persist by replacement?

[Transitions study](BHSM_TRANSITIONS.md) · [Saved weak results](../artifacts/systems/weak.json) · [Calculation](../src/bhsm/systems/transition_medium.py) · [Tests](../tests/test_systems_transition_medium.py)

**The same charged interaction can populate a mode, empty it or exchange particles while its average population stays fixed.** The surrounding occupations determine which incoming particles are available and which outgoing slots remain free. Two baths with the same neutrino number can even reverse which loss process dominates.

This is a conditional continuum calculation using the [saved local weak current](weak_rates.md) for muon to electron, tau to electron and tau to muon. Use the same real coefficient for each forward and reverse pair, canonical external states, massless neutral species in the weak flavor basis and no coherent flavor evolution. The reaction model assumes incoherent on-shell transitions, negligible memory and independent slot occupations. An isolated finite resonance requires amplitude evolution. No thermal environment or irreversible approximation is selected by the saved geometry.

## One matrix element in both directions

For heavy charged species $h$ and lighter $l$, orient both processes toward loss of $h$. The collision below reverses the direction of the [saved production cross section](weak_rates.md). That collision and inverse decay use different incoming states.

| Process | Gain factor $g$ | Loss factor $d$ |
|---|---|---|
| $h\rightleftarrows l+\nu_h+\bar\nu_l$ | $k n\bar a$ | $(1-k)(1-n)(1-\bar a)$ |
| $h+\nu_l\rightleftarrows l+\nu_h$ | $k n(1-a)$ | $(1-k)(1-n)a$ |

Here $k,n,a,\bar a$ are occupations of $l,\nu_h,\nu_l,\bar\nu_l$ in the specified momentum and spin slots. Write $p$ for the heavy occupation. An annihilation requires an occupied slot and a creation needs an empty one. Taking the expectation of the squared fermion creation and annihilation product in independent slots gives $(1-p)g$ and $p d$. The adjoint has the same squared matrix element between the same states. Use its positive weight with the common momentum-conserving measure to integrate $g,d$ into $G,L$. Then
$$
 \dot p=G(1-p)-L p.
$$
This equality uses the invariant transition measure before dividing by incident fluxes. The two collision cross sections generally differ. A bath with correlations can also invalidate the product rule. An equal mixture of the bit strings $101$ and $010$ for the three bath slots has every marginal at one half. Both fluxes vanish, whereas independent slots would give $g=d=1/8$.

The [reaction inventory](../src/bhsm/systems/transition_medium.py) counts the three charged species, the three neutrinos and the electron and muon antineutrinos. Every event conserves charge and the three family numbers $N_l+N_{\nu_l}-N_{\bar\nu_l}$ with absent species omitted. Its four-momentum delta function transfers exactly the opposite energy and momentum to the bath. Prescribing the bath requires an external account for replenishing it. Write $D_{hl},C_{hl}$ for the particle-number changes in decay and collision. Then
$$
 D_{\tau e}=D_{\mu e}+C_{\tau\mu},\qquad
 C_{\tau e}=C_{\mu e}+C_{\tau\mu}.
$$
These are inventory identities. They imply no equality of rates. The two decay rows for $\mu e,\tau\mu$ are independent on the antineutrino columns. The two corresponding collision rows are independent on the electron and tau columns. Thus the six rows have rank four and the four independent conserved counts exhaust the linear species invariants in this restricted set.

## A reversible bath test

For occupations with odds $f/(1-f)=\exp[-\beta(E-\mu)]$, assume the same temperature and $\mu_{\bar\nu_l}=-\mu_{\nu_l}$. In either process energy conservation gives
$$
 \frac{g}{d}=\exp[-\beta(E_h-\mu_l-\mu_{\nu_h}+\mu_{\nu_l})].
$$
At fixed heavy momentum this ratio also holds after integration wherever the loss is nonzero. The condition for zero net flux in every open pair is that $\mu_h-\mu_{\nu_h}$ be common across the connected charged families. At fixed heavy energy the two tau daughter channels should therefore infer the same equilibrium odds. With different chemical potentials, opposite net fluxes can cancel in the tau count and still change the surroundings.

For a concrete test take the heavy particle at rest, all chemical potentials zero and $\exp(\beta M/3)=2$. Equal energy $M/3$ for the three decay products is kinematically possible with the saved small mass ratios. For collision choose incident $\nu_l$ energy $M/3$ and outgoing energies $2M/3$ each. The two final momenta can add to the incident one. The respective $(g,d)$ are $(1/27,8/27)$ and $(2/75,16/75)$. Both give $p=1/9$ in equilibrium with positive exchange in both directions. A completely filled light charged slot and an empty $\nu_h$ slot instead give $g=d=0$ at that same $p$. The count alone cannot distinguish these cases.

## Invert two preparations without assuming a fixed rate

Assume a prescribed bath history unaffected by the two probe preparations, with finite total hazards. Let $B$ be the final occupation from an initially empty slot, $A$ that from an initially full slot and $S$ the probability of no loss event given initial occupancy. These refer to the jump description of the slot. No observer label on identical fermions is required.
$$
 D=A-B=e^{-\int_0^T(G+L)\,dt},\qquad
 B=\int_0^T G(t)e^{-\int_t^T(G+L)\,du}\,dt,\qquad
 S=e^{-\int_0^T L\,dt}.
$$
Thus $0\le B<A\le1$ is necessary. Bounding the loss attenuation inside the integral between $S$ and one gives $S-D\le B\le1-D/S$, or
$$
 \boxed{\frac{A-B}{1-B}\ \le S\le A}.
$$
For constant rates the two preparations determine $S=D^{(1-A)/(1-D)}$ when $D<1$. For a changing bath the interval is sharp within this Markov class. A gain pulse maps $p$ to $1-g(1-p)$ with attenuation $g$. A loss pulse maps it to $Sp$. Use gain, loss, gain in sequence with $g_2=(1-A)/(1-S)$ and $g_1=D/(Sg_2)$. Inside the interval both are in $(0,1]$. At $S=1$ use $g_2=1$. These controls can be realized in the selected cells by filling all three decay bath slots for pure gain or emptying them for pure loss, suppressing the crossed collision by filling or emptying its third slot in the same order.

For $B=1/4$ and $A=3/4$ the exact survival range is $[2/3,3/4]$. The two extremal histories have the same total exposure $\log 2$. The order of filling and emptying determines how much of the observed occupancy represents replacement. A third time-resolved reading or a flux record can test an assumed history.

## Reverse collision versus spontaneous loss

Consider a different preparation. The heavy lepton is at rest and unpolarized. Only $\nu_l$ is supplied by the bath, isotropically, with one active helicity, $0\le f_\nu(z)\le1$ and energies $z=E_{\nu_l}/M\le1/2$. All final slots are empty. The spontaneous channel emits $\bar\nu_l$, so this particular bath leaves its decay unblocked. No other loss channels are counted.

Set $r=(m/M)^2$, $u=s/M^2=1+2z$. At the same $s$ the two-body phase-space momentum ratio reverses and the initial spin multiplicities agree. Hence the reverse cross section for depletion is the saved formation cross section times $(u-r)^2/(u-1)^2$. Its finite threshold limit comes from canceling the double zero. With unit relative speed, the one-helicity density element is $M^3 z^2 dz/(2\pi^2)$. Divide the scattering loss $L_C$ by the saved spontaneous partial width $\Gamma_{hl}$ and use the [printed phase factor](weak_rates.md) $f(r)$ to obtain
$$
 \frac{L_C}{\Gamma_{hl}}
 =\frac{96}{f(r)}\int_0^{1/2} z^2 f_\nu(z)\frac{(1+2z-r)^2}{1+2z}\,dz.
$$
The common interaction strength cancels. This also gives the exact weighted occupancy required for the two losses to agree. The assumed contact must apply throughout this energy band.

For a fixed number of neutrinos, the weight per particle increases with energy because $d[(u-r)^2/u]/du=1-r^2/u^2>0$. Exchanging occupation from any higher occupied state to a lower empty one reduces the integral. Fill a fraction $\eta$ of the available states. Its minimum is attained by filling from zero to $\eta^{1/3}/2$, its maximum by filling from $(1-\eta)^{1/3}/2$ to $1/2$. At $\eta=1/7$ both cases have density $M^3/(336\pi^2)$ within each channel. The energies differ. The mass unit changes between charged parents.

| Channel | Lowest seventh | Highest seventh | Entire band |
|---|---:|---:|---:|
| Muon to electron | 0.7956 | 1.1290 | 7.0012 |
| Tau to electron | 0.7955 | 1.1288 | 7.0000 |
| Tau to muon | 0.8141 | 1.1571 | 7.1719 |

The table gives scattering loss divided by the corresponding spontaneous loss. On the saved inputs the dominant process changes in **all three** comparisons with identical neutrino counts. The calculation bounds cube roots by rational bisection and integrates $u-2r+r^2/u$ using the two endpoint bounds on $1/u$. The recorded intervals concern the printed inputs only. Independent quadrature from the saved cross sections and widths checks these bounds. The energy profiles are diagnostic controls. No observed abundance, complete lifetime or physical environment is inferred.
