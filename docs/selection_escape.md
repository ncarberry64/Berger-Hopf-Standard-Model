# Does fixing angular momentum select the fifth power?

[Selection study](BHSM_SELECTION.md) · [Stationary pair](circulation_moving.md) · [Calculation](../src/bhsm/systems/selection_escape.py) · [Checks](../tests/test_systems_selection_escape.py)

The saved parent carries angular numbers $(-5,5)$. Restrict to one monomial for the added state and the reflected vacancy of the same power $n$. Their total numbers are $(n,-n)$. With that restriction, canceling the parent requires $n=5$. This is a statement about what was prepared. The saved parent was inferred from that same pair.

**Allowing coherent mixtures destroys this apparent selection even at fixed total angular momentum.** Hold the old magnetic field, initial metric and vacancy fixed for an energy comparison. Keep the two rotation symmetries of the equations but let the state depend on the first phase. In the *same* stationary Hamiltonian, take the positive levels $u_1,u_5,u_9$ continuing the three free unpaired columns. No new supporting population is fitted.

$$
 \psi=\sqrt{1-t}\,u_5+\sqrt{t/2}(u_1\pm u_9),\qquad 0\le t\le1/4 .
$$

Here $t$ is mixing weight, not elapsed time. Different phase powers are orthogonal and the mean power is five. The other angular number of the added column is unchanged. The relative pair remains orthogonal. Solve Gauss again, with zero transverse electric data. In canonical angular momentum the mechanical connection term cancels the corresponding field term by Gauss and integration by parts. The remaining electromagnetic angular term pairs a longitudinal electric field with the Lie derivative of a co-closed potential along a Killing rotation, so vanishes. The two combined rotation numbers are unchanged.

On the first axis $y=1$ the dominant component is $e^{5i\phi_1}$ times a constant plus two oscillating corrections in the bracket. The central term dominates their sum by more than 0.50 even at the largest mixing. Hence the winding in the fixed smooth spin frame stays five by continuous deformation without a zero. This tests one component on one loop. The [electric orientation test](selection_twist.md) is independent.

## Keep the electric energy in the comparison

Let $f_{ij}$ denote the real radial overlap of the spin rows, with phase $e^{i(j-i)\phi_1}$ removed. The charge change is
$$
 \delta\rho=t h+\sqrt{2t(1-t)}\,d_\pm\cos(4\phi_1)
                 \pm t b\cos(8\phi_1),
$$
with $h=(f_{11}+f_{99})/2-f_{55}$, $d_\pm=f_{15}\pm f_{59}$ and $b=f_{19}$. Write $C_j$ for the radial quadratic form of the scalar inverse Laplacian at azimuth $j$. It divides the squared normalized Jacobi coefficients by $(j+2k)(j+2k+2)$ and omits the zero eigenvalue. The original voltage is already in the Hamiltonian eigenvalues $E_i$. Add only the remaining quadratic electric term,
$$
 \Delta{\cal H}
 =t[(E_1+E_9)/2-E_5]+\frac\lambda2
 \left[t^2 C_0(h)+t(1-t) C_4(d_\pm)+t^2 C_8(b)/2\right].
$$

At small mixing the level contribution per unit weight is $-0.000192816$. With opposed phases the electric cost restores only $0.0000321874$. The resulting slope is negative throughout this interval. With equal phases the initial slope is positive. At $t=1/4$ the respective changes are $-0.00004016$ and $+0.00007546$. Both preparations reduce the half-volume contrast from 0.968722 to 0.941239 because the cross terms average to zero across that cut.

The result is an energy saddle on the controlled optical slice. Equal angular totals and a retained winding do not specify the energy minimum. The construction does not solve disturbed local gravitational constraints or prove that time evolution takes either path. The [wave calculation](selection_modes.md) releases the electromagnetic degrees of freedom.
