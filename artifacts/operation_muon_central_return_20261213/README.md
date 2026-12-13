# Magnetic response of the central angular channel

13 December 2026. This calculation uses the same incoming-hi fields and spin
pair as [the intrinsic readout](../operation_muon_intrinsic_readout_20261213/README.md).
It concerns the central U(1) part of the constant angular mode. The physical
electromagnetic direction also contains SU(2) components.

**The old finite static wall coefficient and the causal wall-driven column
have opposite signs.** The central bulk coefficient changes from +4.11738949
to -2.01202075 in the two calculations below. Both use the interior
upper-face action convention. The latter calculation resolves only one
channel of a frozen geometry. The moving-slice calculation below does not
freeze the rates or assign the incident field.

## The two radial transitions

With material coordinate rho and L = pi/2, use the action normalization
C = 0.0003208119454588855. Each central angular amplitude b has bulk density

    C/2 [e (b_t - s b')² - r b'² - 4 d b²].
    A = C (r - e s²),  V = 4 C d,  T = C e s,  Z = C sqrt(e r)
    pi = C e b_t - T b',  p = T b_t + A b'
    pi_t - p' + V b = j,  F_interior = -p(L).

Primes denote material radial derivatives. The lower exterior face has the
opposite sign. The coefficient 4 is the square of the coframe curl.
All weights are from the original anchored chart. The central bulk
commutators vanish. The wall Higgs sheet stays in the joint wall action.

The characteristic speeds are -s +/- sqrt(r/e). On this sample the
positive speed is bounded away from zero. The other speed changes sign
at 0.373540130507 and h = 1.190275991064. The script counts crossings by
bounding the second derivative of the trigonometric speed numerator and
using the secant error on each of 4096 intervals. It checks strict
monotonicity in the two crossing intervals. The bound is analytical with
floating evaluation, without directed rounding. This sample differs from
the older November 2 initializer.

Why the full-cap static solve needs care follows directly from the first
crossing. For a source-free regular static solution multiply
`-(A b')' + V b = 0` by b up to that crossing. The endpoint work vanishes
by pole regularity and finite smooth flux at the simple zero. The integral
of `A b'² + V b²` is strictly positive unless b vanishes on that interval.
At a simple analytic zero the regular branch is set by its value, and the
logarithmic branch is singular. A nonzero smooth static unit wall trace
cannot be continued through both crossings in this unforced problem.
The time-dependent equations are regular there.

## A causal column that can be computed

Isolate the derivative with respect to a wall drive alone, on the frozen
geometry, with independent earlier disturbances and bulk forcing held
fixed. The inward characteristic from the wall approaches h asymptotically.
There is no path from this drive to smaller radii in finite frozen time.
Signals arriving from smaller radii are separate source terms.

For a positive real Laplace variable z put `u = exp(z chi) b`, with
`chi' = T/A` and `chi(L)=0`. Then

    (A u')' = (V + z² Z²/A) u
    P = A u'/u,   P' = V + (z² Z² - P²)/A
    P(h+) = z Z(h),   F_interior(L) = -P(L) b(L).

The wall-driven branch has `u ~ (rho-h)^(z Z(h)/A'(h))` and twice that
exponent for b. The other branch carries data from the smaller-radius
side. This is a boundary response for the selected causal column. The
zero-rate limit of its wall value does not give a globally regular
static field across h. In particular the small positive exponents need
not give an unweighted square-integrable radial derivative at h.

Let y solve the z=0 outer-interval problem with y(L)=1 and zero limiting
A y' at h. Write P0 for P(L) in that limit. Comparison in the Riccati
equation gives `0 <= P(z,L)-P0 <= z max Z`. Differentiation at zero gives
`P_z(0,L)=Z(h)y(h)²`. The exact primal and dual inequalities for regular
test functions Y(L)=1 and Q(h)=0 are

    2 Q(L) - integral[Q²/A + Q'²/V] <= P0 <= integral[A Y'² + V Y²].

The difference equals the integral of
`(A Y'-Q)²/A + (V Y-Q')²/V`. Two independent polynomial optimizations give

| Dimension | Numerical lower | Numerical upper |
| --- | ---: | ---: |
| 4 | 2.012020560091 | 2.012021326605 |
| 8 | 2.012020746650 | 2.012020746664 |
| 22 | 2.012020746663 | 2.012020746663 |

These are floating evaluations of variational bounds. At roundoff the
displayed ordering can invert in the last digits. Orders 96, 128 and 192
agree. A separately integrated flux/field system and the Riccati return
agree within 3.4e-12. Changing the starting cut and ODE tolerances changes
the sampled returns by less than 1.3e-11. The zero-rate slope is
0.657470390891. The integrated tangent differs by 2.97e-11 or less,
and the one-sided five-step difference by 1.81e-10 or less. These tests
concern numerical consistency only.

## Moving background and sources

At the actual saved instant h moves at 0.863471135 between characteristic
speeds 0 and 1.653710548. It is not a permanent one-way boundary.
Differentiating the instantaneous frozen functional gives

    dP0/dt = integral[A_t y'² + V_t y²] - h_dot V(h) y(h)²
           = 9.934584565 - 2.201021344 = 7.733563220.

The derivative follows from stationarity and was checked independently
using the stored field rates. It is distinct from the time-dependent
convolution. For a unit wall ramp starting with zero perturbation in the
central channel, the initial flux is Z(L) = 1.599577793. Its initial time
derivative is 1.848822030. With bplus and m the positive speed and the
absolute inward speed at L, the derivative is

    Z_t + bplus (Z_t - m Z') / (bplus + m).

This follows from the outgoing transport of p - Z b_t along bplus. The
independent corner check differentiates both the original momentum
equation and the zero value on the advancing inward front.

For arbitrary regular moving fields a same-slice Green test gives exactly

    F_interior = -P0 b(L) + integral[y (j - pi_t)]
                  - integral[y' T b_t] - y(h) T(h) b_t(h).

All integrals here run from h to L. There is no division by A in the
original time evolution. The last term retains the independent edge work.
The verifier reconstructs the Euler load required by the saved fields
and compares the projection to the pointwise conormal. It never assigns
that required load to a physical quantum current.

| Saved axial contribution | Value |
| --- | ---: |
| Local static part | 0.0002478913313 |
| Required Euler current | 0.0001775127471 |
| Subtracted momentum derivative | 0.0001005719474 |
| Integrated rate work | -0.0000004553923 |
| Edge rate work | -0.0000036948834 |
| Total and direct value | **0.0005218257502** |

The 12 columns for four values, four rates and four accelerations agree
within 1.34e-13 in combined norm. The acceleration terms cancel in the
required net load. The zero acceleration slots in the saved history are
not an imposed physical condition. Refinement changes the column matrix
by 6.67e-13 or less.

A useful check on the original four-profile unit column is that its
strong conormal is +29.12348882, while the finite weak return is
+4.11738949. Sustaining that profile requires a net interior projection
of +31.13550957 in this outer interval. By Cauchy-Schwarz the corresponding
norm of `(j-pi_t)/sqrt(V)` must be at least 23.4696 at zero profile rate.
The two results concern different equations and do not show a physical
instability.

## What the applied field still has to supply

Test the linearized equation on the reference interval with the same y.
For a total derivative delta with the material wall coordinate held fixed,

    Lambda = T delta b_t + delta T b_t + delta A b'
    delta F = -P0 delta b(L) + M
    M = integral[y (delta j - partial_t delta pi - delta V b)]
        - integral[y' Lambda] - y(h) Lambda(h).

Here `delta A(h)=-A'(h) delta h` includes motion of the zero. Adding the
endpoint derivative of the frozen functional again would duplicate it.
The verifier applies this formula to all 100 geometry coordinates and all
three axes using the net load required to move the coefficients at fixed
field. An independent degree-44 radial differentiation gives a combined
residual below 4.7e-14. The edge part alone has norm 0.000256796.

To test visibility, replace just the central bulk block in the 16-variable
held-temporal chart before solving any shared wall variables. If C0
injects the three central components, the resulting test matrix is

    Atest = Aold + (-P0 - 4.11738948804) C0 C0^T.

The unaltered Higgs sheet occurs once. All other bulk sectors still use
their old finite static return. A direct solve, a low-rank update and an
independent transpose solve agree.

| Conditional coordinate gap | Old | Central column replaced |
| --- | ---: | ---: |
| Unit axial central right-hand-side force | 0.30575253 | -0.62793159 |
| Unit held axial central trace | 1.26037886 | 1.26037886 |
| Unit Higgs-aligned right-hand-side force | 0.24617727 | -0.50558024 |

For `Atest w = f - C0 M`, the gap sees `-g^T Atest^{-1} C0 M`, about
**+0.62793159 M_3** with transverse coefficients below 6e-13 in magnitude.
For the volume term in M the dual norm in this chart is 0.83303351
against the vector load divided by sqrt(V). This is a sensitivity,
without a physical bound on that load. If an exterior adds its own
wall operator, it must be combined before recomputing the dual.

The saved background fixes a response kernel and an unperturbed
conormal. It does not supply M under a calibrated held incident field.
That requires its induced current and momentum-rate projection, the rate
and geometry terms above, and the actual matched exterior drive. The
terminal and outgoing maps inspected in SOURCE_LEDGER.json consume such
data. They do not instantiate the present physical overlap. A charged
interacting spin branch, canonical photon matching and the subtracted
transverse vertex remain open. No calibrated scalar or QED term was
added. No physical moment or total uncertainty follows. The earlier
temporal-only t=2^-9 admission and 2e-10 guard are unchanged.

## Reproduction

Use the versions in REPLAY_RECEIPT.json and an inspected global
site-packages directory under the interpreter. From the repository root
supply a fresh destination for the numerical output.

```text
python -I -S artifacts/operation_muon_central_return_20261213/verify_radial_return.py --site-packages SITE --output REPLAY.json
```

The verifier first checks the evidence hashes and uses the existing
coefficient and basis definitions. Compare the output to RESULT.json
in the recorded environment. No prior campaign or history is regenerated.
