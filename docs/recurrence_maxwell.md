# What has to cancel at the Maxwell frequencies?

[Study](BHSM_RECURRENCE.md) · [Angular conditions](cycle_source.md) · [Charged levels](cycle_beat.md) · [Calculation](../src/bhsm/systems/recurrence_maxwell.py) · [Tests](../tests/test_systems_recurrence_maxwell.py)

The free levels can produce a strong twice-per-flight **angular momentum** signal. Their bare **electric current** supplies exactly zero resonant drive to the transverse Maxwell oscillator at that frequency. The same cancellation holds at every transverse resonance. In the interacting equations the charged column changes, and the two angular directions and strain also act on the field. A closed cycle must balance all these contributions.

There is a second restriction. In the massless free comparison at winding five, the matter angular source by itself can satisfy the lossless flow conditions at frequencies $2,4,\ldots,12$ only by vanishing there. At frequency four the flow permits one spatial pattern, but the free matter term cannot generate that pattern on its own. A combination of field momentum and changes in the charged motion could supply it.

## A test on the actual trajectory

Use the [canonical equations](../src/bhsm/systems/opposing_pair.py) and the [raw stress variation](../src/bhsm/systems/preparation_force.py). For transverse potential $p$ and its canonical speed $v$ put $\omega_l=2(l+1)$, $l=0,1,\ldots$. Products by $\omega$ below are componentwise. Let $\rho$ denote the scalar charge moments, $j_l=c^\dagger M_l c$ the bare electric current with $M_l$ the negative of the potential vertex, and $X(\sigma)=\sum_j\sigma_j X_j$ the angular field momentum vertex called `cross` in the implementation. Put $a=w_1/\sqrt{2Z}$ and $b=w_2/\sqrt{2Z}$.

With the physical strain $d$, the tensor contribution to $(\dot p,\dot v)$ is
$$
 G=\sum_i d_i W_i v,\qquad
 H=-\sum_i d_i(B_i p+\lambda m_i(c)).
$$
Here $W_i,B_i$ are the speed and potential matrices of the [strain vertices](../src/bhsm/systems/directional_vertices.py) and $m_i(c)_l$ is the expectation of their matter-potential vertex. The strain evolves with the unsubtracted pressure of the same state. Define
$$
 Z_{\rm em}=v+i\omega p,\qquad
 F_{\rm env}=-\tfrac\lambda2 X(a)^T\rho+\tfrac\lambda2 X(b)^T\rho+H+i\omega G .
$$
Then
$$
 (\partial_t-i\omega)Z_{\rm em}=\lambda j+F_{\rm env}.
$$
The angular **difference** enters the Hamiltonian. The sum used for the spatial readout cannot replace it. The term $i\omega G$ is required because strain changes the relation between canonical speed and $\dot p$.

With $T=2\pi$ the change of each oscillator over a flight starting at $s$ is exactly
$$
 \Delta Z_{{\rm em},l}=\int_0^T e^{-i\omega_l t}
       (\lambda j_l+F_{{\rm env},l})(s+t)\,dt .
$$
It vanishes for a one-flight return. More generally, over an arbitrary interval of length $L$ the corresponding integral equals $e^{-i\omega_l L}Z_{{\rm em},l}(s+L)-Z_{{\rm em},l}(s)$. Bounded fields force the long-window resonant average to vanish, with modulus at most $2\sup|Z_{{\rm em},l}|/L$. A finite change on a single trip is compatible with that condition. Even exact cancellation says nothing about the homogeneous Maxwell wave left over.

## Two free transition rules

Use winding $h$, $y\in[0,1]$, $z=1-y$ and the [Jacobi representation](../src/bhsm/systems/circulation_moving.py). First remove the mass coupling **only in the comparison operator** $H_f$. In its first block the levels are
$$
 E_k^+=h+3/2+2k\quad(k\ge0),\qquad
 E_k^-=-h-1/2-2k\quad(k\ge1).
$$
The second block reverses their signs. The vertices have no matrix elements between these two blocks. Up to an overall normalization each first-block eigenmode has rows $y^{h/2}(f_k,\sqrt{yz}\,g_k)$, where $f_k$ is the monic shifted Jacobi polynomial with weight $y^h$. The eigenvector ratio in the two by two block and the derivative normalization give
$$
 g_k=\alpha_k f_k',\qquad
 \alpha_k^+=1/(k+h+1),\qquad \alpha_k^-=-1/k .
$$
In particular $g_0=0$ and $t_k=k\alpha_k$ is the coefficient of $y^{k-1}$ in $g_k$ for $k>0$. Set $t_0=0$.

### Transitions on the same branch

Both vertices have local form
$$
 \begin{pmatrix}D+L&\sqrt{yz}\,K\\ \sqrt{yz}\,K&-D+L\end{pmatrix}.
$$
For the current of degree $l$ let $P$ be the vector polynomial of degree $l$, orthonormal with weight $y$, and $P^R(y)=P(1-y)$. Then $D=yP+zP^R$, $K=P^R-P$, $L=0$. For the angular moment of degree $j$ use the [angular profiles](directional_flow_equations.md#differential-rotation-from-local-angular-momentum) $F,G$ and put
$$
 D=yz(F'-G')/2,\qquad K=(yF'+zG')/2,\qquad L=(h+1/2)F+G/2 .
$$
Use $q=l$ or $q=j$ respectively. In both cases $D$ has degree at most $q+1$ and $K,L$ at most $q$. The coefficient of $y^q$ in $K$ is the negative of the coefficient $d$ of $y^{q+1}$ in $D$.

For the transition $b\to a$ with $a>b$, applying this matrix to mode $b$ gives reduced rows of degrees at most $b+q+1$ and $b+q$. Their highest allowed coefficients are $d(1+t_b)$ and $-d(1+t_b)$. Orthogonality against $f_a$ and $g_a$ with weights $y^h$ and $y^{h+1}z$ excludes $a>b+q+1$. At equality both coefficients vanish on the negative branch. On the positive branch they cancel after integration because
$$
 \int_0^1 y^{h+1}z\,g_a y^{a-1}dy
 =\alpha_a(a+h+1)\int_0^1 y^h f_a y^a dy .
$$
This follows by integration by parts and orthogonality to $y^{a-1}$. Thus on the same branch the absolute gap can be at most $2q$ for a nonzero transition. In particular it is strictly below the transverse resonance $2(l+1)$ for the current.

### Transitions between opposite branches

For $a$ on the positive branch and $b$ on the negative branch the gap is $2(h+1+a+b)$. Set $A=f_af_b-yz\,g_ag_b$ and $S=f_ag_b+g_af_b$. Reflect the integral multiplying $P^R$ in the current. The remaining polynomial paired against $P$ with weight $y$ is
$$
 y^h(A-zS)+[y^h(A+yS)]^R .
$$
In both expressions before reflection the coefficient of degree $h+a+b$ is $(1+t_a)(1+t_b)=0$. Hence $l\ge h+a+b$ gives zero by orthogonality. A nonzero opposite-branch current transition lies strictly **above** its Maxwell resonance. Together these rules exclude resonant matrix elements at every radial order.

### Consequence for the angular flow

On a massless free trajectory the same-branch contribution at frequency $2r$ has support only in degrees $j\ge r$. The [lossless angular map](cycle_source.md#from-a-permitted-field-to-the-required-source) fixes the entire source at that frequency from degrees $j<r$. Their intersection contains only zero. In the absence of opposite-branch interference every admissible free matter angular signal is therefore constant. With both signs present, opposite-branch terms within a block first become possible at $2(h+2)$. Below that frequency the same exclusion holds. This is a test on the free contribution when considered alone. It imposes no separate vanishing requirement on the matter and field parts of an interacting source.

## Keeping the free mass

The mass $\mu$ mixes corresponding rows of the two blocks. For each first-block level $E$, its two eigenvalues are now $\pm\sqrt{E^2+\mu^2}$. Each moves by at most $\mu^2/(2(h+3/2))$ from its value at zero mass. Two first-block levels differ by an even integer and sum to an odd integer. A pair whose zero-mass gap coincides with an even Maxwell resonance must therefore use the same block at zero mass. The two current blocks differ only by a sign. Since the relevant first-block matrix element already vanishes, rotating its two mass rows leaves that transition exactly zero. All nonzero current transitions stay at least
$$
 1-\mu^2/(h+3/2)
$$
away from every Maxwell resonance. This gap bound is above $0.99999996$ at winding five in the supplied optical normalization.

For nonzero mass in this range, the shift of the absolute level is strictly decreasing with its unperturbed magnitude. A nonzero gap within a sign shrinks strictly, and a gap between signs grows strictly. Each change is smaller than one. No nonzero massive free gap is integral. Consequently a purely massive free angular signal which is exactly $T$-periodic must be static. Small detuning need not be detectable over a finite history.

## Separate a bounded current contribution from genuine feedback

For either free operator $H_f$, choose the matrix $D_l$ solving
$$
 [H_f,D_l]-\omega_l D_l=M_l .
$$
In the energy basis divide by the gap minus $\omega_l$, taking zero on the transitions excluded at that resonance. The selection rules justify this construction even with the mass restored. Put $\delta=\dot c+iH_f c$ and $Y_l=Z_{{\rm em},l}+i\lambda c^\dagger D_l c$. Differentiation gives the exact interacting identity
$$
 (\partial_t-i\omega_l)Y_l=F_{{\rm env},l}
   +i\lambda(\delta^\dagger D_l c+c^\dagger D_l\delta).
$$
Only $\delta$ perpendicular to the normalized column contributes, since its parallel part is pure phase. Thus the second term has modulus at most $2\lambda\|D_l\|\,\|(1-cc^\dagger)\delta\|$. The [saved phase-independent speed](cycle_beat.md#how-much-can-the-response-change-in-a-flight) is the last factor for the massless comparison. An endpoint change of $Y_l$ tests the combined feedback over a trip. It does not by itself measure irreversible loss.

For the first oscillator the massless correction has **exact norm** $\|D_0\|=1/\sqrt2$. The unpaired row attains it. In a paired block let $e=2k+h+1$, $u=(h+1)/e$, $v=2\sqrt{k(k+h+1)}/e$. With a choice of eigenvector signs,
$$
 \sqrt2D_0=\begin{pmatrix}-u&-v/(e-1)\\v/(e+1)&u\end{pmatrix}.
$$
The reversed block is its negative transpose with the same normalization. The diagonal entries of $\mathbf1-2D_0^T D_0$ are nonnegative and its determinant is $v^2 e^2(e^2v^2-4)/(e^2-1)^2\ge0$. Therefore $|Y_0-Z_{{\rm em},0}|\le\lambda/\sqrt2$, about $0.002239$ in optical units.

The numerical check uses matrices at winding five, radial order ten and angular degree seven. It checks both commutator identities across all 27 transverse modes. Independent tests cover the four saved winding choices and the full instantaneous force at a perturbed state. No trajectory or existing release is regenerated.
