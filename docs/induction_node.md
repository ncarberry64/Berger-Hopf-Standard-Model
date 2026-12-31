# Does the winding stay defined when the weights move back?

[Restoration](BHSM_RESTORATION.md) · [Initial margins](induction_winding.md) · [Shape feedback](induction_shear.md) · [Calculation](../src/bhsm/systems/induction_node.py) · [Independent checks](../tests/test_systems_induction_node.py)

**Some initially linked preparations arbitrarily close to the lower margin develop a zero in arbitrarily short positive time on the prescribed round control.** This statement concerns different preparations for different times. The [smaller protected interval](induction_winding.md#a-short-interval-with-a-genuine-gap) around equal weights remains intact. A zero interrupts the definition of the relative winding. Its value after the zero requires a separate calculation.

## Follow an actual zero

Let $s$ label the **initial** weights as in the [launch calculation](induction_winding.md). Write $s_-,s_+$ for the two critical values and $A,B$ for the upper and lower occupied rest blocks. Use the symmetry axis $T=i\sigma_3 W=\exp(i\theta\sigma_3)$ so $t=\cos\theta$. Conjugation by axial rotations preserves the initial data up to the same rotation of the spin basis. The field equations respect this symmetry. Uniqueness therefore keeps both occupied matrices diagonal on the axis. A zero in the spin-up diagonal entry forces an actual loss of rank. Gauge phases and spatial rotations of the spin frame preserve this rank.

For either endpoint choose the block index $j$ that closes there, $A$ at $s_-$ and $B$ at $s_+$. Write $L=\sqrt{(1+s)/2}$, $U=\sqrt{(1-s)/2}$, $r_0=L\alpha_1$, $r_1=-U\alpha_2$, so the cancelling components satisfy $r_{0j}=-r_{1j}\ne0$. Remove the lower-level time phase. At launch, $\theta=\pi$, the real derivative of the entry in $s$ is $D_j=r_{0j}/(1-s^2)$, while its angular derivative is $-i r_{0j}$. These directions are independent. The implicit function theorem gives a smooth real pair $s_j(\tau),\theta_j(\tau)$ making the entry zero. Use the local smooth solution for nearby data. The [band argument](parent_transport.md#why-the-full-spatial-estimate-closes) applies uniformly near both endpoints, with polynomial field products and smooth dependence on initial weights through the local contraction. One can take the finitely many time derivatives below in successively weaker spatial norms.

The free ray is $\theta=\pi+\omega\tau$. The first angular correction is cubic. In temporal gauge, after removing the common free phase, the free angular derivative on that ray stays purely imaginary. A cubic angular correction therefore changes no real term through fourth order. The first motion of the critical **initial** weight has the form
$$
 s_j(\tau)=s_j(0)+c_j\tau^4+O(\tau^5).
$$

## Compute the coefficient with all spatial products retained

Use $H_0=XD+\mu Z$ at launch, with $\mu=mR_0$. For $m=0,1$ label the two spatial columns $F_m$ proportional to $I,T$ with their own real rest amplitudes. Here $m$ is just a mode index. Let $k=m+3/2$, $E=\sqrt{k^2+\mu^2}$, $H_m=-kX+\mu Z$ and $\mathcal L=H_0-E$. The leading scalar potential in Coulomb gauge is $vt$ with $v=4\lambda b\sqrt{1-s^2}/3$.

First compute the contribution linear in $v$. Acting on $F_m$, a single potential insertion after removal of that mode's free phase is
$$
 -iv\sum_{n=0}^3\frac{(-i)^n\tau^{n+1}}{(n+1)!}\mathcal L^n(tF_m)
$$
through order four. The $n=0$ term is a common scalar phase. The $n=1$ term is imaginary on the moving ray and begins at order three since $\nabla t$ vanishes at the pole. For the next terms use $D^2=-\sum e_i^2+i\sigma_i e_i+9/4$ and $e_iF_m=im\eta_i\sigma_i F_m$, $\eta=(-1,-1,1)$ in the stated frame. On the axis, writing $u=\sin\theta$,
$$
 \mathcal L^2(tF_m)=[3t+iu(2m-1-2EX)]F_m.
$$
Differentiate in the full sphere before restricting to the axis. At $T=-I$, $\nabla\nabla t=I$ gives $\mathcal L^3(tF_m)=[(2m+3)X+6E]F_m$. Thus the real fourth-order vector from the field is
$$
 G=v\sum_{m=0,1}\left[\frac{\omega}{6}(2m-1-2EX)+
                   \frac{(2m+3)X+6E}{24}\right]r_m .
$$

Why is this enough for the common evolving field? Pass to temporal gauge by multiplying by $\exp(i\int\Phi\,d\tau)$. The potential now starts as $v\nabla t\,\tau$. Its square at order four in the state vanishes at the pole. The quadratic vector term is zero since the current and the initial magnetic field vanish. The cubic vector term there is zero as well. Indeed the [initial current derivative](induction_phase.md) is proportional to the vector part of $T$, which vanishes at the pole. Both its longitudinal and transverse parts vanish there. The shape correction to the electric field at this order is a matrix times $\nabla t$, again zero. Products of the linear vector term with the second-order geometric change enter only later. Consequently $G$ includes the entire real fourth-order electric contribution at the zero, without a weak-field assumption. The independent polynomial test calculates it in both gauges, removing the local scalar phase in Coulomb gauge before solving for the angular correction.

## Separate radius and shape

Write the round comparison as $R/R_0=1+\epsilon\sin^2(\pi\tau)$. For the [isolated invariant tensor response](induction_shear.md) write $d=8x_2(1-s)/3$. The two changes in the mode Hamiltonian at order two are
$$
 M_m=\epsilon\mu\pi^2 Z+\gamma m d X.
$$
The shape term is evaluated as a derivative at zero Einstein coupling. The invariant axial deformation preserves the two doublets. After removing the free phase an insertion of $M_m\tau^2$ gives $-i M_m r_m\tau^3/3$ and $(E-H_m)M_m r_m\tau^4/12$. Terms of cubic order in the homogeneous Hamiltonian give only imaginary fourth-order terms here. Combining terms gives
$$
 \boxed{\displaystyle c_j=-\frac{1}{D_j}
   \left[G+\sum_m\frac{(E-H_m)M_m r_m}{12}\right]_j .}
$$

| Initial weight at the zero | Electric contribution | Per unit radius amplitude $\epsilon$ | Per unit tensor coupling $\gamma$ |
|---|---:|---:|---:|
| $s_-$, upper block | +0.00351809646 | +0.00073353628 | +0.00019817047 |
| $s_+$, lower block | +0.00351809646 | −0.00073353628 | −0.00019821761 |

In the prescribed round problem $\gamma=0$. For the entire saved range $0\le\epsilon\le1/128$ the lower coefficient exceeds $0.0035$. For every sufficiently small positive $\tau$, taking the initial weight to be $s_-(\tau)$ therefore puts it strictly **inside** the original linked interval. By construction the upper block becomes singular at that time. No threshold time at the equal-weight center follows from this local expansion.

The last column is a separate response test. Its contribution to the distance between the two axial zero curves is negative, about $-0.00039639\gamma\tau^4$. This is a direct warning about stability tests. The same shape channel initially reduces a projected weight disturbance and narrows the separation of the two critical preparations. The axial curves need not describe every zero elsewhere. Additional scalar geometry, depth dynamics and material stress could change the result. The coefficients do not give a lifetime or imply that a physical electron decays.
