# Which mass coefficient is visible to the current?

[Moving response](BHSM_MOVING_RESPONSE.md) · [Spatial projection](response_projection.md) · [Calculation](../src/bhsm/systems/response_inverse.py) · [Bounds](../src/bhsm/systems/response_screen.py)

**In the retained spatial model, the immediate rate of the current response to a scalar pulse separates a local mass coefficient from the rotation of the surroundings.** This is a check of the Hamiltonian that produced the motion. A dressed rest mass must also account for the charged propagator, its energy dependence and the response of its reference state.

## Reading the exchange without fitting a mass

Use the [pulse conventions](response_flight.md). Write $H=H_d+\sum_l x_l M_l$ where $H_d$ preserves the two rows and includes the moving fields. $A$ anticommutes with each real spatial exchange $M_l$. For the rotation $c_\theta=e^{-i\theta M_k}c$, differentiate the current rate at the same cut,

$$
 R_k=\partial_\theta\big(4\,\mathrm{Re}\,c_\theta^\dagger A\dot c_\theta\big)_{\theta=0},
 \qquad R_k-R_k^{(d)}=\sum_l W_{kl} x_l.
$$

$R_k^{(d)}$ uses the identical instantaneous history, charge, material configuration and canonical momenta. Suppress only the exchange in the right hand side. Differentiate the field constraints with the disturbed column in both evaluations. For the exchange contribution the double commutator yields

$$
 W_{kl}=-2c^\dagger[M_k,[M_l,A]]c
       =8\,\mathrm{Re}\big[(M_k c)^\dagger A(M_l c)\big].
$$

This works for the projected operators even when different spatial multipliers fail to commute. It assumes the coefficients are held at their instantaneous values during the pulse and enter only as these linear exchanges. An instantaneous variation of the exchange coefficients with the occupation would require a further term. The degree-four polarization of the current rate along $c+\epsilon(-i M_k c)$ uses four evaluations at offsets $\pm1/8,\pm1/4$. The row-diagonal constraints are quadratic in $c$ at fixed other data. The current rate is therefore at most quartic. Direct centered unitary rotations in the two new launches give the same slopes within $6\times10^{-11}$.

## The uniform component

Write $H_d=I\otimes V+Z\otimes D$. The uniform exchange $M_0$ preserves the Gauss and angular sources at contact. The $D$ contribution to the double commutator vanishes since $[Z\otimes D,A]$ has identical blocks. The spin-diagonal part of $V$ commutes with $A$. Thus with a uniform $x$ and $V_{\rm rot}$ the remaining common angular operator on both rows,

$$
 R_0=-4xJ-4c^\dagger M_0[V_{\rm rot},A]c,
 \qquad -\frac{R_0}{4J}=x+\frac{c^\dagger M_0[V_{\rm rot},A]c}{J}.
$$

The minimum sampled $J$ exceeds 1.26 in all trials. If one reads the slope as a mass without removing the angular term, the resulting ranges over 769 samples are

| Family | Original $mR$ | Apparent low | Apparent high |
|---|---:|---:|---:|
| Electron | 0.000445937 | 0.000445882 | 0.000445980 |
| Muon | 0.090111706 | 0.090103848 | 0.090122458 |
| Tau | 1.500000000 | 1.499834390 | 1.500192222 |

Even independent positive averages of those samples give a muon to electron ratio between **202.0355 and 202.1219**. This is at least 2.247% low against 206.768283 in [Operation Muon](parent_mass_reference.md). Both ratios to the tau stay high, by at least 3.348% for the electron and 1.005% for the muon. These are bounds on sampled apparent values only. An arbitrary time between samples is outside this test. Removing the angular term returns the original coefficient, as required by the identity.

## Separating both channels and more spatial profiles

For a **common** local pair of profiles $x_{fl}=a_l+t_f b_l$ across the comparison preparations and cuts, stack the matrices $[W_f,\ t_f W_f]$ and the vectors $R_f-R_f^{(d)}$. No archived comparison mass is used. The local source and current alone [leave a large ambiguity](response_projection.md). Measuring the current slope after spatially separated probes supplies additional equations.

| Calculation | Rows | Unknowns | Condition number | Largest error on imposed coefficients |
|---|---:|---:|---:|---:|
| Two actual pulse profiles at 1156 and 1157 | 12 | 4 | 17.34 | $1.24\times10^{-11}$ |
| All thirteen local profile derivatives at 1156, 1157 and 1158 | 117 | 26 | 398,365 | $1.58\times10^{-10}$ |

The first calculation uses the numerical unitary pulse responses. The second evaluates instantaneous polynomial derivatives at the saved cuts, without launching any additional histories. A single 13 by 13 matrix has condition number between 3.54 million and 226.46 million. Combining cuts helps but sensitivity to noise remains large. These are numerical rank checks, with no claim about the continuum.

The recovered coefficient is the imposed uniform intrinsic value $b_0=1.5$ to displayed precision. The remaining coefficients are consistent with zero in this model. A separate test [recovers nonzero coefficients in both channels](../tests/test_systems_moving_response.py) from synthetic mixed signals. Recovering what was placed in the Hamiltonian validates the method. It gives no evidence that the gauge auxiliary response of a physical occupation vanishes. The finite field equation, projection of higher modes and [normalized pole and magnetic vertex](response_poles.md) remain necessary.
