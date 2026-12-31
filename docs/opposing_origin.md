# Where the opposing angular current originates

[Study](BHSM_OPPOSING_CURRENT.md) · [Closed return](recirc_loop.md) · [Source calculation](../src/bhsm/systems/opposing_origin.py) · [Checks](../tests/test_systems_opposing_origin.py)

**The earlier opposing moment is the angular momentum density of the charged pair and its own electromagnetic field, projected onto the first plane.** On this particular stationary branch the charged motion supplies almost all the first three measured moments. The direct Maxwell momentum slightly reduces the magnitude of the final reading. The electromagnetic field also changes the charged state itself. Separating terms in its stress does not measure what would happen if that field were switched off and the state solved again.

## Compute the moment from the charged side

Use the [linked circulating pair](circulation_moving.md) with the trace adjustment from the [parent calculation](circulation_streams.md). All moments use normalized optical volume. For $y=|z_1|^2$, $z=1-y$ use $K_0=1$ for the rigid rotation and $K_j=\sqrt{2(j+1)}P_j^{(0,1)}(2y-1)$ for $j\ge1$. With the [symmetric stress](circulation_stress.md) the first-plane angular moment is

$$
 M_j=\int_0^1 K_j\sqrt y\left(m_1(y)-m_2(1-y)-E_r B_2/\lambda\right)dy .
$$

Here $m_i$ denotes the mechanical momentum of the occupied column, with the reflected subtraction giving the other term. The electromagnetic contribution is the angular part of the energy flux. The electric current in Maxwell's equation is a different quantity. In particular the optical pair has zero total electric charge, Hopf electric current $1.99999999$ and angular momenta $(5,-5)$. Its energy $12.99947281$ includes the electric $0.00122445$ and magnetic $0.00175174$ energies once each. It agrees with $2E-U_E+U_B$ using the computed eigenvalue $E$.

To calculate the same moments without the stationary stress, project the [angular Hamiltonian variation](directional_flow_equations.md#differential-rotation-from-local-angular-momentum) on the first plane. The reflected pair has equal and opposite moment in the reflected second-plane profile. Hence the earlier two-plane generators give $\sqrt2 M_j$ for $j\ge1$, and $2M_0$ for the rigid generator. Write $K=K_j$, $K_R=K_j(1-y)$, $L=K_j'(y)$, $L_R=K_j'(1-y)$. With $U,D$ the two spin rows use $f=|U|^2+|D|^2$, $s_3=|U|^2-|D|^2$ and $s_2=2\Re(U^\dagger D)$. The terms are

$$
\begin{aligned}
 M_{\rm phase}&=\int [(n+\tfrac12)K-\tfrac12 K_R]f\,dy,\\
 M_{\rm spin}&=\tfrac12\int[yz(L-L_R)s_3+\sqrt{yz}(yL+zL_R)s_2]\,dy,\\
 M_{\rm connection}&=-\int K\rho yP\,dy,\\
 M_{\rm Maxwell}&=\lambda^{-1}\int 4Kyz\,V'(yP)'\,dy .
\end{aligned}
$$

$P(y)$ denotes the first-plane vector potential profile and $V$ the scalar potential. Here “spin” labels the derivative correction from symmetrizing the stress. It is no identification with observed electron spin. Gauss gives $\lambda\rho=-(4yz V')'$. Integration by parts cancels the undifferentiated angular profile in the last two terms,

$$
 M_{\rm connection}+M_{\rm Maxwell}
   =-\lambda^{-1}\int 4y^2z\,V' L P\,dy .
$$

Thus rigid angular momentum is $n$ per normalized first-plane column even as the field responds. The same cancellation leaves a nonzero local effect whenever the derivative term survives projection. The tests compare the canonical expression to the local stress at stationarity and to the earlier Hamiltonian variation for a disturbed complex state with independent transverse data.

## Compare with the circulating sky

Only after computing the charged moments do we compare with the [inverse stationary sky](circulation_streams.md). For the original stationary geometry the total angular momentum density must vanish locally. With the sky normalized as in the [closed model](recirc_loop.md), $Z=6/\gamma$, the resulting identities are
$$
 \sqrt Z\langle u h_0\rangle=-5,\qquad
 \sqrt Z\langle k_j h_0\rangle=-M_j,\qquad
 p_j=-M_j/\sqrt Z .
$$
The last sign uses the convention $w=A(\langle kh\rangle-p)$, so the physical charged term enters with a plus sign. The rigid moment stays outside the angular inverse. This check covers the rigid component and all nine retained nonrigid moments with absolute discrepancies below $10^{-9}$. The initial sky was constructed to balance the stationary stress. Their agreement verifies the source and normalization, leaving preparation and persistence as separate questions.

For an opposing profile held at these charged moments the [settled response](recirc_loop.md#what-can-survive) is $D_*=d^T(A^{-1}+\mathbf 1/3)^{-1}M/Z$ with $M$ restricted to $j\ge1$. Only three moments enter this readout. The entries are coefficients in the small-asymmetry comparison.

| Contribution | Rigid $M_0$ | $M_1$ | $M_2$ | $M_3$ | Contribution to $D_*$ |
|---|---:|---:|---:|---:|---:|
| Charged mechanical | 4.998644 | 7.853369 | 2.330804 | 1.512879 | $-4.98190078\times10^{-4}$ |
| Maxwell | 0.001356 | −0.000680 | −0.000034 | −0.000350 | $+4.35596601\times10^{-8}$ |
| Total | 5 | 7.852689 | 2.330771 | 1.512530 | $-4.98146518\times10^{-4}$ |

A control uses the [overlapping preparation](../src/bhsm/systems/loop_launch.py) at relative phase $i$ with zero electromagnetic data. It has the same rigid angular numbers and $M_1=-5$, opposite to the stationary value. Even a preserved angular inventory cannot by itself select the signed spatial pattern.
