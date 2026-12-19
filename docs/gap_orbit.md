# What a charged trajectory would feel inside the stack

[Main study](BHSM_GAP_FLOW.md) · [Electric boundary problem](gap_stack.md) · [Metric convention](gap_metric.md) · [Orbital code](../src/bhsm/systems/gap_orbit.py) · [Checks](../tests/test_systems_gap_orbit.py)

The shift and the magnetic field it induces enter the charged equation in different places. A local orbital test separates them. This test uses the orbital principal symbol of the [intrinsic charged action](../theory/ae31_c2_intrinsic_m4_lepton_action.md) and its [local electromagnetic convention](../theory/ae31_c2_local_em_ward_identity.md). No extra action coefficient is introduced. The path and the occupation are prescribed. No claim is made that carbon supplies this orbit, that the principal symbol describes a carbon band, or that a spinor returns with a particular spin phase.

## First solve for both fields

In the stack, apply one height harmonic with bottom and top values $h_1,h_2$ at a chosen lateral center. Write $t=z-H/2$, $d=H/2$, $E_0=V/H$ and $l=\lambda Z$. The first-order potential is $E_0 R$. The middle value $R_m=b(h_1-h_2)/(2a+g)$ depends on the difference. Its odd part is
$R_{\rm odd}(t)=-(h_1+h_2)\sinh(kt)/(2\sinh(kd))$. This part vanishes at the middle and is unaffected by the screen. The planar circulation density of the metric shift is

$$
 (\nabla\times\mathbf v)_z\big|_m=l E_0 k^2 R_m.
$$

For coordinate-pinned charges the magnetic field also needs the longitudinal subtraction $Z\mathbf B=\mathbf M_g-\nabla\psi$. To first order in the ripple, $M_{g,z}=0$, $\mathbf M_{g,\parallel}=-\lambda Z^2 E_0^2\nabla_\parallel R$ inside the slab and zero outside. The Poisson equation for $\psi$ has kernel $-e^{-k|t-t'|}/(2k)$ and source $\lambda Z^2E_0^2 k^2 R$. Differentiating at $t=0$ selects the odd part. Thus

$$
 B_z(0)=-l E_0^2 k^2(h_1+h_2)J/2,\qquad
 J=\int_0^d e^{-kt}\frac{\sinh(kt)}{\sinh(kd)}dt
   =\frac{H-(1-e^{-kH})/k}{4\sinh(kH/2)} .
$$

The first-order **local** magnetic field can have either sign. Its full-cell average is zero. The spatially averaged projected source moment from the previous chapter starts at second order. A uniform infinite sheet and a finite patch with returning edge currents have different far-field measurements.

At fixed polarization and linear screening the shift circulation is odd in $V$ and in exchange of the two height maps. The induced magnetic flux is even in both operations. Reversing the source spin flips both. In particular equal heights can cancel the first without canceling the second. Equal and opposite ripples give the reverse. These parities are useful controls. Other material responses can have the same parities.

## Now insert a test charge

Use a circle of radius $r$ in the middle plane, perimeter $L=2\pi r$, with no backreaction from the probe. A Fourier mode contributes $J_0(kr)$ times its central scalar value to the line mean $\bar\Phi$. Its central curl or field times $\pi r^2\,2J_1(kr)/(kr)$ gives the shift circulation $\Gamma=\oint\mathbf v\cdot d\mathbf x$ or magnetic flux $\Phi_g$ through the circle. Here $J_0,J_1$ are Bessel functions. The code sums both harmonic families before differentiating.

For $A=-\Phi\,dt+\mathbf A\cdot d\mathbf x$ the positive mass shell gives $E=q_p\Phi+\mathbf v\cdot\boldsymbol\pi+\sqrt{m^2+\pi^2}$, $\boldsymbol\pi=\nabla W-q_p\mathbf A$. Let $p=(2\pi n-q_p\Phi_{\rm ext})/L$ be the unperturbed signed momentum for a specified traveling orbital branch, $\epsilon=\sqrt{m^2+p^2}$, $I_0=q_p p/(L\epsilon)$. Here $q_p$ is the probe charge. The nonzero integer winding is an orbital comparison in units $\hbar=1$. For a constrained path the first variation of the circulation of canonical momentum vanishes. At fixed $L$ this gives

$$
 E_n=\epsilon+q_p\bar\Phi+\frac pL\Gamma-I_0\Phi_g,
 \qquad
 I=-\partial_{\Phi_{\rm ext}}E_n
 =I_0+\frac{q_p}{L^2}\Gamma-\frac{q_p^2m^2}{L^2\epsilon^3}\Phi_g .
$$

The applied flux here is a test parameter conjugate to circulation with sources held fixed. For a uniform perpendicular probe field the moment is $m_z=\pi r^2 I$. The opening force from the very same energy is

$$
 F_H=-q_p\bar\Phi_H-\frac pL\Gamma_H+I_0(\Phi_g)_H,
 \qquad \partial_H I=\partial_{\Phi_{\rm ext}}F_H.
$$

Pressure from a population requires its number per area and its equilibrium response. This reversible expression omits spin transport, scattering, changes of the path and feedback of probe charge and current. It describes first-order phase accumulation along a guided trajectory. An exact degenerate standing-wave problem would require checking backscattering and diagonalizing the traveling partners.

Changing $n$ alone at zero applied flux reverses the baseline current. With a fixed oriented source the two induced terms can survive. Reversing the source as well gives the time-reversed control, with opposite current and the same energy and force. With equal weights on all centers the linear-height terms cancel because every harmonic has zero mean. A surviving bulk current needs occupied states, nonuniform sampling, correlations or higher orders. Adding a population of these probe moments to the earlier source as if it were already self-consistent would count an unverified contribution.

## Reproduce the comparison

The [record](../artifacts/systems/gap_flow.json) uses a length unit of 1 nm, $r=2$, $m=1$, $n=5$, $q_p=-1$, $V=0.1$, $l=-0.01$ in the corresponding natural units, with $g=0$ and no applied flux. These deliberately visible synthetic inputs exercise signs and derivatives. The bias is in natural units here, distinct from the 0.1 V electrostatic example. No absolute material coefficient follows. The [tests](../tests/test_systems_gap_orbit.py) check disk and line integrals by quadrature, integrate the magnetic Green function, differentiate the level with respect to both controls and check the reversed branch and uniform sampling.
