# Charged variations on the changing frame

[Deformation study](BHSM_DEFORMATION.md) · [Implementation](../src/bhsm/systems/deformation_spin.py) · [Checks](../tests/test_systems_deformation_spin.py)

A moving frame changes both the spatial energy of a charged wave and the way the spinor is carried through time. These changes enter the same action whose variations load the parent. The calculation retains the signed addition and vacancy of the [smooth comparison](circulation_moving.md). It uses no occupation selection rule.

## Local matrix elements

Use the [stationary angular conventions](selection_modes.md). In the two spin rows remove the phases $e^{i(r\phi+s\psi)}$ and $i e^{i((r+1)\phi+(s+1)\psi)}$ respectively. Put $x=\sqrt{y}$, $b=\sqrt{1-y}$. In the increasing-$y$ spatial frame the Pauli matrices acting on these rows are

$$
 \sigma_r=\begin{pmatrix}0&-i\\i&0\end{pmatrix},\quad
 \sigma_\phi=\begin{pmatrix}x&-b\\-b&-x\end{pmatrix},\quad
 \sigma_\psi=\begin{pmatrix}b&x\\x&-b\end{pmatrix}.
$$

The mass-leg matrices are $T=\operatorname{diag}(1,-1)$ and $M$ exchanging the legs. For a bra and ket, write $[X]$ for the local matrix element of $X$. Define

$$
 p_r=-2i x b\partial_y,\qquad
 p_\phi=x^{-1}\operatorname{diag}(r,r+1),\qquad
 p_\psi=b^{-1}\operatorname{diag}(s,s+1).
$$

Use the indices of each wave in its own derivative. In $[X p_j]_{\rm sym}$ average the term with $p_j$ acting on the ket and that with $p_j$ acting on the bra before conjugation. Compute the following seven densities once per pair,

$$
 [1],\ [M],\ [T],\ [T\sigma_i],\ [\sigma_i],\
 [p_j]_{\rm sym},\ [T\sigma_i p_j]_{\rm sym}.
$$

The scalar angular harmonic is the ket's key minus the bra's key. The spatial dipole and the mean require the same formula. The mass-leg exchange carries a minus sign on a second exchange. In rebuilding the second axis this sign must multiply the transferred vacancy. Conjugation of the imaginary radial vector entries also compensates their sign under a radial reflection. The tests recover every saved charged equation separately in both planes.

## Operator paired with the seven densities

Set $s=S+u$, $F=1+h$, $C=\exp(Q/2)$, $B=C^{-1}$ and $R=FB$ in the conformal optical metric. Here $B$ denotes the reciprocal frame. Let $\beta$ be the shift, $A$ the vector potential in the reference frame and $V$ the scalar multiplier of signed charge. With $D_{ij}=\nabla_j\beta_i$, define

$$
 \Theta_i=C\nabla_i B,\qquad
 \Omega=C\partial_t B-\beta_i\Theta_i+C D B,\qquad
 \operatorname{ax}(U)_a=\epsilon_{abc} U_{bc}.
$$

In this order the seven coefficients of the spinor Hamiltonian, including the time-dependent term moved to the right of the wave equation, are

$$
 V+\beta\cdot A,\quad
 \mu Fs,\quad
 \frac{\operatorname{tr}R}{2}+\frac14 R_{ai}\operatorname{ax}(\Theta_i)_a,\quad
 -R A,\quad
 -\frac{\beta}{2}+\frac14\operatorname{ax}(\Omega),\quad
 -\beta,\quad R.
$$

The $\sigma_j/2$ in the [mechanical derivative](coupled_shift.md#momentum-from-both-charged-columns) supplies the trace and $-\beta/2$. The $+\beta\cdot A$ term belongs to the mechanical momentum with its negative shift coupling. At $Q=0$ the last part of the spin coefficient is $-\operatorname{curl}\beta/4$. For a moving strain the extra connections are the [spatial frame](coupled_tensor.md) and [normal rotation](coupled_frame.md) terms. Derivatives of the trial fields include the reference frame rotation. For a test against a source at frequency $z$ the differentiated test supplies $+iz$, implementing time integration by parts. A conjugate physical wave instead has frequency $-\bar z$.

## Ordered derivatives

For each spatial or time derivative $d$, the exact expansion is

$$
 C\,d B=-\sum_{n\ge0}
 \frac{\operatorname{ad}_{Q}^{n}(dQ)}{2^{n+1}(n+1)!},
 \qquad C D B=\sum_{n\ge0}
 \frac{\operatorname{ad}_{Q}^{n}(D)}{2^n n!},
$$

where $\operatorname{ad}_Q(U)=QU-UQ$. Only odd commutator counts survive the axial contraction in the first series. At second order the surviving term is $-[Q,dQ]/8$. The spatial contribution is then $[T]\,Q:\operatorname{curl} Q/16$. Evaluate the expansions through degree four and sum all permutations of labeled variations. Repeated physical arguments require their multiplicity factorials outside this mixed derivative. Degree four is needed for a cubic source with a further geometric test.

The fixed-spinor Hessian is also evaluated directly from the [shear](coupled_tensor.md), momentum and rotation entries. It includes both the electromagnetic vector potential coupling to the signed current and the mixed shift with vector potential. Propagation of the charged columns and pure electromagnetic field energy are separate. The checks compare this matrix to the unrestricted local variations in the mean, doubled, mixed and first sectors. An independent finite matrix exponential and its directional derivative check all seven coefficients through fourth order at a nonuniform sample with both angular phases.
