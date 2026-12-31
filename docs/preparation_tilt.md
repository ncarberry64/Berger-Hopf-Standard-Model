# What a tilted surface can transfer

[Formation study](BHSM_FLOW_PREPARATION.md) · [Full inventory and work bounds](preparation_orbits.md) · [Layer equations](preparation_skin.md) · [Calculation](../src/bhsm/systems/preparation_tilt.py) · [Tests](../tests/test_systems_preparation_tilt.py)

## Motion across both angular directions

Test a graph $\phi=\Phi(t,y,\psi)$ on the same fixed optical reference. Let $p=(-E,p_y,p_\phi,p_\psi)$ and $n=(-\Phi_t,-\Phi_y,1,-\Phi_\psi)$. A regular timelike material face has a spacelike normal $n$. Reflection in its rest frame gives
$$
 \Delta p=-2\frac{g^{-1}(p,n)}{g^{-1}(n,n)}n,\qquad
 \Delta E=\Phi_t\Delta p_\phi,\qquad
 \Delta p_\psi=-\Phi_\psi\Delta p_\phi.
$$
Transmission has zero impulse. The layer takes the opposite work and momenta. The previous meridian has $\Phi_\psi=0$. Tilting in this direction allows the individual second momenta to change. If the interior preserves $p_\psi$, preparing the complete inherited sky from the finite rigid input requires
$$
 \sum_{\rm hits}\int |\Phi_\psi\Delta p_\phi|\,dN\ \ge\
 \left|\Delta\int |p_\psi|\,dN\right|=5.99959\ldots
$$
by the triangle inequality, using actual ray number weights including the reflected fraction. Equal signed total angular momenta at the endpoints do not imply zero absolute transfer.

## Why a uniform traveling pattern is insufficient

Let $\Phi=\Omega t+F(y,\psi-ct)$ with constant $\Omega,c$. Every hit conserves $E-\Omega p_\phi-cp_\psi$. The interior also conserves it if the optical Hamiltonian shares that moving symmetry. The same holds after any number of transmissions and reflections. Therefore
$$
 \Delta E_{\rm rays}=\Omega\Delta J_\phi+c\Delta J_\psi .
$$
With both signed totals restored, this supplies zero net work. The complete earlier population would require a change of about $-12.99947$ optical units. Even the weaker goal of reproducing its three second-direction moments at the original signed totals requires **positive** work. The [moment inequalities](preparation_orbits.md#work-bound-for-just-the-inherited-orbit-pattern) use the entropy inequality for reciprocal scale-independent scattering and the *endpoint* value of signed $J_\psi$. They continue to hold for tilted reflections when that signed endpoint value is retained. The earlier conservation of the absolute amount need not hold here.

A nonuniform time dependence or other exchange with the parent would have to break this common moving symmetry to supply the work at fixed signed totals. If the layer or another sector keeps net angular momentum, use the actual changed ray totals instead. Nothing in the argument requires the physical parent to choose the old sky.

## Which motion of the layer has the right orientation?

Expanding the [same uniform layer](preparation_skin.md) in the extra azimuth adds the quadratic elastic term $\frac12\int\mu |X_\psi|^2/(1-y)$ with normalized azimuth average. For Fourier number $m\ge0$ the free operator acquires $m^2/(1-y)$. The regular modes and squared frequencies are
$$
 f_{jm}=(1-y)^{m/2}P_j^{(m,1/2)}(2y-1),\qquad
 \omega_{jm}^2=(2j+m)(2j+m+3).
$$
Substitution reduces the equation to Jacobi's equation. The code also integrates the kinetic and elastic forms independently. At $m=0$ this recovers the original layer. For $m=4$ the lowest squared frequency is 28. The [saved fourfold perturbation](selection_joint.md) is proportional to $e^{4i\phi_1}$ on its reference. It has no dependence on $\psi=\phi_2$, so it cannot itself break that symmetry. A component varying in $\psi$ would require its own coupling and excitation calculation.

The tilt tests are exact kinematic and linear mode controls. The coupled time histories still use the first meridian. No tilted nonlinear trajectory or independent physical tension has been selected.
