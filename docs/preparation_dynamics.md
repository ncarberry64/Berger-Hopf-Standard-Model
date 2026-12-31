# Preparing the flow and evolving the material together

[Study](BHSM_FLOW_PREPARATION.md) · [Layer](preparation_skin.md) · [Pressure control](preparation_stress.md) · [Orbit constraints](preparation_orbits.md) · [Joint optimizer](../src/bhsm/systems/preparation_joint.py) · [History](../src/bhsm/systems/preparation_history.py) · [Tests](../tests/test_systems_flow_preparation.py)

## What has to be prepared?

Keep the [previous charged manifold and angular transport](opposing_motion.md), including both angular directions and the regular meridian. Fix the same initial normalized column $c$ from the locally neutral launch, its reflected partner, zero electromagnetic data and rigid angular inventories. The two contributions overlap and the electric current vanishes. The assumed $n=5$ phases still carry angular momentum. The first flow and material together carry $L=-5/\sqrt Z$ in normalized units, the second flow carries $-L$ and its free orbit means are those of the rigid population. Here $Z=6/\gamma$. The launch question is which angular and stress distributions can change the initial drift into the circulating column without extra work.

Use the [uniform excess layer](preparation_skin.md). Its normal displacement is a graph on one meridian. The modes $x,v$ are the scaled coordinate displacement and relative angular velocity, $I$ the scaled inertia and $C$ the matrix of angular profiles in the layer basis. The environment in this comparison is linear optical transport plus rotation and four dynamical shape responses. The layer is an assumed thin limit with constant excess, on an already balanced background. It does not model the static gravitational load of creating the material. Treat its rest cost separately.

Write $X$ for charged and Maxwell data, $H_0$ for their bare Hamiltonian, $B=J(X)/\sqrt{2Z}$, $A_j=3/[j(j+2)]$, $h_i$ for the two angular intensity sectors and $k$ for their respective normalized symbols. The [angular constraint](../src/bhsm/systems/preparation_design.py) is
$$
 w_1=A(\langle kh_1\rangle+B+IC^Tv),\qquad
 w_2=A(\langle kh_2\rangle-B),\qquad
 \sigma=(w_1-w_2)/\sqrt{2Z}.
$$
The layer velocity in the angular chart is $\dot x=v+Cw_1$. The first meridian interacts with the **relative** component $v$. Retaining this distinction includes both the angular momentum of the layer and its response to the same geometry. The first angular mode of the layer is rigid. The remaining displacements carry a restoring force $-\Lambda^2 x$, $\Lambda_l^2=4l(l+3/2)$. Shape of the material interface and strain of the bulk geometry are different coordinates.

## Convert available angular work into a limit on steering

At a fixed charged state minimize the angular part
$$
 E_a=\tfrac12\sum_{i=1}^2\big(\|h_i\|^2+w_i^TA^{-1}w_i\big)
    +\tfrac I2\big(v^Tv+x^T\Lambda^2x\big)
$$
subject to the conserved means and inventory above. The norm averages over the full sky and age. The first minimizing sky is $h_1=us-k^Tw_1$ with $v=se_0-Cw_1$ and a uniform coordinate speed $s$. The second is $h_2=\bar h_2-(k-\bar k)^Tw_2$. Nonrigid displacements vanish. Set $c_0=C^Te_0$, $\nu=1/6$ and
$$
 T_1=\mathbf1/3+IC^TC-\frac{I^2 c_0c_0^T}{I+\nu},\qquad
 T_2=\mathbf1/3-\langle\bar k\bar k^T\rangle,\qquad
 L_i=(A^{-1}+T_i)^{-1}.
$$
Here $\mathbf1$ denotes the identity. Elimination of $s$ gives $w_1=L_1(B+I c_0 L/(I+\nu))$. The second gives $w_2=-L_2 B$ since the rigid orbit means have no nonrigid projection. For the stationary charged target we iterate this same solve with the previous positive eigenbranch and Maxwell drive. The initial neutral column and this target are distinct.

For a multiplier $b$ on the change of $w_1-w_2$ about the minimum, write $z_i=L_i b$ and $\delta s=-I c_0^Tz_1/(I+\nu)$. The cheapest changes are
$$
 \delta h_1=k^Tz_1+u\delta s,\qquad \delta v=Cz_1+e_0\delta s,\qquad
 \delta h_2=-(k-\bar k)^Tz_2.
$$
Substitution gives a change $Vb$ and an added cost $b^TVb/2$, with $V=2A-L_1-L_2$. To see minimality, pair these changes with any admissible variation using the Hessian of $E_a$. The cross term is $b^T\delta(w_1-w_2)$ since the uniform variation cancels by momentum conservation. Variations leaving that difference fixed therefore add only a nonnegative square. This includes variation outside the displayed sky subspace. With $V=RR^T$, the change reachable at cost at most $E$ is $Rz$ with $\|z\|^2\le2E$. The code recovers $b$ by solving $R^Tb=z$. This is a relaxation of physical preparation. A real finite incoming history could restrict the choices further.

## How pressure changes the answer

Use [the four earlier tensor vertices](directional_flow_equations.md#directional-pressure-and-shape) of degree zero and two in diagonal and shear order. For orthonormal tensors $\mathsf T_i$ let $K_i=-\sqrt6\,\mathsf T_i(\mathbf v,\mathbf v)$ on a unit ray, here $\mathbf v$ denotes ray direction. Write $a=d/\sqrt\gamma$ for bulk displacement, $\Omega_j^2=4(j+1)(j+2)+0.8$, and $P(X)$ for the four charged stress moments **minus their value at the stationary target**, as in the earlier directional calculation. This subtraction assumes a background that balances the target stress. The pressure test alone cannot explain where that balance came from.

Use one extra intensity component $h_t$ orthogonal to both angular parts by parity on the isotropic reference. The additional part of the combined functional is
$$
 E_t=\tfrac12\big(\|\dot a\|^2+a^T\Omega^2a+\|h_t\|^2\big)
      +a^T\big(\sqrt\gamma P(X)+\langle K h_t\rangle\big).
$$
The diagonal symbol is even under the meridian reflection. Its conserved orbit means are set to zero. The shear symbol is odd in **both** angular labels. It changes sign at the first cut but carries no net first angular impulse. Denote by $K_f$ the diagonal symbols with their means removed and the entire shear symbols. At fixed $a$ the minimum is $\dot a=0$, $h_t=-K_f^T a$. The effective stiffness is $D=\Omega^2-\langle K_f K_f^T\rangle$. Isotropic fourth moments give $\langle KK^T\rangle=0.8\mathbf1$. Therefore $D$ is strictly positive. Completing the square gives
$$
 a_c=-\sqrt\gamma D^{-1}P(X),\qquad
 E_{t,\min}=-\tfrac12\gamma P^TD^{-1}P .
$$
The zero-mean and full-shear restrictions apply to these particular preparations. They do not authorize changing a conserved incoming distribution at will.

## Optimize one initial derivative and then release

For a real initial column $c$ and real target $\chi$, let $W=|\chi^\dagger c|^2$. The real symmetric instantaneous generator $H$ gives $\dot W=0$ and
$$
 \ddot W=2[(\chi^THc)^2-(\chi^Tc)\chi^TH^2c].
$$
The instantaneous rate of change of $H$ drops out of this real projection. For the angular bound use $H$ at the angular minimum plus the shift from $Rz$. For the joint bound also include the stress vertex at $\sqrt\gamma a_c$ and the change from $a=a_c+D^{-1/2}y$ using any factor with product $D^{-1}$. The allowed ball is
$$
 \|z\|^2+\|y\|^2\le 2(E_{a,\rm launch}-E_{a,\min}-E_{t,\min}).
$$
The [quadratic maximum](preparation_stress.md#best-displacement-with-no-added-budget) gives an upper bound and coefficients attaining it. Both are checked. The [shape-only control](../src/bhsm/systems/preparation_stress.py) leaves the ray data fixed and has a smaller feasible set. In the joint test no force is prescribed after time zero. Maximizing this derivative does **not** maximize eventual capture.

## Check energy and memory on the way forward

Use $H_0+E_a+E_t$ with the canonical charged variation of $H_0+\sigma^T J+d^TP$ at fixed instantaneous fields. The [stress evaluator](../src/bhsm/systems/preparation_force.py) includes the scalar Gauss and dynamical transverse terms. The wave equation is
$$
 \ddot a=-\Omega^2 a-\sqrt\gamma P(X)-\langle K h_t\rangle.
$$
The independent charged work identity is $d(H_0+d^TP)/dt=\dot d^TP-\sigma^T\dot J$. Both work terms are integrated from their instantaneous rates. Energy in either interaction is counted once.

The [strain transport](../src/bhsm/systems/preparation_waves.py) uses the same age method as [the angular histories](recirc_loop.md#reversal-sign-protection-and-numerical-checks), with transported conjugate $\ell_t=h_t+K^Ta$. Diagonal traces transmit unchanged. Shear traces satisfy $\ell_{t+}=(1-2\epsilon)\ell_{t-}$. Even a degree-zero shear symbol that is constant on free paths can therefore exchange work at the cut. The layer interaction has mismatch $g_1=h_{1-}-u e^Tv$. The shear mismatch is $g_s=(\ell_{t-})_{\rm shear}$. These are orthogonal in the cut measure. The conserved angular labels and the combined balance give
$$
 \mathcal H=H_0+E_a+E_t,\qquad
 \dot{\mathcal H}=-\frac{2\epsilon(1-\epsilon)}{T}\big(\|g_1\|_\nu^2+\|g_s\|_\nu^2\big).
$$
The loss tracks variation erased by mixing two intensities. It cannot be treated as physical destruction of energy. This accounting is exact for the retained equations. Changes of the trajectory in the finite-speed or nonlinear theory are outside it.

At the stationary charged state $P=0$. The minimum $E_t$ there is zero and the angular minimum is the state used to set the target. Once accumulated loss exceeds the initial excess over that total, the target charged state is inaccessible at any later time by the same [fixed-state minimum argument](opposing_motion.md#why-the-neutral-release-cannot-reach-this-solution-in-the-trial). This excludes that full charged and Maxwell state, including approach up to a global phase. Another state could share one or more of its readings. The [local velocity floor](preparation_skin.md#what-velocity-could-remove) is evaluated on the incident history of each trial. Its integral is a diagnostic for that history. Changing the material law could change the arriving rays too.

## Numerical scope

The [audit](../src/bhsm/systems/preparation_runs.py) integrates the first flight and all subsequent returns in separate intervals, passing the outgoing coefficients and driving fields through a quintic interpolant. Angular degrees seven and nine, radial orders 10 and 12 and 192 and 384 intervals per full period are compared for the passive and joint launches. The sampled $W$ changes by less than $10^{-6}$ and the differential by less than $3\times10^{-8}$. The joint and passive cases use the higher resolution in the record. Other trials use the lower. The reference calculation retains four shape modes in both resolutions. Resolution checks and the higher-degree [instantaneous stress test](preparation_stress.md) supply no infinite-dimensional error bound.

The model preserves the two angle averages, a reflected charged column and one independent face. It omits a moving scalar scale, nonlinear deformation of the background and independent motion of the two charged columns. The layer stress supplies its own angular reaction. Static pressure from the rest of the parent remains an input. No unmeasured parameters are promoted to particle predictions.
