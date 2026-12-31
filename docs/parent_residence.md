# How long can the parent stay near a charged resonance?

[Parent motion](BHSM_MOTION.md) · [Prescribed passage](passage_cycle.md) · [Saved input](../artifacts/systems/passage.json) · [Calculation](../src/bhsm/systems/parent_residence.py) · [Tests](../tests/test_systems_parent_residence.py)

**Reaching the resonances and having time to load the field are separate conditions.** In a closed round Einstein comparison with nonnegative total pressure, the saved three-mode field can gain less than 0.016% occupation through an entire expansion and return, for either heavy particle. This includes any intervening exchanges. A field held near half occupation in the prescribed experiment requires a different pressure history or a change to the model.

## The clock from both Einstein equations

Use the [four-dimensional comparison](axis_gravity.md) with fixed positive $\kappa$, zero cosmological term, a homogeneous compatible source and $R>0$. In volume $2\pi^2R^3$ let $E$ be total proper energy and $\Pi$ the integral of the **sum** of the three spatial pressures. For isotropic pressure $P$, $\Pi/E=3P/\rho$. Include every sector once. These conditions concern the whole source, including the support of the parent.

Set $d\tau=dt/R$, $z=\log(R/R_i)$ and $u=z'=dR/dt$. The constraint and spatial equation imply

$$
 1+u^2=\frac{\kappa E}{6\pi^2R},\qquad
 u'=R\frac{d^2R}{dt^2}=-\frac{1+u^2}{2}\delta,\qquad
 \delta=1+\frac{\Pi}{E}.
$$

Consequently $(\arctan u)'=-\delta/2$, including at a turn. Using the spatial equation avoids dividing by a vanishing speed. The energy balance is $E'=-u\Pi$.

Assume $\delta\ge\epsilon>0$. The speed decreases strictly. Follow the expansion from $R_i$ to $R_{\max}=Q R_i$ and the contraction back to $R_i$. The two legs may have different pressure histories. On either leg $d\log(1+u^2)/dz=-\delta$, so $u^2\ge(R_{\max}/R)^\epsilon-1$. Put $L=\log Q$, $x=\log(R_{\max}/R)$. Each leg has conformal duration and weighted duration bounded by

$$
 T\le\int_0^L\frac{dx}{\sqrt{e^{\epsilon x}-1}}
 =\frac{2}{\epsilon}\arccos(Q^{-\epsilon/2}),\qquad
 B=\int\frac{R_i}{R}\,d\tau
 \le \int_0^L\frac{e^{x-L}\,dx}{\sqrt{e^{\epsilon x}-1}}.
$$

For **nonnegative $\Pi$** take $\epsilon=1$. Then $T<\pi$ and $B\le2\sqrt{Q-1}/Q\le1$. The constant zero-pressure solution attains both fixed-$Q$ bounds. A large launch speed can reach a larger radius, yet it also shortens the time spent at small radius where the coupling is strongest.

## What can be transferred, stored or returned?

Keep the [saved projection](passage_modes.md), real constant $v$, $A_i=vR_i=209.9314\ldots$ and empty field. The [coupling estimate](passage_cycle.md#a-bound-that-does-not-need-the-phases) gives

$$
 \|V\|\le b\,R_i/R,\qquad
 b=\frac{C}{\pi A_i},\qquad
 C^2=\frac34\left[(8+2+1/8)+(n-1)(8-2+1/8)\right]
$$

with $n=3$ for tau and $n=2$ for muon. The audit checks this normalization against the saved ramp ceiling. For field probability $p$ put $a(\tau)=\int_0^\tau\|V\|\,d\tau$. The change of $\arcsin\sqrt p$ is bounded in magnitude by the accumulated angle. Hence $p\le\sin^2 a$ while $a\le\pi/2$. The moving frame acts only inside the field block, so it leaves this estimate intact.

In free launch energy units the charged field energy operator $O_F$ has entries $q_jR_i/(R e_{h,i})$ in that block, with $q_j<8$ and $e_{h,i}\ge3/2$. It commutes with the field block of the energy matrix $h$. The [exchange convention](passage_cycle.md#split-the-energy-once) therefore gives

$$
 0\le\langle O_F\rangle\le\frac{8}{3/2}p,\qquad
 \left|\frac{dQ_F}{d\tau}\right|
 =|i\langle[h,O_F]\rangle|
 \le\frac{8}{3/2}\,2\|V\|\sqrt{p(1-p)}.
$$

For $a\le\pi/4$, $\sqrt{p(1-p)}\le\sin a\cos a$. Integration gives $\int |dQ_F|\le(8/(3/2))\sin^2 a$. This bounds the **sum of the magnitudes** of all internal transfers into and out of the charged field. It also bounds the stored field energy separately. Work due to the varying radius and moving basis is excluded from $Q_F$. The spectator energy and direct matter-to-matter transfer are separate.

Use $a\le bB$ outward and $a\le2bB$ for the entire trip, with $B$ replaced by the corresponding leg ceiling. All these angles are below $\pi/4$. Each fixed turn is the endpoint of the saved **prescribed** comparison. Both initial radius controls give the same bounds.

| Heavy state | Turn $Q$ | Outward time at most | Outward $p$ at most | Whole trip $p$ at most | Whole trip stored energy or absolute exchange at most |
|---|---:|---:|---:|---:|---:|
| Tau | 2.8580… | 1.876 | $3.511\,10^{-5}$ | $1.405\,10^{-4}$ | $7.489\,10^{-4}$ |
| Muon | 47.3191… | 2.850 | $2.319\,10^{-6}$ | $9.274\,10^{-6}$ | $4.947\,10^{-5}$ |
| Tau | Any | $\pi$ | $3.859\,10^{-5}$ | $1.544\,10^{-4}$ | $8.231\,10^{-4}$ |
| Muon | Any | $\pi$ | $2.802\,10^{-5}$ | $1.121\,10^{-4}$ | $5.978\,10^{-4}$ |

## Work back from a half-loaded field

Starting empty, half occupation needs $a\ge\pi/4$, hence $T\ge\pi/(4b)$ even if the coupling kept its launch ceiling. This takes at least 126.44 conformal units for tau or 148.37 for muon.

For general $\epsilon>0$, $e^{\epsilon x}-1\ge\epsilon x$ gives $B\le J(L)/\sqrt\epsilon$ where

$$
 J(L)=\int_0^L e^{x-L}x^{-1/2}\,dx=2D(\sqrt L)
$$

and $D(s)=e^{-s^2}\int_0^s e^{t^2}\,dt$ is Dawson's integral. For $L\le1/2$, $J\le2\sqrt L\le\sqrt2$. Beyond that point $J'=1/\sqrt L-J$ prevents any upward crossing of $\sqrt2$. Thus half occupation within $k$ legs requires $\epsilon\le(4kbJ/\pi)^2$. For a bound independent of the turn, replace $J$ by $\sqrt2$.

At the saved turns, loading halfway on expansion requires the lower margin on $1+\Pi/E$ to be at most $7.186\,10^{-5}$ for tau or $1.734\,10^{-5}$ for muon. Allowing the entire excursion multiplies these necessary limits by four. Satisfying a limit still leaves detuning and interference to be tested.

## A stronger local test for an extended stay

Consider any conformal interval of length $T$ confined to a log-radius band of width $W$. The midpoint identity for $z''=-(1+u^2)\delta/2$ gives

$$
 \left|\int_0^T \frac{4\min(s,T-s)}{T^2}(1+u^2)\delta\,ds\right|
 =\frac{16}{T^2}\left|z(T/2)-\frac{z(0)+z(T)}{2}\right|
 \le\frac{16 W}{T^2}.
$$

The weight integrates to one. If $\delta\ge0$ this bounds its weighted mean, and any positive lower margin $\epsilon$ must obey the same limit. If the sign changes, cancellations are possible. This is an absolute value **after** averaging. An exact stationary interval requires $u=0$, $\Pi/E=-1$ pointwise, or $P=-\rho/3$. A constant nonzero $u$ also requires $\Pi/E=-1$. Starting, stopping and reversing still require changes of speed.

For a concrete scale use the existing crossing search brackets $A_*(1\pm10^{-4})$, so $W=\log(1.0001/0.9999)$. These brackets contain the corrected centers. They are numerical search intervals with no assigned physical linewidth. At nonnegative pressure a stay in one bracket takes at most $4\sqrt W<0.05657$ conformal units, even with a reversal. The table gives upper bounds on the absolute weighted stress average for stays as long as the previously prescribed pauses.

| Heavy state and initial scale | First field stay | Electron exit stay | Muon exit stay |
|---|---:|---:|---:|
| Tau, 1 | $4.716\,10^{-9}$ | $1.143\,10^{-15}$ | $1.113\,10^{-15}$ |
| Tau, 0.1 | $6.211\,10^{-14}$ | $1.143\,10^{-15}$ | $1.113\,10^{-15}$ |
| Muon, 1 | $2.047\,10^{-11}$ | $1.488\,10^{-20}$ | — |
| Muon, 0.1 | $8.231\,10^{-12}$ | $1.488\,10^{-20}$ | — |

One can discard the prescribed pause duration and ask for half loading **entirely inside the field bracket**, starting empty there. Then $T\ge\pi^2 A_*(1-10^{-4})/(4C)$. Even the shortest such time among the four cases exceeds 261, requiring $\epsilon<4.70\,10^{-8}$. The bound applies only to loading confined to that band.

## Scope of the comparison

If $v$ evolves, the angular estimate still works provided $v/v_i\ge s_{\min}>0$, the same vertex bounds hold and the additional basis transport acts within sectors. Replace $b$ by $b/s_{\min}$ and recheck the angle limits. A band in $A=vR$ then needs a separate bound on the variation of $\log v$ before it can constrain $\log R$.

These are conditional inequalities with floating-point evaluations. No equation here selects a supporting source, a launch state or a physical rate. The global bounds assume a single excursion above $R_i$, a positive lower margin on $\delta$ and the stated three-mode projection.
