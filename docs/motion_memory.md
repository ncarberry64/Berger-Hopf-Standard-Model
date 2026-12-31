# Why a restart can drift even as time resolution improves

[Study](BHSM_MOVING_LEVELS.md) · [Mean field](motion_mean.md) · [History integrator](../src/bhsm/systems/preparation_history.py) · [Local checks](../src/bhsm/systems/motion_path.py)

**A stored error in the contacting memory adds a fixed error to the sky moments on each return.** Resolving the next trip more finely reduces new interpolation errors. It leaves the inherited term in place. This is a consistency issue of the numerical representation, without a proposed physical interpretation.

## Derive the propagation law

Let $R$ be the generator of age rotations for the first angular sky, $Q$ its face Gram, $G$ its bulk Gram, and $T=2\pi$. Thus $e^{RT}=I$ and $G=T^{-1}\int_0^T e^{Rt} Q e^{-Rt}\,dt$. Write $f(t)$ for the first field, $k$ for its symbol matrix and $M$ for the stored rolling memory. The outgoing trace and the preceding field spline determine an independent value
$$
 \widetilde M(t)=\int_{t-T}^t e^{-R(t-s)} Rk f(s)\,ds .
$$
With the additional history of departures, the [age characteristic](motion_mean.md#check-the-recorded-motion) similarly determines the projected bulk moment $\widetilde\ell$. Use differences $b=\widetilde M-M$ and $d=\widetilde\ell-\ell$. During the new trip use the supplied spline on the past segment and the evolving fields and departures on the current segment.

The stored and reconstructed memories satisfy the same inhomogeneous equation $M'=Rk(f(t)-f(t-T))-RM$. Hence $b(t)=e^{-Rt}b(0)$. The stored incoming trace equals the previous departure minus the stored memory. The reconstructed incoming trace uses the same previous departure minus the reconstructed memory. Their difference, stored minus reconstructed, is $b(t)$. Transport of the bulk moment includes the outgoing minus incoming boundary term divided by $T$. The two descriptions use the same actual outgoing data. It follows that
$$
 d'=-Rd+Qb/T,\qquad
 \boxed{b(T)=b(0),\qquad d(T)=d(0)+G b(0)} .
$$
These equations hold for continuous integration before fitting a new output spline. Numerical integration and replacing the resulting functions by a spline add residual terms to both identities. A persistent memory defect can therefore produce a growing moment defect, including with no physical growth in the underlying sky.

## Test on the saved endpoint

The [endpoint measurements](motion_mean.md) give largest component discrepancies $6.45\times10^{-4}$ in $d$ and $2.58\times10^{-5}$ in $b$ at trip 864. The formula predicts $\|G b\|_\infty=1.63640012\times10^{-6}$. Keep the incoming spline fixed, evaluating it on bisected grids, and advance a single diagnostic trip with the same accuracy settings at each resolution.

| Intervals | Observed largest change in $d$ | Residual after subtracting $G b$ | Change in $b$ |
|---:|---:|---:|---:|
| 192 | $1.637111\times10^{-6}$ | $9.49\times10^{-9}$ | $6.36\times10^{-8}$ |
| 384 | $1.636384\times10^{-6}$ | $7.01\times10^{-11}$ | $1.14\times10^{-9}$ |
| 768 | $1.636400\times10^{-6}$ | $3.94\times10^{-13}$ | $1.09\times10^{-11}$ |

A separate local sensitivity test replaces the nonrigid first-sky moments and rolling memory by the spline reconstruction, retaining the rigid inventory and leaving the other variables unchanged. This tests two representations of the restart, without assuming either one recovers the exact earlier evolution. The initial field difference is $4.15\times10^{-7}$ in optical units. The one-trip loss changes by $2.05\times10^{-5}$ against the unmodified value 0.001207, about **1.70%**. Maximum sampled contrast changes by less than $1.29\times10^{-5}$ in absolute difference. The two final charged columns differ by $5.58\times10^{-5}$ in norm.

These brief controls do not extend the main run. The preserved restart is at 864. They diagnose a local effect, not an error bound on the accumulated loss or the entire path. The small work-balance errors test a separate identity in the integrated variables. They cannot detect all errors of the stored history.

For further evolution retain the unaltered reference. In a separate comparison use a common representation for the field, outgoing history and their rolling integrals. Check the rigid inventories and account explicitly for any change in stored sky energy. Compare the same observables across resolutions and both representations before interpreting very small losses. Similar memory coordinates occur in tensor transport. The table concerns the first angular sky only.
