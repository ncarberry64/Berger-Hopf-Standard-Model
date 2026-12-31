# Can a change of directions alone separate the charge and its contact?

[Overview](BHSM_EVOLVING_FLOW.md) · [Stationary state](equilibrium_junction.md) · [Bend equations](equilibrium_response.md) · [Calculation](../src/bhsm/systems/formation_release.py) · [Tests](../tests/test_systems_formation_release.py)

**Yes, in the two tested reflecting populations at setting 4.** Begin with zero change in energy, momentum and stress at every location. Leave the excitation, contact, geometry and their initial motion unchanged. A small change in how the paths are distributed over directions excites the previously found growing bend in each population. The effect persists when the change vanishes near the surface to second order.

The [equilibrium calculation](equilibrium_response.md#separate-a-real-bend-from-a-coordinate-change) established that there are growing motions with separated charge and contact. Here the question is whether an independent disturbance can **start** those motions without preloading a bend, a field or an initial velocity. The calculation uses the saved charged state, intensities, equilibrium shapes, complex exponents and mode coefficients. No new choice of incoming directions is made by optimizing against a growing mode.

## Two initial conditions

Take the [earlier formation disturbance](formation_gravity.md#two-frequencies-and-a-release-with-no-initial-field-change). Let $p,v$ be a position on the unit three-sphere and a unit tangent direction. Their first complex coordinates are $a,b$ and $y=|a|^2$. Set $H(p)=\operatorname{Re}a(3y-2)$ and use $D$ for translation along the great circle $p\cos t+v\sin t$. The original change in gravitationally weighted brightness is

$$
 f_0=-30DH_1+\tfrac{10}{3}DH_3=-5DH(p,v)-25H(v),
$$

where the subscripts denote the absolute orbital frequencies. The measured positive azimuthal coefficient is half the complex polynomial, so that adding its complex conjugate restores the real perturbation. The same $f_0$ is added with a small signed amplitude $\epsilon$ on **both** sides, even though the resting populations differ. The bound $|f_0|\le90$ follows from $|DH|\le8$ and $|H(v)|\le2$. For $90|\epsilon|$ below the saved lower intensity bound the launch preserves positivity.

The first and third orbital contributions to the initial momentum have weights $1:9$. They cancel in $f_0$. Oddness in $v$ removes its energy and stress. This leaves a third directional moment at each point. In particular the initial perturbations of the gravitational energy and momentum constraints vanish with the metric and extrinsic curvature perturbations.

The inherited disturbance is smooth in the bulk. Its one-sided incident and outgoing values can disagree under reflection at the contact at $t=0$. We use it as weak initial data and impose reflection from the first encounter onward. A second launch tests the effect of that initial mismatch. Multiply $f_0$ by $(2y-1)^2$, the squared normalized volume difference across the central cut. This simple comparison weight preserves all zero moments, the original sign away from the cut and the values at the axes. Both the change and its first derivative vanish at the contact. This launch is compatible with a stationary reflector from the start. The weight is a test choice with no inferred physical strength. The two inputs have different norms.

## Follow the incoming flow, including all earlier reflections

Use a Laplace variable $z$ with positive real part. The transformed path equation has the initial data as an additive source. The part induced by subsequent charge, clock and surface motion is already in the [archived response matrix](equilibrium_response.md#return-the-same-paths-that-held-up-the-resting-state) $M(z)$. For either initial change $f$, compute its independent contribution $b(z)$ to the pressure and lapse equations.

On a complete reference orbit let $H_k$ be the vector of coefficients of the unit angular test harmonics and $f_k$ the coefficients of the chosen launch, with Fourier convention $e^{ikt}$. The volume response before reflection is

$$
 b_h^{\rm free}=\sum_k\left\langle
        \overline{H_k} f_k/(z+ik)\right\rangle .
$$

Use the uniform average over the two conserved optical ratios $X+Y,X-Y$ as in the [passing calculation](selection_joint.md#let-the-rays-respond-rather-than-reassigning-their-weights). This includes paths missing the surface. The frequencies of $f_0$ stop at three. The quadratic window adds at most four since $y$ has frequencies zero and two. Sixteen equally spaced time samples resolve both finite series.

For a direction leaving the contact into side $e=\pm1$ define

$$
 L_e=\sum_k f_{e,k}/(z+ik),\qquad R_e=\sum_k H_{e,k}/(z+ik),
 \qquad r_e=e^{-zT_e-i\theta_e}.
$$

These are backward free integrals and a return multiplier from the existing flight time and azimuthal advance. The incoming and outgoing free histories differ by $L_{-e}-L_e$. Summing earlier reflections gives the extra outgoing intensity $B_e=(L_{-e}-L_e)/(1-r_e)$. The free pressure cancels because the launch is common to both sides. For absolute normal speed $\nu$ and angular measure $d\sigma=d\Omega/(4\pi)$ on a hemisphere, the remaining contributions are

$$
 b_q=\sum_e\int_+ e\nu^2(1+r_e)B_e\,d\sigma,\qquad
 b_h=b_h^{\rm free}+\sum_e\int_+\nu(R_{-e}-r_eR_e)B_e\,d\sigma .
$$

The other rows are zero. The pressure check evaluates the launch along the last incident leg by direct time integration and includes every repeat. It does not require Fourier interpolation of the launch.

## Test the actual excitation of a growing mode

The transformed geometric response obeys $M(z)\widehat U=-b(z)$. Start to the right of the growing singularities and continue the matrix response to the stored simple zero $z_*$. Use its saved vector $v_*$ with contact component one, in the frame with zero scale dipole. The matrix is symmetric under ordinary transpose. Thus the coefficient of $\exp(z_*t)$ in the contact displacement is

$$
 A_q=-\frac{v_*^T b(z_*)}{v_*^T M'(z_*)v_*},\qquad A_d=A_q\,d_* ,
$$

where $d_*$ is the [charge zero minus contact displacement](equilibrium_response.md#separate-a-real-bend-from-a-coordinate-change) including the time-slice convention. $A_d$ is the residue for the relative motion. The full initial separation is zero. Other terms in the inverse transform cancel this contribution at the initial time. This calculation isolates a growing contribution and gives no finite-amplitude trajectory.

| Population | Growth per optical time | Inherited $\lvert A_d\rvert$ | Smooth contact $\lvert A_d\rvert$ | Smooth contact $A_q$ |
|---:|---:|---:|---:|:---|
| 3 | 0.16021 | 0.173371 | 0.065322 | $-0.006465-0.048659i$ |
| 4 | 0.13136 | 0.161352 | 0.059707 | $-0.019570-0.038101i$ |

Values are positive Fourier coefficients per unit $\epsilon$ in optical coordinates. The real response includes the conjugate. Reversing the launch or changing its longitude changes the phase while leaving the magnitude unchanged. Both launches couple to the growing bend. Neither magnitude is a fraction of the electron energy or a measured displacement.

The test verifies both null equations at the saved mode, invertibility of the remaining block after the scale dipole and contact are removed, and a nonzero derivative. The source annihilates the residual coordinate direction, $b_q+(1+z^2)b_{h,1}=0$, to within $10^{-12}$. The density and pressure must both be included for this identity. The response obtained by solving at $z_*\pm10^{-5}$, multiplying by the signed offset and averaging, agrees with the derivative formula for $A_q$ within $10^{-8}$. All rows including the omitted coordinate equation are checked. At fixed profile count the change in either separation magnitude under the saved matter and angular refinement is below $10^{-6}$. Increasing the higher scale profiles from four to six changes the magnitudes by less than 0.001.

This is a first-order test of a forming disturbance on an already occupied parent with a responding spatial scale and clock. In this linearization the separate uniform expansion mode cannot mix with a first angular mode. A nonlinear evolution or a finite, time-dependent background could couple them. The independent gravitational shift, transverse stress and tensor equations have yet to be checked through the motion. The test cannot establish which reflected population forms, determine local bending at setting 16 or infer physical electron instability.
