# Minimal projections for three charged leptons

The [response module](../src/bhsm/systems/lepton_response.py) asks which parts of the returned inverse kernel can be observed. Two real mass differences and three independent soft projections suffice at first order under the conditions below. The saved finite-time kernels support a separate conditional test of those directions. They do not supply poles or a magnetic moment.

## Work backward from a normalized branch

Use the [three-pole consumer](../theory/charged_lepton_pole_observable_bridge.md), including its admission and covariance checks. Require one state, clock, renormalization scheme, scale map **and numerical multiplier**, and perturbation across all three records. Producers must certify the identifiers and the common action, domain, gauge, units and subtraction. In particular, a covariance of errors in the pole estimates is distinct from a fermion state covariance. The API checks compatibility of supplied records. It cannot authenticate the producer.

For one reduced simple pole let the inverse kernel be $D(z)$, with $z=M^2-iM\Gamma$, $Dr=0,\ l^\dagger D=0,\ K=D_z$. Write $n=l^\dagger Kr\ne0$, $P=rl^\dagger/n$, and $[B]=\mathrm{tr}(PB)$. The fixed-coordinate perturbation is $X=\partial_\epsilon D|_z$, including induced changes of fields and domain. Differentiating both null equations gives

$$
 \dot z=-[X],\qquad h=\dot{\log M}=\Re\dot z/(2M^2),\qquad
 A=X+\dot z K,\qquad [A]=0 .
$$

Taking the real part **after** dividing by the kinetic normalization matters for complex legs. For the two log ratios use $(h_\mu-h_e,h_\mu-h_\tau)$. The common logarithmic scale cancels.

Assume the charge has been factored out and the [soft-transfer projection](../theory/muon_minimum_pauli_readout_20260930.md) has been justified on this branch. Let $C$ represent the Dirac charge and $T$ the coefficient of $i\sigma^{\mu\nu}q_\nu$ **without** a factor $1/(2M)$ in the basis. These matrices act on the same reduced legs. Write $c=[C]=1,\ b=[T]/c$, with the dispersive test $a=2M\Re b$. The inputs $\dot C,\dot T,\dot K$ are total derivatives along the moving pole, including spectral motion, the soft projector and all induced terms except the two reduced leg derivatives calculated below. The assignment of a dispersive measurement to an unstable state needs separate proof.

Take any generalized inverse $B$ with $DBD=D$. The two leg changes are $-BAr,-l^\dagger AB$ up to null vectors. For any centered matrix $U$ with $[U]=0$, both null-vector freedoms and the derivative of $1/n$ drop out. Thus

$$
 \mathcal L(U,V)=[V-ABU-UBA],\qquad
 \dot b=\mathcal L(T-bC,\dot T-b\dot C)/c,\qquad
 \dot a=2M\Re(\dot b+hb).
$$

The centering coefficient in $V$ is held at the reference value. Since $[K]=1$ identically, the moving charge test is $\mathcal L(C-K,\dot C-\dot K)=0$. This checks the parallel residue change omitted by the centered ratio. The implementation uses two reduced solves via a singular-value decomposition. The formulas also give a single adjoint contraction of the return $A$, namely $-\mathrm{tr}[(BUP+PUB)A]$. No derivative of an arbitrarily phased eigenbasis is needed.

**Minimality.** A common unit change with $h_f=h,\ \dot T_f=-hT_f$ and stationary normalized legs and charge leaves all five outputs unchanged. Conversely, independent simple-pole shifts can generate either relative mass direction. At fixed poles, independent additions $\dot T_f\mapsto\dot T_f+\eta_f C_f/(2M_f)$ shift the corresponding real soft responses by $\eta_f$ without changing the charge tests. This proves rank five for unrestricted first variations of these readouts. It does not posit three new couplings or show that the action realizes all five variations. A rank-two spin pair must first be reduced consistently. At exactly zero transfer the Pauli tensor vanishes. A legitimate soft limit, including the external kinematic derivatives and omitted tensor error, is essential.

## A conditional test on the saved ratios

Use the canonical local vacuum with one normalized photon and fixed charge. For the mass-dependent lepton contribution at order $(\alpha/\pi)^2$, take the single vacuum-polarization insertion reviewed in [Aoyama et al., section 6.3.1, Eq. 6.10](https://arxiv.org/html/2006.04822v2#S6.SS3.SSS1). Only the functional form is used. In the subtracted parameter representation the contribution of family $j$ to family $i$ is

$$
 I(r)=2\int_0^1\!\!\int_0^1(1-z)v(1-v)\log(1+u)\,dv\,dz,\quad
 u=\frac{r^2z^2v(1-v)}{1-z},\qquad r=M_i/M_j .
$$

The universal term is constant. Differentiating with respect to $\log r$ replaces $2\log(1+u)$ by $4u/(1+u)$, bounded by four. Thus $0<w_{ij}=dI/d\log r<1/3$ and

$$
 (\delta C_2)_i=\sum_{j\ne i} w_{ij}(h_i-h_j).
$$

This directed Laplacian annihilates only a common change. At indices $i,j$ maximizing and minimizing $h$, the corresponding output difference is at least $(w_{ij}+w_{ji})(h_i-h_j)$. Therefore the spread of the three coefficient changes bounds the spread of the three log changes from below. Integrating along the straight segment in log masses proves global injectivity modulo scale for these three coefficients. The extreme indices of the displacement stay fixed, and one of the reciprocal ratios is always at least one, so the sum of weights is at least $w(1)>0$. Additional transverse or environmental terms can cancel these responses.

`audit(baseline)` reads only the saved action family block. On a 96 by 48 grid over $0\le z\le1,\ 0\le v\le1/2$, the rational factor $u/(1+u)$ increases in both variables and the ratio. Use opposite corners and opposite endpoints of the input intervals, round down and up on the $10^{-16}$ grid, integrate the polynomial weight exactly and double by reflection. Boundaries have zero area. This encloses all six derivatives without evaluating logarithms or subtracting close anomaly values.

At the [saved tree ratios](../artifacts/systems/baseline.json), the local spread gain exceeds **0.23312**. The muon coefficient change along $(\delta t,\delta u)=(8,-1)$ exceeds **2.54535** before the coupling factor, even though the log invariant stays fixed. The audit also applies the muon row $(-w_{\mu\tau},w_{\mu\tau}+w_{\mu e},-w_{\mu e})$ to the [saved scalar and motion directions](systems_charged.md), after removing their declared scales. Their signs reverse. This checks overlap of directions only. Computing a moment from those finite-time probes would require the missing map to normalized poles. Neither the local bubble nor its derivative should be added again if already present in the returned vertex.

Run `python -B -m pytest -q tests/test_systems_lepton_response.py`. The tests use an independently differentiated moving pencil, a charge-preserving transverse counterexample and a separate adaptive integral. The numerical kernel contractions use floating arithmetic and are diagnostic. Only the conditional grid bounds use outward rational arithmetic.
