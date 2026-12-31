# A linked state starting from the filled free reference

[Parent study](BHSM_PARENT_RESPONSE.md) · [Displacement](parent_slip.md) · [Gravity check](parent_dipole.md) · [Calculation](../src/bhsm/systems/parent_excited.py) · [Tests](../tests/test_systems_parent_excited.py)

**Two different spatial frequencies allow a positive-energy launch with a well-defined relative winding.** This addresses the [cost of preparing the previous reference](parent_inventory.md). Both spin orientations are occupied and two orthogonal holes are left behind. The signed net electric charge is zero. The state therefore cannot by itself identify a single charged electron.

## Which existing modes enter?

Use the prescribed round surface, conformal clock, unit-mean-square rescaling and spin conventions of the [earlier moving state](finite_state.md). The [spatial correction](bubble_correction.md) already exhibited levels of magnitude $3/2,5/2$. Work in the negative Killing frame. Put
$$
 W=U_-^\dagger U_+=w_0I+i\boldsymbol\sigma\cdot\mathbf w,
 \qquad T=i\sigma_3 W .
$$
This $W$ has degree $+1$ in the stated orientation. In this frame the dimensionless spatial Dirac operator is $-i\sigma_j e_j-3/2$, where $e_jW=i\sigma_j W$. Thus a constant spinor has eigenvalue $-3/2$, and $T\xi$ has eigenvalue $-5/2$ by $\sum_j\sigma_j\sigma_3\sigma_j=-\sigma_3$. Both have constant norm and their spatial overlap is zero. The axis 3 fixes an orientation for the example. No measured energy enters.

Let $k_1=3/2,k_2=5/2$. Evolve the two unit rest spinors $\alpha_j=(a_j,b_j)$ by
$$
 i\alpha'_j=(-k_j X+\mu Z)\alpha_j,\qquad
 \alpha_j(0)=\left(\sqrt{(1+\mu_0/E_j)/2},-\sqrt{(1-\mu_0/E_j)/2}\right)^T,\quad
 E_j=\sqrt{k_j^2+\mu_0^2},\quad \mu=mR .
$$
For each of the two orthogonal spin directions take the equal-weight sum
$$
 \sqrt V\psi_h=(\alpha_1\otimes\xi_h+\alpha_2\otimes T\xi_h)/\sqrt2 .
$$
The deficit is the complex conjugate acted on by $iY\otimes(-i\sigma_y)$. Spatial spin reversal commutes with the quaternionic matrices and sends each spin to its orthogonal partner. Rest reversal at each level gives an orthogonal vector of opposite launch energy. The four states are mutually orthonormal. Rephasing one spatial component of a deficit retains this orthogonality at launch. These occupations can thus start with the negative free subspace filled and the positive one empty. The instantaneous free energy sign is imposed only at launch.

For zero displacement the reversal preserves each local four-current. The common field vanishes by screening and the free matter evolution is exact. The relative electric contact is tested below. All six rotation charges cancel. The generators commute with the spatial Dirac operator, so terms between distinct eigenvalues vanish in each integrated generator. Within each level the occupied spin pair is related by spatial spin reversal, which reverses the Hermitian rotation generators. The same holds for the deficits even after a constant level rephasing. At launch there is zero magnetic field and zero Maxwell momentum. The combined angular charges stay zero by the Killing identity. Local momentum can still be present.

## Retain the actual initial states during motion

Take $R/R_0=1+\epsilon\sin^2(\pi\tau)$ with $0\le\epsilon\le1/128$, $\mu_0$ from the stored electron control. This smaller excursion is a sufficient bound for the two frequencies. It is not an inferred amplitude. The two Bloch axes at launch are $n_j=(-k_j,0,\mu_0)/E_j$. Over one period, the propagator differs in operator norm from the constant-radius one by at most $\mu_0\epsilon/2$ by integration. The real unit quaternion representation of the two-by-two propagator gives an axis error at most $\mu_0\epsilon/\sin E_j$ by normalization. A rotation about that perturbed axis any number of times moves $n_j$ by at most twice this error. An extra fraction of a period adds at most $\mu_0\epsilon$.

Writing $z_j=|a_j|^2-|b_j|^2$, the errors relative to the constant axes are bounded by $\mu_0\epsilon(1+2/\sin E_j)$. The saved mass gives $\sin E_1>0.99,\sin E_2>0.59$, hence $z_1-z_2>0.207\mu_0$ and $|z_j|<\mu_0$. With $A=(a_1 I+a_2 T)/\sqrt 2$ and $B=(b_1 I+b_2 T)/\sqrt 2$, the upper matrix is dominated by its constant term and the lower by its $T$ term. Each smallest singular value exceeds $0.051\mu_0$ by subtracting the magnitudes, or dividing the difference of squared magnitudes by their sum. The [relative polar map](parent_location.md) therefore has degree $-1$ for every cycle. Zero mass removes the margin and gives nodes at launch.

## What survives a finite electric displacement?

Change the $-5/2$ phase on just the deficit paired with spin up by $0<\delta\le10^{-4}$. In the free comparison the signed density comes entirely from the difference of two interference terms. The complex diagonal element of $T$ on either spin has real and imaginary parts along orthogonal unit embedding axes. The first harmonic therefore has amplitude $2|\alpha_1^\dagger\alpha_2|\sin(\delta/2)$. Each Bloch vector is within $\mu_0$ of negative $X$ by the previous bounds, giving amplitude between $0.99\delta$ and $\delta$. The free signed spatial current also changes. Its magnitude is at most $\delta$ by the unit Dirac velocity bound and the equal weights. It is linear in the embedding coordinates in this frame.

The [four-period bound](parent_slip.md) keeps this transverse forcing as well as Gauss and the induced response. It controls all spatial modes. Each occupied leg changes from its screened comparison by less than $0.14\delta$. A two-column block changes in operator norm by at most $\sqrt2$ times that amount, below $0.046\mu_0$. The interpolation retains both ranks, hence the relative degree. At every time in the interval the longitudinal field has strictly positive energy.

## The charge still occupies a much larger region than the link

Let $\chi$ be the eigenangle of $T$, with $\cos\chi=-w_3$. Outside a shell of half width $4\mu_0$ about the folded cancellation angle of $a_1+a_2 e^{is}$, the smaller singular value of the free $A$ exceeds $1.9\mu_0$ by the same cosine bound as in the [lowest-level test](parent_location.md). For the actual $A$ it exceeds $1.854\mu_0$. Since $|a_j+b_j|$ equals the Bloch distance from negative $X$ divided by $\sqrt2$, the free bound on $\|A+B\|$ is at most $(1/k_1+1/k_2+0.07)\mu_0/2$. Including both errors gives $\|A+B\|<0.66\mu_0$. The polar factor estimate applied to $A,-B$ now places the relative unitary within $0.44$ of $-I$ outside the shell.

Consequently the trace region defined in the location study lies in this shell. It has signed degree integral $-(1/2+1/\pi)$, while its occupied probability fraction is below **0.5%**. For the displaced case the root mean square density error is below $12(0.029)\delta$. The mean absolute signed density exceeds $[0.99\cdot4/(3\pi)-12(0.029)]\delta>0.07\delta$. Its peak is at most $(1+12\cdot0.14)\delta$. Multiplying by the shell volume bounds the fraction of integrated absolute signed charge in the region by **9%**. This upper bound is looser than in the other preparation. It does not imply a larger observed fraction.

## What does the new preparation cost?

The reference needs no additional preparation within the free block. The swap itself costs $RE=2(E_1+E_2)\simeq8.000000212$ before the separate Gauss term. The free integrated trace is $R\Pi=-2\sum k_j x_j$, where $x_j=\alpha_j^\dagger X\alpha_j$. Interference integrates out and $1+x_j<\mu_0^2/2$. Even including the displaced field and the change of state gives $R\Pi>7.9999$ through the four periods. This is pressure the parent must receive. The [normal work](parent_work.md) and [gravitational dipole](parent_dipole.md) are independent tests of that reaction. No mass, size or external energy scale has been fitted.
