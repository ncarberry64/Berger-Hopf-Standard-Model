# Can the same contact create and remove a charged pattern?

[Study](BHSM_CAPTURE.md) · [Angular relation](loop_charge_orientation.md) · [Matrix elements](../src/bhsm/systems/capture_transition.py) · [Live response](../src/bhsm/systems/capture_response.py) · [Tests](../tests/test_systems_capture.py)

## Foresight from the outgoing state

If the excitation is gone, its occupation relative to the chosen environment must be gone as well. Earlier runs evolved two signed columns together. Their difference $\Delta$ obeys $i\dot\Delta=[H,\Delta]$, preserving its spectrum even for time-dependent Hermitian $H$. Neither an overlap nor a temporary disappearance of the electric signal can remove those two occupations.

Instead follow the full occupation $P$ relative to a specified reference $P_0$. Direct subtraction gives

$$
 i\dot\Delta=[H,\Delta]+[H,P_0]-i\dot P_0,\qquad \Delta=P-P_0.
$$

A reference following the same motion has zero extra source. For a fixed occupied column $v$ and an empty $u$, set $\psi=a u+b v$ with $|a|^2+|b|^2=1$. Relative to $vv^\dagger$,

$$
 \Delta=|a|^2(uu^\dagger-vv^\dagger)+ab^*uv^\dagger+a^*bvu^\dagger .
$$

Its nonzero eigenvalues are $\pm|a|$. The off-diagonal operator is the earlier [two-ended transition](differential_link.md). The transition element $\langle u|\delta H|v\rangle$ can change the occupation. The reverse element is its complex conjugate. This fixed-reference test assumes an allowed slot and a consistent subtraction of the stationary reference sources. A physical vacuum and a physical positron still require identification.

For the linked pair the two rotation inventories change by $|a|^2(5,-5)$. A direct transition needs the joint angular phase $e^{5i(\phi_1-\phi_2)}$ or its conjugate. The saved rotationally symmetric histories cannot supply it. Even the earlier fourfold motion preserves the second angle. In the free basis of the [geometric comparison](capture_geometry.md), put $q=\sqrt{2772}\,z_1^5\bar z_2^5$. The direct clock term $\{q,H_0\}/2$ has zero element since the two energies sum to zero. The scale term has magnitude

$$
 M_s=|\langle u|\mu q M|v\rangle|=6\mu(6.5)/(E_0\sqrt{2772})=0.0000508192 .
$$

The current coupling to the transverse field $qK_3$ has magnitude $M_s/6.5$. Both follow by multiplying the two orthogonal mass vectors. The scale and electromagnetic perturbation can therefore act on the same transition. No gravitational conversion of a bare seed has been assumed.

## Hindsight on the old balanced release

Take a free reference filling the negative spectrum. For the [old preparation](loop_charge_cycle.md) the weight $w$ in negative levels of the added wave is 0.15090196. The reflected removed wave has the same weight in positive levels. In their distinct angular sectors the candidate occupied operator $P_-+uu^\dagger-vv^\dagger$ has exceptional eigenvalues $1\pm\sqrt w$ and $\pm\sqrt w$. It exceeds the allowed interval $[0,1]$ by 0.38846. The previous signed-wave calculation still tests separation. It cannot be reinterpreted as this particular filled reference's creation event.

There is also a cutoff-independent energy bound at unit scale with zero field. In the required signs and angular sectors the lowest states have probabilities $p_0=63/64$ and $q_0=1/64$ in the child half. If the prepared probabilities coincide at $p$, splitting each inner product between halves bounds the sum of the two ground weights by

$$
 (\sqrt{p_0p}+\sqrt{q_0(1-p)})^2+
 (\sqrt{q_0p}+\sqrt{p_0(1-p)})^2\le1+\sqrt{63}/32 .
$$

The next energy is $E_1=\sqrt{7.5^2+\mu^2}$. The cost is at least $2E_0+(E_1-E_0)(1-\sqrt{63}/32)=13.75196$ versus the saved release's 12.99947. Direct population of a separated wave avoids the equal-density premise.

For a single occupied orbital let $p_T$ be its weight on the positive $T$ leg. If all terms except $\mu Fs M$ preserve that leg, Cauchy gives $|d(\arcsin\sqrt{p_T})/dt|\le\mu\|Fs\|_\infty$. The free initial and final angles differ by $\pi/2-\arctan(\mu/6.5)$. At unit clock and scale the one-orbital transfer takes at least 560.59 optical cycles. Its eight-cycle squared overlap is bounded by $\sin^2(\arctan(\mu/6.5)+16\pi\mu)=0.00050544$. This is another conditional restriction, independent of the earlier eight-cycle persistence experiment. Breaking the seed can change the domain and the applicable evolution.

## Resolve the outgoing waves

Use the [stationary optical states](circulation_moving.md). The annihilation current in this comparison is $v^\dagger T\boldsymbol\sigma u$, distinct from the difference of the two diagonal currents. For the linked harmonic use the unit Hopf one-form $\eta$ and normalized scalar harmonics $f_k$ proportional to $qP_k^{(5,5)}(2y-1)$. Let $l=10+2k$, $L=l(l+2)$, $A=f_k\eta$, $B=\nabla f_k\times\eta$ using the metric to identify vectors. The two forms are transverse because $K_3 f_k=0$ and $K_3$ is Killing. They have orthogonal squared norms $1,L$, with $\operatorname{curl}A=2A+B$ and $\operatorname{curl}B=L A$. Thus use

$$
 e_\sigma=(\sigma A+B)/\sqrt{\sigma^2+L},\qquad
 \sigma=-l,\ l+2,\qquad \omega=|\sigma|.
$$

For each angular sector these and the scalar gradients span the corresponding components. Equivalently the transverse part orthogonal to $\eta$ is the rotated gradient on the base two-sphere. The numerical projection checks the current norm including its longitudinal part and the continuity relation between its divergence and $2E$ times the transition density. Reconstructing the missing stationary columns at orders 12 and 20 changes the resolved projections by less than $10^{-14}$.

For the free linked columns the current lies along $q K_3$ with coefficient $-6\mu/(E_0\sqrt{2772})$. At coincident passage together the spatial factor is instead $6z_1^{10}(1,i,0)$ in the invariant frame up to phase, times $\mu/E_0$. It is transverse of curl $+12$ by the invariant derivatives. The squared norm ratio is $(72/11)/(36/2772)=504$. For coincident opposing passage the factor is $6y^5 K_3$, giving ratio 252. Both are comparisons of free matrix elements. Cancellation of diagonal fields does not force a zero transition current.

Canonical normalization of one transverse quantum gives $g_\sigma=\sqrt{\lambda/(2\omega)}\,\langle e_\sigma,j_{vu}\rangle$, or a factor $\sqrt{\alpha_{\rm opt}/(\pi\omega)}$ times the current projection. The leading stationary magnitudes are $6.6421\times10^{-8}$ at curl $-10$ and $6.6385\times10^{-8}$ at $+12$. The [complete stationary energy](circulation_stress.md) is 12.99947281307. The column gap is 12.99894552139. Using the latter as the total would mishandle the field energy.

### A restriction for any number of free quanta

In the invariant frame curl is $2+U$ with $(Ua)_i=\epsilon_{ijk}K_j a_k$. The frame bracket $[K_i,K_j]=-2\epsilon_{ijk}K_k$ gives $U^2=-2U-\Delta$ on divergence-free fields. Scalar coefficient degree $l$ therefore has curl $l+2$ or $-l$ with the zero mode excluded. Under the antipodal map the frame is preserved and the parity is $(-1)^l=(-1)^\omega$. A mode of angular weights $m_1,m_2$ has the same parity $(-1)^{m_1+m_2}$. Products multiply these signs. Any free-photon final state with unchanged spectators and total angular numbers $(5,-5)$ must have an **even integer** optical energy. Neither stationary energy above matches. This argument concerns the closed unit optical reference. It fails if the parent changes its inventory, the domain changes or other products participate.

With continuous classical actions the same counting does not apply. At frequencies 12 and 14 with the same angular labels the equations $N_{12}+N_{14}=1$ and $12N_{12}+14N_{14}=12.99947281307$ admit 0.500264 and 0.499736. These are possible nonnegative actions. They are neither photon counts nor a transition law.

### A bound with one retained pair and free light

Take a Hermitian block with one pair energy $M_p$, the diagonal photon energies $\Omega$ and coupling $g$. Starting in the pair, $\|(H-M_p)\psi(t)\|=\|g\|$. On the photon block this gives $\delta\|a_{\rm light}\|\le2\|g\|$, $\delta=\min|\omega-M_p|$. Unitarity gives the same maximum transfer in the reverse direction. Bessel's inequality bounds $\|g\|^2$ by $\alpha_{\rm opt}\|j_{vu}\|^2/(\pi\omega_{\min})$. With the numerical stationary spinors the resulting squared-transfer estimate is below $3.89\times10^{-14}$ for either energy convention. This limited model omits recoil, multiple matter levels and the actual loss of contact.

## Let a neutral parent respond

As a separate first-order calculation start from the neutral isotropic unit optical comparison. Use the earlier [scalar equations](selection_joint.md) for just the matching harmonic $q$, with $L=120$, $\gamma=\lambda/3$, $b=6/\gamma$, $D=240/\gamma$ and $K=708/\gamma$. Here $\gamma$ is the optical gravity coefficient, unrelated to the dimensional surface stiffness of the collision test. Include the one changing reference occupation, both signs of each transverse oscillator and the scalar ray response. This tests the onset of the transition around the neutral state. It does not linearize the de-encapsulation event itself.

The normalized two-point average of $q$ along complete isotropic rays solves the radial degree-ten scalar equation on the three-sphere. It equals $\sin(11t)/(11\sin t)=\sum_{k=-10,-8,\ldots,10} e^{ikt}/11$ by regularity and normalization at zero. The [direct orbital integration](../tests/test_systems_capture.py) checks every coefficient. At background intensity $I=3/(2\gamma)$ the ray residues are $B_k=4Ik/11$. Drop $k=0$, set $C_k=\sqrt{|B_k|}$ and $\epsilon_k=\operatorname{sgn} k$.

Let $c$ be the infinitesimal coherence, $f$ the signed-frequency Maxwell coordinates with $\omega=(10,12,-10,-12)$ and $g$ the two free couplings repeated for each sign. The ray coefficients are $r_k$, the scale $u$ and the clock $h$. Use

$$
 \begin{aligned}
 i\dot c&=2E_0c-g^T f+M_s u,\\
 i\dot f&=\omega f-\operatorname{sgn}(\omega)g c,\\
 i\dot r_k&=kr_k+\epsilon_k C_k h,\qquad Du=C^Tr,\\
 b\ddot u&=M_s c-Ku-Dh .
 \end{aligned}
$$

Since $\sum B_k=0$, differentiating the constraint gives $Di\dot u=\sum kC_k r_k$ and

$$
 (D^2-b\sum k B_k)h=D(M_s c-Ku)+b\sum k^2 C_k r_k .
$$

Write $i\dot z=A z$ after elimination. The signed form $G$ counts $|c|^2$, the signed light and ray norms and $-2b\Re(\bar u i\dot u)$. The two angular changes are $(5,-5)z^\dagger Gz$. The symmetric energy matrix $H=GA$ agrees with the independent field, matter and ray energies, including $-K|u|^2-b|\dot u|^2$ and the two interaction terms. Both forms are conserved. Numerically $\lambda_{\min}(H)=1.97082$.

A unit coefficient of the positive frequency-12 wave gives $|c(\pi)|^2=1.75949\times10^{-14}$. Starting in the transition gives the same coefficient squared in that wave. This follows from the transpose symmetry of $G e^{-itA}$. The unit coefficient normalizes a linear response, with actual perturbations taken small. The parent has a nonzero response, but no resolved resonance at the transition energy.

For a time-independent check put $e_0=(1,0,\ldots)$, $M=2E_0$, $d=(A-M)e_0$, $m=\lambda_{\min}(H)$ and $\delta$ the smallest singular value of the complementary block of $A-M$. The $H$ norms of $z$ and $(A-M)z$ are conserved. Starting in $e_0$, the complementary coordinates have norm at most

$$
 \big[\sqrt{d^\dagger H d/m}+\|d\|\sqrt{M/m}\big]/\delta .
$$

The square is about $4.61\times10^{-13}$ for this 15-coordinate matrix. This bound concerns the retained coordinate norm in the stated normalization. The checks are numerical, without directed rounding. Other angular channels, nonlinear motion, a change of the carrier or other final products remain open.
