# The cost of matching angular motion at each depth

[Overview](BHSM_AXIAL_RESPONSE.md) · [Angular constraint](axial_tensor.md) · [Calculation](../src/bhsm/systems/axial_shift.py) · [Checks](../tests/test_systems_axial_response.py)

The projected state at `b6750f84` has a zero **integral** of angular momentum. Its matter and fields have different distributions. Two checks below ask whether the difference can be removed with the saved extra energy. They use the weighted metric comparison and the [existing contact equations](return_contact.md). No earlier disturbed trajectory is needed.

## Local constraint in the old energy units

Use signed depth $x$ from the median, $s=\cos x$, $b=\pi/2$, $p=\Lambda s$, $m=\Lambda s^5$. Integrate both sides with $dx/2$ and denote this integral by brackets. For even integrands it is $\int_0^b dx$. Work on the clock $\tau=t_{\rm proper}/r$, with energy $rH$, $\zeta=R/r$, $I=2\pi^2 R$, $I_\tau=\zeta I$. The last conversion follows by changing both time and velocity in the action. The angular spin generator $S/2$ has expectation $\mathbf s_*$ in the saved signed state. Use $P=15s^2\Lambda^2/(2\pi)$ for its depth density. For the common and difference connections write $U_i,V_i$ for the canonical profiles reconstructed from the wave positions and momenta. Let
$$
 \mathcal L=P\mathbf s_*+p\sum_i U_i\times V_i,\qquad
 B(x)=\int_x^b\mathcal L(u)\,du .
$$
On zero total generator the primitive vanishes at both poles. Its sign relative to a primitive starting at the opposite pole has no effect on its squared norm. Eliminating the angular shift gives
$$
 \Delta H_{\rm shift}=\frac4{I_\tau}\left\langle\frac{|B|^2}{m}\right\rangle
  =\frac12\|\mathcal C(\mathcal L/p)\|^2 .
$$
On $x\ge0$ the code forms $\mathcal C$ by integrating the regular factor $\mathcal L/p$ against $p$ on each tail before weighting and squaring. It uses barycentric interpolation at the 192 half-cap quadrature nodes and 128 Gauss points on each partial interval. Reflection gives the same norm for an even or an odd source. For an odd source the primitive can be nonzero at the median. For even sources the zero-generator condition has to be enforced separately. The adjoint on the half interval selects the median value zero for the frame rotation. Define $\boldsymbol\chi=\delta H_{\rm shift}/\delta\mathcal L$ in this convention. This is the **negative** of the shift variable in the [tensor derivation](axial_tensor.md), converted to the old clock.

## Changing only the velocities cannot pay for it

Keep the wave positions, reference, matter, support and material fixed. Let each wave velocity change by $\delta V_i$, preserving the total angular generator. The linear change in kinetic energy is $\Omega$ times the change in axial generator because $V_i=\Omega\hat z\times U_i$ initially. It vanishes. Thus the cost of the velocity change itself is $\langle p\sum_i|\delta V_i|^2\rangle/2$.

Test the constraint against $f=\sin^2 x$ along the axis. Define
$$
 M=\langle f\mathcal L_z\rangle,\qquad
 A=\frac{I_\tau}{16}\langle m (f')^2\rangle,\qquad
 V=\left\langle p(f-\bar f)^2\sum_i|\hat z\times U_i|^2\right\rangle ,
$$
where $\bar f$ is the weighted mean with the same wave weight. Because the integrated generator is fixed, subtracting $\bar f$ does not change the moment variation $\delta M$. Cauchy gives a velocity cost of at least $(\delta M)^2/(2V)$. Integration by parts with $B$ gives a shift cost of at least $(M+\delta M)^2/(4A)$. Minimize their sum over every real $\delta M$ to obtain
$$
 \boxed{\quad\Delta H\ \ge\ M^2/(4A+2V)\quad}.
$$
The saved data give $M=.02677429$, $A=.17327568$, $V=.01012741$. The resulting .00100491 exceeds both saved disturbances, .00039589208 and .00040389329. The inequality allows arbitrary velocity redistributions on this background. It does not fix the cost for a different state or for a parent with its own compensating angular source.

## Let the whole projected rotation readjust

The saved record supplies projections, energy, frequency and inputs. Reconstruct its stationary vectors and check the projections before continuing them. Let $P_e$ denote orthogonal projection onto the even wave basis and $\widehat a\,u=a\times u$. With a provisional $\boldsymbol\chi$ define
$$
 T=\Omega\widehat z-P_e\widehat{\boldsymbol\chi}P_e .
$$
At stationary rotation the canonical velocities are $TU_i$, and the position equation has matrix $\mathrm{diag}(d)+T^2$. The constant spin term in the rotating Hamiltonian becomes $(\langle P\boldsymbol\chi\rangle-\Omega\hat z)\cdot S/2$. Retain the original scalar acceleration, scalar phase cancellation and both neutral projections. Recompute the extreme signed projectors, the axial generator equation, the two sets of fields and the spin density. Update the shift with the adjoint just derived. Check all components of the rotating equations, including the generator components not used to find the root.

| Quantity | Original projected rotation | With local angular constraint |
|---|---:|---:|
| Frequency in median frame | 2.10330449 | 2.11145650 |
| Total energy including the terms retained in each comparison | 5.10330755 | 5.10433430 |
| Extra energy above the old baseline | 0 | 0.00102675 |

The shift term alone would add .00109960 at unchanged data. At the readjusted point it adds .00095950. The remaining increase comes from changes to the other terms. The **net** increase is 2.542 times the larger impulse. Increasing the even wave count from 32 to 40 changes the increment by less than $10^{-11}$. This continues one branch. It does not minimize over all possible preparations.

Finite cost is weaker than regularity. The [endpoint check](axial_tensor.md) explains how a nonzero linear wave profile produces a logarithmic shift on the projected background. The weighted finite comparison does not enforce a smooth polar frame. It is used to test sensitivity in the [odd evolution](axial_drive.md). Its preparation would require additional support before assigning any disturbance energy. A closed parent would have to include that support in the local generator and work equations.
