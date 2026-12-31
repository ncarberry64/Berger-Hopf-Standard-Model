# What receives the energy while the magnetic field grows?

[Grounding study](BHSM_GROUNDING.md) · [Calculation](../src/bhsm/systems/grounding_parent.py) · [Checks](../tests/test_systems_grounding_parent.py)

**At all five saved returns the magnetic field gains energy while the charged sector as a whole gives energy to the parent.** Most of the instantaneous magnetic gain comes through the transverse electric field. The parent responds through differential rotation and deformation. At this instant both paths take energy out of the charged sector. The direction of work can change as the solution evolves.

These are global optical rates at trip 1431, using the right limit for incoming rays from the saved trace. The calculation takes no further steps. The four comparison states share the same model and reference preparation. Agreement in sign tests sensitivity to those disturbances at this time only.

## Follow the energy

The table gives rates per common optical time in the reference state. Each energy includes its own linear strain correction. Matter includes the current interaction. The last two rows account for the losses already defined by the contact equations. Their subsequent physical destination is unspecified.

| Store | Rate |
|---|---:|
| Matter and current interaction | −0.008961534 |
| Longitudinal electric | −0.000119728 |
| Transverse electric | +0.006736304 |
| Magnetic | +0.000913083 |
| Constrained rotation | +0.001561894 |
| Material | −0.000253975 |
| Strain oscillator | −0.000114706 |
| Strain coupling to rays | +0.000656778 |
| All rays | −0.000522482 |
| Angular contact loss | +0.000103888 |
| Shear contact loss | +0.000000478 |

The charged sector gives up 0.001431875, of which the evolving parent gains 0.001327509. The two loss rates sum to 0.000104366. Counting the stored ray energy again as an incoming source would double count it.

### Field conversion

Use the [charged Hamiltonian](../src/bhsm/systems/opposing_pair.py) and [strain vertex](../src/bhsm/systems/preparation_force.py). Let $p,v$ denote the vector potential and its canonical momentum. For physical strain $D$ write $B_D,W_D,G_D$ for the respective magnetic, electric and Gauss matrices contracted with $D$. Define

$$
 F=(\Omega^2+B_D)p,\qquad u=(I+W_D)v=\dot p,\qquad
 V=(\lambda\,{\rm diag}(1/g)+G_D)\rho .
$$

Here $g$ holds the positive Gauss eigenvalues. The Hamiltonian terms are $p^TF/\lambda$, $v^Tu/\lambda$, $\rho^TV/2$ and $-2p^Tj_D$, where $j_D$ includes the strain correction to the current. The rotation vertex $C$ is the contraction of the shift difference with the Gauss improvement. The Maxwell equation gives $\dot v=-F+\lambda j_D-\lambda C^T\rho/2$. Consequently

$$
\begin{aligned}
 \dot H_B &= 2F^Tu/\lambda+p^TB_{\dot D}p/\lambda,\\
 \dot H_T &= -2F^Tu/\lambda +2j_D^Tu-\rho^TCu+v^TW_{\dot D}v/\lambda,\\
 \dot H_L &= V^T\dot\rho+\rho^TG_{\dot D}\rho/2 .
\end{aligned}
$$

Conversion supplies 0.00091307265 of the magnetic rate. Explicit deformation supplies $9.920\times10^{-9}$. The current term supplies 0.00763887919 to the transverse electric store. The full potential rate $u$ and the state already include the parent's response. A small explicit shape term cannot establish what would happen if the parent were removed.

### Where the work goes

For shift difference $s$, improved angular vector $J$ and raw pressure vertex $P$, the two powers **into** the charged sector are

$$
 A=-s^T\dot J=-0.001224277,\qquad S=\dot D^TP=-0.000207599 .
$$

These follow by differentiating $H_0+D^TP$ along its Hamiltonian flow plus the shift generator. The code differentiates the energy itself and checks both reciprocal balances using the [return equations](../src/bhsm/systems/preparation_history.py). Each ray rate includes transport by the corresponding angular or tensor generator and any contact jump. With $R_i$ denoting ray energy and $L$ a loss register,

$$
\begin{aligned}
 A+\dot H_{\rm shift}+\dot H_{\rm material}+\dot R_1+\dot R_2+\dot L_{\rm angular}&=0,\\
 S+\dot H_{\rm strain}+\dot H_{\rm coupling}+\dot R_{\rm tensor}+\dot L_{\rm shear}&=0 .
\end{aligned}
$$

The first ray sector loses 0.000255092, the second gains 0.000067563, and the tensor sector loses 0.000334952. For both contacts the loss rate is $(1-\epsilon)$ times mismatch contracted with its jump. The incoming trace is the first sample of the completed flight minus the appropriate accumulated delay.

## Follow the angular momentum

The [rigid projection](opposing_origin.md) separates the Maxwell contribution $\int_0^1\rho yP_{\rm vec}\,dy$ from the opposite connection term in matter by Gauss integration. The remainder is winding times column norm squared. In the first plane the field gains 0.003641325 per unit time and matter gives exactly that much. The second plane has the reflected signs. Independently the first ray sector gives 0.025757262 to the material and the second ray torque vanishes. The charged and parent sectors each keep their total rigid angular momentum. Differential rotation can do work even with zero net rigid torque.

The saved norm leaves a rigid inventory discrepancy below $1.6\times10^{-8}$, with no renormalization. The rate balances close within $10^{-11}$ in these numerical checks. This accounting leaves the direction of subsequent feedback, the microscopic destination of the contact losses and the physical grounding hypothesis open.
