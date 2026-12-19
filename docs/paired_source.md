# From a common occupation change to the two sources and back

[State study](BHSM_STATE.md) · [Source calculation](../src/bhsm/systems/paired_source.py) · [Independent checks](../tests/test_systems_paired_source.py)

## A matched subtraction

On a regular round slice, retain one charged family and one polarized spatial Killing spinor in the positive $n=0$ sector. The two chiral components have the same electric charge. Write $\sigma=(X,Y,Z)$ for their Pauli matrices and $b=(x,y,z)$ for the expectation of these matrices. Choose two occupation matrices

$$
P_+=(1+b\cdot\sigma)/2,\qquad P_-=(1-b\cdot\sigma)/2,\qquad |b|=1.
$$

Use $P_-$ as the reference occupation on this **same** spinor. The relative occupation $P_+-P_-=b\cdot\sigma$ is traceless. On an initially diagonal slice this is the change for one particle and one hole relative to that occupation. In the repository convention $C=\langle\psi\psi^\dagger\rangle$ the change of covariance has the opposite sign. The charge-conjugate copy implements the CAR relation and must be counted only once in complex Dirac variables.

Such a comparison is admissible in the free mode problem. On a smooth development with a compatible Hadamard covariance one can compress that covariance to the orthogonal complement of the finite smooth mode block and its conjugate, keep this compression common, and insert either block with its required conjugate. The compression and both direct sums preserve positivity and the self-dual relation. The change from the starting covariance is smoothing because only smooth modes and their images under the Cauchy covariance enter. A pure full complement is not required. See the [state class](../theory/ae31_c2_fermion_hadamard_state_class.md) and [fixed-history freedom](../theory/ae31_c2_fixed_history_state_nonuniqueness.md). The printed step functions used for numerical evolution do not prove smooth spacetime regularity.

This construction fixes a particular **relative** source. It selects neither a preferred vacuum nor the physical parent of a charged particle. Both preparations have the same net charge. If the common sector itself requires compensation, that remains a constraint on the full state. The cancellation below concerns the difference.

## A common source on the closed slice

Let $V=2\pi^2R^3$, $p=3/(2R)$, $q=-1$, and let $K$ be the unit Killing field of the spatial spinor. Use structural charge units and the local orthonormal frame. The [current calculation](slice_current.md) and [metric variation](slice_stress.md) give the following differences.

| Quantity | Relative source |
|---|---|
| Charge density and momentum density | $\Delta J^0=0$, $\Delta T^{0i}=0$ |
| Spatial current | $V\Delta\mathbf J=jK$, $j=2qz$ |
| Energy | $V\Delta T^{00}=E=2(mx+pz)$ |
| Spatial stress | $V\Delta T^{ij}=(\Pi/3)\delta^{ij}$, $\Pi=2pz$ |
| Scalar source conjugate to mass | $S=2x$ |

The cancellation occurs because both the charge and Killing momentum of a single mode are proportional to the trace of its occupation. The current and pressure instead involve $Z$. Reversing the spinor for the removed occupation would change this conclusion. Averaging over opposite spin directions can cancel the transverse current. The coexact field obeys $\operatorname{curl}K=2K/R$, so the above current has zero spatial divergence even as its coefficient changes. The three diagonal pressures agree. A homogeneous change of pressure has no spatial gradient.

The common state forces

$$
q\Pi=p j,\qquad E-\Pi=m S,\qquad
q\delta\Pi=p\delta j+j\delta p.
$$

For $H=\dot R/R$, $\dot p=-Hp$. From $\dot b=2(m,0,p)\times b$ one obtains

$$
 \dot E+H\Pi=\dot m S,\qquad
 \dot\Pi+H\Pi=(p/q)\dot j,\qquad
 \dot j=4qm y .
$$

The first identity is exactly the homogeneous energy balance for this Dirac difference. If the mass moves through $m=g v$, the companion scalar must carry $-g\dot v S$ or the remaining environment must account for that work. With a fixed background the response to the scalar equation still need not vanish. The [scalar check](slice_stress.md) treats both tests. No metric equation, electromagnetic self-field, or full interacting constraint solution follows from these matter identities.

## Recover the particle response

Use common proper time. A dot means evolution along one history, while $\delta$ labels a change between histories. For a resolved source at nonzero $j$ form

$$
p=\frac{q\Pi}{j},\qquad R=\frac{3}{2p},\qquad
z=\frac{j}{2q},\qquad A=\frac{E-\Pi}{2}=mx,\qquad B=\frac{\dot j}{4q}=my .
$$

If $|z|<1$ the positive mass and both remaining components follow from purity,

$$
m^2=\frac{A^2+B^2}{1-z^2},\qquad x=A/m,\quad y=B/m.
$$

Differentiate the same equations without holding $p$ or the charge normalization implicit. At fixed $q$,

$$
\delta p=\frac{q\delta\Pi-p\delta j}{j},\qquad
\delta(m^2)=2\,\frac{A\delta A+B\delta B+m^2z\delta z}{1-z^2}.
$$

This recovers both $\delta\log R$ and $\delta\log m$ from the same eight inputs, namely the four coefficients and their variations. The absolute scale of the supplied energies and the clock must already be known. The conditioning worsens as $j$ approaches zero or $|z|$ approaches one. In particular a small mass at fixed $p$ can require precision beyond rounded output tables. The code checks the inverse before printing its numerical summaries. It rejects singular inputs for this particular joint inverse. Other derivatives can sometimes help at a singular point.

**Phase check.** At $p=3$ two pure examples with $m=5$ and $25/4$ have identical $(E,\Pi,j)=(54/5,24/5,-8/5)$. Their current slopes are $0$ and $-9$. These distinguish the two masses. With known mass, the same slope directly reads the otherwise hidden $Y$ component. This is the imaginary coherence of the occupation in a fixed Pauli frame. It need not equal an unmeasured perturbation of the operator in the [earlier signed-mode test](signed_modes.md).

## Test the purity assumption

For complementary mixed occupations $|b|\le1$, the pure formula can underestimate the mass. With an independently known $h=\dot m/m$, the current curvature offers a second inverse,

$$
\ddot j=h\dot j+4pq(E-\Pi)-4m^2j,\qquad
m^2=\frac{4pq(E-\Pi)+h\dot j-\ddot j}{4j}.
$$

Use $A,B,z$ above to recover $|b|^2$ and check positivity. In the dimensionless control with $m=10$, $p=3$, $b=(3/10,0,2/5)$ and $h=0$, the pure formula would give $m^2=75/7$. Including $\ddot j=248$ returns $m^2=100$ and $|b|^2=1/4$. An unknown mass rate can reintroduce ambiguity. Where $E-\Pi\ne0$, an independent time series of energy and expansion can test $h=(\dot E+H\Pi)/(E-\Pi)$ if the stated work identity is complete.

These inverses concern one specified spatial harmonic and one family. Extra unresolved modes, spin mixtures in different directions, uncontrolled boundary work and an uncalibrated photon change the problem. No measured current or gravitational field was used.
