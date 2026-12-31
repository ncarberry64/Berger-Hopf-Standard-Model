# Which pressure history can erase the memory of a disturbance?

[Parent patterns](BHSM_PARENT_PATTERNS.md) · [Transport](preparation_dynamics.md) · [Previous recovery experiment](response_recovery.md) · [Calculation](../src/bhsm/systems/pattern_memory.py) · [Tests](../tests/test_systems_pattern_memory.py)

**The reflected paths record the shear displacement at every phase of the trip.** Starting from the same incoming distribution, erasing that difference after two trips requires the second shear excursion to reproduce the first with opposite sign and half its amplitude. If the first trip ends with a displacement difference from an initially matched strain, even a freely chosen continuous pressure throughout the second cannot do this. This is a finite-time condition for the retained model. It allows convergence over longer times.

## Read the history from the passing rays

Use physical shear displacement $d=\sqrt\gamma\,a$ on the degree-zero and degree-two shear rows, indices 1 and 3 of the four strains. Let $H=\sqrt\gamma\,h$ be the likewise scaled raw shear intensity. In what follows $d,H,P$ denote differences between two solutions in the same clock. They can also be first variations. $P$ includes the matter and Maxwell stresses. The [existing evolution](cycle_shear.md) on flight age $0<r<T$, $T=2\pi$, gives

$$
 \ddot d+\Omega^2 d+\langle K H\rangle=-\gamma P,\qquad
 (\partial_t+\partial_r)H=-\partial_r K(r)^T d(t),
$$
$$
 H(0,t)=qH(T,t)-(1-q)K(0)^T d(t),\qquad q=1-2\epsilon.
$$

$K$ is periodic in age. The meridian acts on $H+K^T d$ while the equation above transports the raw $H$. There is no independent injection into the passing shear paths. This calculation permits the pressure to depend on the full state. Its difference need not obey a prescribed linear law.

The six independent label functions of the [shear symbols](cycle_shear.md#what-the-cut-can-detect) consist of two constant age components and the cosine and sine pairs at 2 and 4. In these coordinates $K^T d$ has constant components $d_0,d_2$. The derivative $\partial_r K^T$ contributes neither. The label functions need not be orthogonal. Their Gram matrix has smallest eigenvalue approximately 0.176576 on the saved quadrature. The constant coordinates of the difference, denoted by $H_c$, are therefore individually recoverable. The two numbers are basis **coefficients**. Taking averages against nonorthogonal labels would mix them with other components.

Start with common shear intensity, $H(r,0)=0$. Each characteristic crosses the face once per trip. At final age $r$ the last crossing occurred at phase $s=T-r$. Consequently

$$
 H_c(r,NT)=-(1-q) F_N(T-r),\qquad
 F_N(s)=\sum_{j=0}^{N-1} q^{N-1-j}d(jT+s).
$$

For a nonzero initial difference among these labels add $q^N H_c(r,0)$ to the right side. With common initial data the two constant coefficients at departure on the last trip equal the final ones at the corresponding age. In the stored trace these are the two shear intensity columns numbered 1 and 7 after the angular columns, scaled by $\sqrt\gamma$. They are accessible without replaying any flight.

## Exact return criterion

For $|q|<1$, a full shear-ray reset from common initial intensity after $N$ trips is **equivalent to $F_N(s)=0$ at every phase** for continuous strain. Necessity follows from the constant components. For sufficiency, integrate the raw transport equation along the same characteristic. Besides the term $-(1-q)K(0)^T F_N(T-r)$ the full final intensity difference is

$$
 -q\int_0^{T-r} K'(r+s)^T F_N(s)\,ds
 -\int_{T-r}^{T}K'(r+s)^T F_N(s)\,ds .
$$

All terms vanish. This suffices for the reflected shear distribution only. The transmitting diagonal modes have [different dynamics](recurrence_pressure.md), and the charged column and Maxwell data have their own return conditions.

This extends the [earlier backward uniqueness result](equilibrium_limit.md#a-finite-test-of-exact-balance) in a different direction. That argument needs equal terminal states for the same autonomous equations. Here even arbitrary external changes to the charged pressure must pass the shear history test to restore the reflected distribution.

There is a quantitative version. With $\lambda_{\min}$ the smallest eigenvalue of the six-column face Gram matrix, the full mean square of the scaled intensity difference satisfies

$$
 \frac1T\int_0^T \|H(r,NT)\|_\nu^2\,dr
 \ge \frac{\lambda_{\min}(1-q)^2}{T}\int_0^T\|F_N(s)\|^2\,ds .
$$

Indeed the Gram bound includes the two constant coefficients alone after dropping four nonnegative coefficient squares. For a two-trip reset attempt with $d(0)=0$ set $b=\|d(T)\|$. If $b>0$ and $\sup\|\dot F_2\|\le L$ for $L>0$, the final integral is at least $\tfrac14 b^2\min(T,b/(2L))$. The mismatch at the joining phase persists over a nonzero time interval under this regularity assumption. The estimate counts a squared **difference between histories**, separate from any loss or work on either trajectory.

The endpoint identity $F_N(T)-qF_N(0)=d(NT)-q^Nd(0)$ also holds for the derivatives if velocities are continuous. A reset therefore requires

$$
 d(NT)=q^Nd(0),\qquad \dot d(NT)=q^N\dot d(0).
$$

For the retained $q=1/2$, any initial difference in **shear velocity** with common strain and sky prevents exact simultaneous velocity and ray recovery at every finite integer trip. The required residual decreases geometrically. This equality assumes complete ray reset. It gives no velocity bound when the ray history still differs.

* In one flight the entire shear difference must vanish throughout. A perturbation confined initially to the diagonal rates must therefore also leave both shear pressure histories unchanged for a one-flight reset, by the oscillator equation.
* In two flights $d(T+s)=-q d(s)$. With $d(0)=0$, continuity requires $d(T)=0$ before the second flight begins. If the initial shear velocities agree, they must agree at $T$ too. The second pressure must compensate the returning rays as well. At each interior phase the pressure equation imposes

$$
 \gamma[P(T+s)+qP(s)]=-\langle K[H(T+s)+qH(s)]\rangle.
$$

This criterion permits nontrivial driven examples. For a first excursion $(1-\cos s,1-\cos 2s)$ and second excursion $-q$ times the first, the full transport integral vanishes in every label. A test integrates the conjugate intensity along characteristics independently. The pressure required to produce this motion is not thereby supplied by the charged state.

## Check on the saved disturbances

The [magnetic experiment](../artifacts/systems/moving_response.json) starts with a pulse on the charged column at trip 1156. It changes neither strain nor the sky directly. A later correction at 1157 restores two scalar readings and the current at 1158 to first order. The two shear displacement differences **before** the correction, per unit initial magnetic pulse area, already determine whether the full shear sky could return.

| Trial | Degree zero at 1157 | Degree two at 1157 | Peak absolute constant intensity coefficient after correction |
|---|---:|---:|---:|
| Electron | $-3.62734\,10^{-6}$ | $+3.26335\,10^{-7}$ | $9.35572\,10^{-6}$ |
| Muon | $-3.19985\,10^{-6}$ | $+3.23808\,10^{-7}$ | $7.15204\,10^{-6}$ |
| Tau | $+9.74252\,10^{-6}$ | $-3.24494\,10^{-5}$ | $6.27188\,10^{-5}$ |

The first-return shear derivatives change by less than $2.2\times10^{-12}$ when the pulse step is halved. The last column uses the two recorded linear responses and the previous correction on 49 phases. The obstruction follows from the middle displacement alone. It covers any later continuous shear trajectory with unchanged face law, even if other spatial probes are added. It does not constrain an earlier intervention, a separate sky injection or an altered model.

## What the unforced restart records

A different comparison uses the [unforced occupied and empty histories](../artifacts/systems/moving_response_history.json), matched at 1156. Their shear intensity and strain start equal. At 1158, the constant components of the actual departure difference agree with $-(1-q)F_2$ to within $3.6\times10^{-17}$ at all 49 common saved phases. This verifies the history indexing and the sign of shear reflection at the retained resolution.

For the two histories to acquire identical shear skies at 1159, a third trip would require $d(2T+s)=-qF_2(s)$. Compare the value at $s=0$ with the displacement already present. The mismatch in degree zero is $6.52806\times10^{-5}$, $6.53650\times10^{-5}$ and $2.43478\times10^{-5}$ for electron, muon and tau respectively. The occupied and empty parents cannot coincide in this sector after just one more trip. A persistent particle need not coincide with an empty parent. Recovery of a disturbed occupied state is a separate comparison with its own undisturbed history.
