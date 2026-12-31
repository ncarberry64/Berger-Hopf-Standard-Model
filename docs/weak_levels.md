# When can the finite surface carry the outgoing states?

[System result](BHSM_WEAK.md) · [Continuum comparison](weak_rates.md) · [Level calculation](../src/bhsm/systems/weak_levels.py) · [Moving history](../src/bhsm/systems/weak_history.py)

The stored reference uses a closed round space. Even a massless spinor has a nonzero lowest energy there. We can ask both whether the lowest charged excitation can supply the energy and whether the [same weak contact](weak_matching.md) has a nonzero matrix element. This is a test of that local interaction on the intrinsic geometry. Deriving it from the full charged propagator on this surface remains open.

## First equality of energies

Use the [round spinor convention](slice_current.md) $H=mX+pZ$, $p=\pm(n+3/2)/R$. Hold $R$ and the common real scalar amplitude $v$ fixed. Work to leading order about free modes, with one lowest charged parent of mass $M$, one lighter charged daughter of mass $m$ and two distinct massless neutral species. Assume no blocking, bath energy or spectator recoil. At fixed $R$ the smallest final energy puts all three daughters at level zero. Set $x=(MR)^2$ and $r=(m/M)^2$. Energy equality requires
$$
 \sqrt{x+9/4}=\sqrt{rx+9/4}+3,\qquad
 x_*=\frac{18(1+r)}{(1-r)^2}.
$$
Squaring once gives $6\sqrt{rx+9/4}=(1-r)x-9$. Substitution verifies the positive root. The energy difference grows strictly with $x$ for $0\le r<1$, since $1/\sqrt{x+9/4}>r/\sqrt{rx+9/4}$. No higher level can give an earlier equality. Above this first crossing the spectrum is still discrete. Equality for one set of levels is a resonance, and a continuous decay law needs its own limit.

## The spin selection test

For a left-handed massless field the positive frequency neutrino uses sign $-$ and the negative frequency antineutrino mode uses sign $+$. A positive-energy charged mode with signed $p$ has left probability $(1-p/E)/2$. Use unit-norm spin columns and strip $V^{-1/2}$ from each, $V=2\pi^2R^3$. One sign of Killing spinors can be made constant in a global frame. The other is the defining $SU(2)$ matrix $g$ on the round three-sphere, up to constant bases or inversion. Indeed the defining and constant columns solve the opposite Killing equations in a group frame, with relative derivative of magnitude $1/R$.

Let $a,b,c,d$ be the local columns for neutrino, parent, charged daughter and antineutrino respectively. The Pauli identity reduces the spin part to
$$
 (a^\dagger b)(c^\dagger d)-\sum_i(a^\dagger\sigma_i b)(c^\dagger\sigma_i d)
 =2[(a^\dagger b)(c^\dagger d)-(a^\dagger d)(c^\dagger b)] .
$$
Average this **amplitude** over the sphere before squaring. In a frame where $+$ is constant, equal parent and daughter signs give one or three factors of $g$ or its conjugate. The integral vanishes by $g\mapsto-g$. For parent $+$ and daughter $-$ the two determinants are constant since $\det g=1$. For the opposite signs use $\int\bar g_{ij} g_{kl}=\delta_{ik}\delta_{jl}/2$. The [calculation](../src/bhsm/systems/weak_levels.py) integrates these moments exactly using the eight signed coordinate axes on the unit quaternion sphere. The first and third moments vanish and the second moment is $I_4/4$.

For an arbitrary unit incident spin, summing the three final spin indices gives $0,8,2,0$ in sign order $++,+-,-+,--$. Multiply by the two left probabilities and $C^2/V^2$ for the squared matrix element. At the crossing both opposite-sign combinations survive for the stored positive masses. The result does not assume a measured lifetime or a density of final states.

| Channel | First $MR$ | First $vR$ | Multiple of reference $vR$ |
|---|---:|---:|---:|
| Tau to electron | 4.242641 | 593.776 | 2.82843 |
| Tau to muon | 4.265684 | 597.001 | 2.84379 |
| Muon to electron | 4.242797 | 9884.357 | 47.08374 |

The [saved scalar preparation](shared_higgs.md) chose $M_\tau R_i=3/2$. The ratios in the last column compare with that particular control. They do not set a physical radius. Changing the common unit of mass and inverse length leaves $vR$ invariant.

## Can the saved motion reach the crossing?

Use only the unperturbed interior of the [stored path](../artifacts/systems/slice_path.json) and the [coupled scalar equations](../src/bhsm/systems/shared_higgs.py). The 369 interior log radii and their midpoint values lie between $-0.006$ and zero, so $0.994<R<1$. The elapsed proper time $T$ is below $0.00015$. With $z=a+ib$ the homogeneous scalar, its canonical momentum $P$ and $W=2\pi^2 R^3v_0^2$, the fixed preparation gives
$$
 200<v_0<215,\quad 750000<W<950000,\quad
 m_f^0=Y_fv_0/\sqrt2\le m_\tau^0<1.51,\quad |p|<1.51.
$$
Write the equations as $\dot z=P/W$ and $\dot P=-W(v_0^2/8)(|z|^2-1)z-2\sum_f m_f^0(x_f+i y_f)$. The Bloch vectors have unit length, $z(0)=1$ and $|P(0)|\le3$. Under the trial $|z-1|\le d=10^{-9}$ define
$$
 F=950000\,\frac{215^2}{8}(2d+d^2)(1+d)+2(1.51)\sum_f Y_f/Y_\tau .
$$
Then $|z-1|\le T(3+TF)/750000<d$. The continuous state and momentum pass through the prescribed geometry jumps, so the strict bound closes on the whole interval. The code uses a slightly tighter upper bound for $v_0^2$. Thus every instantaneous $m_f^0|z|R$ stays below **1.511**. This uses the old equations and stored path directly, without fresh time evolution. It bounds the instantaneous free spectrum. Energy conservation of a static state cannot be imposed on the moving system.

## What can still change over finite time?

As a separate probe suppose the contact tracks the scalar instantaneously, $C(t)=2/(v_0^2|z|^2)$. The saved scalar is a background for this test. It is not re-solved with extra charged occupations. Use unblocked test states formed on the local branches at the start, propagated continuously in the same clock, with normalized angular modes. For the $+,-$ charged signs pick a nonzero determinant pair with spatial contraction $2$. The first-order time integral has an overall phase and an integrand
$$
 \frac{4}{W(t)|z(t)|^2}\,\ell(t).
$$
Here $\ell$ is the product of the two charged left amplitudes with the appropriate conjugation and the two neutral phases. Its initial phase can be chosen real positive. The initial magnitude is at least
$$
 \frac12\sqrt{1-1/\sqrt{1+(Y_h/Y_\tau)^2}}
$$
because the light negative-sign left probability is at least $1/2$. This lower bound exceeds $0.021$ for both possible parents. The two charged generators have norm below $2.14$ and the two neutral frequencies are below $1.51$. Unitary transport and the product rule give $|\ell(t)-\ell(0)|\le T(2\cdot2.14+2\cdot1.51)<0.0011$. No phase can cancel the full integral. The changing radius enters through the normalized volume and the generator, with spinors continuous in the volume-rescaled variables.

Using the real part for the lower bound and $|\ell|\le1$ for the upper bound gives **$10^{-11}<|\mathcal A^{(1)}|<8\times10^{-10}$** for this one spin choice in each channel. The [record](../artifacts/systems/weak.json) retains the rational bounds. This is a first-order coefficient in a specified test. It supplies neither a decay probability nor a physical lifetime. It shows why a finite-time response can coexist with the absence of a stationary resonance.
