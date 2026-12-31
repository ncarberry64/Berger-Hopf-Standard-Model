# What it takes for directional pressure to repeat

[Study](BHSM_RECURRENCE.md) · [Shear conditions](cycle_shear.md) · [Optical strain equations](preparation_dynamics.md) · [Calculation](../src/bhsm/systems/recurrence_pressure.py) · [Tests](../tests/test_systems_recurrence_pressure.py)

**A repeating pressure can leave the parent moving differently after every trip.** The layer transmits the diagonal intensity at the meridian unchanged. Its coupling to the two diagonal strains gives four undamped frequencies close to integer multiples of the return frequency. A one-trip pressure history admits a unique repeating state in the part of the flow that acts back on those components. The actual state has to reach it.

This result concerns the retained optical equations with a given source. It does not choose the charged motion, supply missing isotropic support, or change the [independent shear restrictions](cycle_shear.md).

## Mean force balance including the passing rays

In the [existing model](preparation_dynamics.md#check-energy-and-memory-on-the-way-forward), $T=2\pi$, $a$ is the bulk displacement in units of $\sqrt\gamma$, $P$ is the raw charged and Maxwell pressure derivative and $h$ is the tensor intensity. Keep the stored order of degree-zero diagonal, degree-zero shear, degree-two diagonal, degree-two shear. With flight age $r$, the symbol $K$ and the combined average $\langle\cdot\rangle$ over labels and age,
$$
 \ddot a+\Omega^2 a+\langle K h\rangle=-\sqrt\gamma P,\qquad
 \partial_t h=-\partial_r\ell,\qquad \ell=h+K^Ta .
$$
The diagonal traces of $\ell$ transmit, and each diagonal ray has zero conserved age mean of $h$ in this preparation. Shear traces satisfy $\ell(0)=q\ell(T)$ with $q=1-2\epsilon$ and $0<\epsilon<1$. The two sectors are orthogonal by parity.

Write a bar for an age mean at fixed labels. Form the primitives
$$
 L_d(r)=\int_0^r (K_d-\bar K_d)\,ds,\qquad
 L_s(r)=\int_0^r K_s\,ds-\frac{T}{1-q}\bar K_s .
$$
The first vanishes at both ends and the second satisfies $L_s(T)=qL_s(0)$. Hence integration by parts in age gives
$$
 \frac{d}{dt}\langle Lh\rangle
 =\langle K h\rangle+\langle K_f K_f^T\rangle a ,
 \qquad K_f=(K_d-\bar K_d,K_s)
$$
with the components interleaved as above. The zero diagonal means are essential. For nonzero conserved means one must add their static stress to the load.

Let $[\,]$ be a time average and $\Delta$ an endpoint difference on any window of length $H$. The **exact balance** is
$$
 \boxed{D[a]+\sqrt\gamma [P]=-\frac{\Delta(\dot a+\langle Lh\rangle)}{H}},
 \qquad
 D=\Omega^2-\langle K_f K_f^T\rangle
 =\operatorname{diag}(44/5,8,1688/35,48).
$$
On an exact cycle the right side vanishes. It also tends to zero on long windows with bounded velocities and sky norms. It need not vanish on one flight. In the history record the field named **static_residual** is the left side, while **dynamic_mean** is $\Delta\dot a/H$. Their sum estimates the negative change of the projected ray contribution per unit time. Neither zero mean load imbalance nor small strain implies instantaneous cancellation.

**The moving material has its own balance.** Use the [layer variables and measure](preparation_skin.md#local-motion-and-recoil) with first angular mismatch $g_1$, inertia $I$, relative velocity $v$, displacement $x$ and mode stiffness $\Lambda^2$. Then
$$
 I\left(\Lambda^2[x]+\Delta v/H\right)=\frac{2\epsilon}{T}U^TQ[g_1].
$$
Since $U^T Q U=\mathbf1/6$, Cauchy–Schwarz bounds the squared norm of this impulse rate by $\epsilon\,\Delta E_{\rm mix,1}/(3T(1-\epsilon)H)$, using only the angular mixing increment. In a lossless return the mean of every nonrigid $x_l$ vanishes. The rigid coordinate can drift. Also $[\dot x]=[v]+C[w_1]$, so zero mean nonrigid displacement permits a nonzero mean relative flow. The restoring term and inertia can act at every instant. The optical equations assume background support for the layer and do not infer its static rest stress from these perturbations.

## Reduce the transparent pressure response

The diagonal symbols follow from the [existing tensor frames](../src/bhsm/systems/directional_vertices.py). For angular ray labels $u,v$ put $A=u^2+v^2$, $B=u^2-v^2$, $F=1-3A$, $G=5-35A$. Along age $z=2y-1$ has mean $B$, angular frequency 2 and squared amplitude $W=(1-A)^2-4u^2v^2$. The two diagonal symbols are
$$
 K_0=-\sqrt2 F,\qquad
 K_2=-\frac{3}{2\sqrt7}(Gz^2+20Bz-F).
$$
Their age means have squared label norms $4/5,8/35$ and zero mutual inner product. The oscillating part of $K_2$ has two age pairs $\pm m$ with total weights
$$
 b_2=\frac9{56}\mathbb E[(2G+20)^2B^2W]=8/21,\qquad
 b_4=\frac9{224}\mathbb E[G^2W^2]=4/21 .
$$
The [same isotropic face measure](cycle_shear.md#which-pressure-is-necessary) gives these identities by integration of polynomials in $u^2,v^2$. The tests use exact beta moments. Subtracting only the oscillating weights from $244/5$ gives the diagonal entry $1688/35$. The shears instead subtract their full $4/5$.

Let $R_m$ be the contribution of age pair $\pm m$ to $\langle K_2 h_d\rangle$. The age-independent contributions vanish by the conserved means. Twice differentiating in time and integrating by parts in age yields
$$
 \ddot R_m+m^2 R_m=-m^2 b_m a_2 .
$$
In the [stored tensor moments](../src/bhsm/systems/preparation_history.py), entries 3 and 5 counting from zero are $R_2,R_4$, while entries 4 and 6 are $\dot R_2/2,\dot R_4/4$. Define the visible coordinates
$$
 y=(a_0,a_2,R_2/(2\sqrt{b_2}),R_4/(4\sqrt{b_4}))^T .
$$
Here and below 0 and 2 refer to the diagonal degrees. The closed equations are
$$
 \ddot y+My=-\sqrt\gamma(P_0,P_2,0,0)^T,\qquad
 M=\begin{pmatrix}
 44/5&0&0&0\\
 0&244/5&2\sqrt{b_2}&4\sqrt{b_4}\\
 0&2\sqrt{b_2}&4&0\\
 0&4\sqrt{b_4}&0&16
 \end{pmatrix}.
$$
For the diagonal rows the endpoint correction in the mean balance can therefore be checked directly as
$$
 -\Delta(\dot a_0,\dot a_2)/H
 +\left(0,\sum_{m=2,4}\Delta\dot R_m/m^2\right)/H .
$$
All diagonal intensity components orthogonal to these mean and rotating columns translate freely in age. They repeat after one flight and are invisible to the retained stresses. There is no decay theorem for them.

## Resonance and return

The matrix is positive by its Schur complement. Its squared frequencies are $44/5$ and the roots of
$$
 35x^3-2408x^2+36240x-108032=0 .
$$
The cubic has no root modulo 11 and its leading coefficient survives that reduction, proving irreducibility over the rationals. Thus all four frequencies are irrational. In increasing order they are about 1.99143648, 2.96647939, 3.98844639 and 6.99474633. None of their free oscillations closes after any positive integer number of flights.

For a given smooth $T$-periodic pressure, each Fourier coefficient solves the invertible system with matrix $M-n^2\mathbf1$. **There is no exclusion on the diagonal pressure coefficients.** At $n=2,4$ the corresponding ray row forces $a_{2,n}=0$. The ray moment then carries the whole load $R_{n,n}=-\sqrt\gamma P_{2,n}$. This cancellation is missed by dividing through by $m^2-n^2$. The degree-zero displacement responds independently. The reflected shear instead obeys the [two pressure ratios](cycle_shear.md#which-pressure-is-necessary).

These equations give the unique periodic visible state for that forcing, including any integer multiple of $T$ used as a period. For a general proposed period $H$ use frequencies $2\pi n/H$. At a true eigenfrequency the projected force coefficient must vanish or the resonant term grows linearly in time. When it vanishes the homogeneous amplitude at that frequency remains free. Any freely translating invisible component must also repeat on the proposed period. The angular and shear timing rules alone do not prove the diagonal source has period $T$.

## Measure the error without a second evolution

Resolve $y$ in orthonormal eigenvectors of $M$ and put $z_j=\dot y_j+i\omega_j y_j$ in these modal coordinates. Compare one measured flight with the hypothetical repetition of that same diagonal pressure on every flight. The difference of any two visible solutions under identical forcing rotates freely. Therefore
$$
 z_j(T)-z_j(0)=(e^{i\omega_j T}-1)(z_j(0)-z_{j,*}(0))
$$
where the asterisk denotes the unique repeating response. This construction also works for an integrable pressure window whose periodic continuation has a jump. The diagnostic **diagonal_distance** is
$$
 \mathcal E_{\rm diff}
 =\frac12\sum_j\frac{|\Delta z_j|^2}{4\sin^2(\pi\omega_j)} .
$$
This is the quadratic energy of the visible difference, since the ray pair contributes $(R_m^2+\dot R_m^2/m^2)/(2b_m)$ before the pressure interaction. The factor $|e^{i\omega T}-1|$ is only 0.03301 in the mode nearest seven. A small endpoint change can hide a much larger displacement from a periodic solution.

The calculation uses two endpoints and no replay. The diagnostic measures a distance under the observed forcing. It supplies no expenditure to add to the loss ledger. In a coupled experiment changing the starting state can change the pressure history itself.
