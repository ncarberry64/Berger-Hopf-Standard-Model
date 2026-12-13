# Recovering the angular magnetic response from interior sources

13 December 2026. This extends the [central calculation](../operation_muon_central_return_20261213/README.md)
to the twelve homogeneous angular gauge components and the four intrinsic
Higgs components on the same incoming-hi trial. The two internal radii
are stationary characteristic zeros, with no new material sheet at either.

**Result.** Regularity at the two zeros removes the unknown intermediate
field value from the slice calculation. Two weighted source integrals
determine the angular wall variation within this model. The reconstruction
recovers the earlier two trial spin responses and the saved moving field.
A growing solution of a more restricted frozen calculation fails the
energy and Gauss checks below. No physical magnetic moment is assigned.

## 1. The actual spatial operator

Use the earlier material coordinate rho and the pinned values

    a = 0.37354013050745666
    h = 1.1902759910644856
    L = pi/2.

Let X_i be the three four-component angular connections. The angular
variation x has 12 entries in the archived order. D denotes the covariant
radial derivative, with generator G = ad(A_rho). The temporal derivative
D_t includes ad(A_t). Write C for the existing cap normalization and set

    A = C (r-e s²),   T = C e s,   Z = C sqrt(e r)
    B_i = 2 X_i + [X_j,X_k]      (cyclic)
    U = D_t X,   R = D X
    pi = C e (U-s R),   p = T U + A R
    W = C d (B_X^T B_X + sum_i B_i · B_i,XX).

The Hessian includes the second variation of the curvature. The verifier
uses the original curvature functions, all four radial profiles, the
coframe contribution and all components of the saved gauge connection.
No isotropic averaging is used.

The angular Euler equation is `D_t pi - D p + C d B_X^T B = j`. For
temporal and radial potential variations t and r0, use

    delta p = A D x + Lambda
    Lambda = T (D_t x + [t,X]) + A [r0,X] + delta T U + delta A R
    J = delta j - D_t delta pi - [t,pi] + [r0,p]
        - delta(C d) B_X^T B + D Lambda
    Lx = -D(A D x) + W x = J.

J is a **total** effective source on the material slice. It includes
the momentum-rate variation and can itself depend on the unknown fields.
The following elimination is exact for regular solutions. It does not
turn a coupled source into an independently known drive.

## 2. Remove the two unknown traces

On (a,h), integrate the matrix solution Y of LY=0 with Y(a)=I and
limiting A D Y(a)=0. Let Q be its limiting flux at h. On (h,L), integrate
LK=0 backwards with K(L)=0 and A D K(L)=-I. Define
`M = -(A D K(h+))^T`. These are independent test solutions.

At a simple zero the singular test branch grows at most logarithmically.
The limit of the flux exists. This follows directly from the first-order
system for value and flux in log distance. Its limiting generator is
strictly upper triangular with square zero, and the remaining coefficients
are exponentially small. The same reduction at both ends uses
`u=log((rho-a)/(h-rho))` on the middle interval.

Assume x is continuous through the zeros, its spatial flux times log
distance tends to zero, and J has the stated integrals. Smooth material
fields suffice. Any singular source or interface jump requires its own
Green contact. With the invariant internal metric, integration by parts
gives the boundary form `-Y^T A D x + (A D Y)^T x`. Consequently

    Q^T x(h) = integral_a^h Y^T J
    x(L) = M Q^(-T) integral_a^h Y^T J - integral_h^L K^T J.

Q has smallest singular value 0.03758519 and condition number 27.8795
in this numerical application. Replacing the transpose solve by the
untransposed solve gives a 9.43e-8 reconstruction error. Retaining the
independent dual reduces the 48-column error to **4.80e-12**.

For the independent momentum check, let Y0 be regular at h and satisfy
Y0(L)=I. Set P=A D Y0(L). The interior action force variation is

    delta F = -P x(L) + integral_h^L Y0^T J - Lambda(L).

The spatial part is verified on all 48 columns to 1.46e-11. The full
moving force still consumes Lambda(L). The state on the cap below a must
remain compatible with the recovered value at a. The identity is necessary
for all such solutions and is not a proof of full existence.

## 3. What the spin pair sees

Use the saved gap derivative (g_x,g_H) and the one intrinsic KH20 sheet.
For the four scalar rows, collect the rate, geometry and source terms in
f_H so that `K_HH delta H + K_Hx x(L) = f_H`. Let

    l_H = K_HH^(-T) g_H
    g = g_x - K_Hx^T l_H
    l_mid = Q^(-1) M^T g.

The fixed-clock, held-temporal coordinate gap then uses only

    integral_a^h (Y l_mid) · J - integral_h^L (K g) · J + l_H · f_H.

Additional clock, temporal, normal, external-leg and quantum terms stay
separate. The unweighted L2 norm of the volume dual is approximately
1.034503546. The central axial component dominates in these units.
The SU(2) components remain nonzero. A norm without a bound on the actual
source is not an uncertainty estimate.

| Earlier force control | Middle integral | Outer integral | Recovered gap |
| --- | ---: | ---: | ---: |
| Central | -0.6562122160 | 1.3826301895 | 0.7264179735 |
| Higgs-aligned | -0.4197540877 | 0.8844163476 | 0.4646622598 |

For these two controls the specified direct scalar RHS is zero.
The test uses the strong loads required by the archived trial profiles.
It checks the source projection against independent wall evaluations,
without inferring a physical photon from those profiles. The additional
saved time-derivative check includes the varying coframe outside the
four trial columns. It recovers the 12 angular wall rates to 4.0e-12.
The time direction is distinct from an applied magnetic derivative.

## 4. A rejected frozen mode

The spatial reference P has one negative eigenvalue near -1.11035. Its
eigenvector overlaps the Higgs-aligned axial variation by 0.35355.
The held-temporal spatial and scalar system has an independent spin dual
with overlap -0.01434 on this direction. This motivates testing its
rate dependence. The sign by itself is insufficient to diagnose stability.

For this diagnostic alone freeze the coefficients, vary the angular and
Higgs fields with rate z, hold the temporal and radial potentials fixed,
and isolate the wall-driven branch. With V=z I+ad(A_t), the value-to-flux
matrix for the angular differential equation obeys

    P' = W + [P,G] + (Z² V² - P² + T [P,V])/A
    P(h+) = Z(h) V(h).

The time-dependent diagnostic uses the intrinsic sheet
`K_H + z(B_H-B_H^T) - z² M_H` once and subtracts P on its angular
block. It excludes an exterior return and independent sources. The
restricted 16-row determinant crosses zero near z=0.74061361973 in
coordinate units. The left overlap with the aligned drive is 0.29510
and the right spin response is -0.00544408. The held temporal contact is
retained. The bulk Gauss residual reaches 1.19e-7 at the closest sampled
distance of 1e-7, above the original 2e-10 guard.

There is a stronger exclusion for this specific profile. Its axial
central wall amplitude is -0.00431942. The central bulk equation is
decoupled, so this nonzero wall-driven branch behaves at h like

    (rho-h)^nu,    nu = 2 z Z(h) / A'(h) = 0.180696833.

The derivative squared has a divergent integral since 2 nu - 1 < 0.
The ordinary positive local field energy contains this radial derivative
with nonzero weight. Central commutators vanish, and the homogeneous
angular derivative of a radial potential is zero. Thus changing only a
temporal or radial gauge potential cannot repair this fixed central
profile. A different sourced solution, earlier incoming data or actual
moving geometry can change the branch. No physical instability, lifetime
or anomalous magnetic moment is inferred.

## 5. Reproduction and next calculation

The verifier checks the 57-file evidence manifest and the preceding
checkpoint. It compares polynomial orders 4 through 22, quadrature up to
192, coefficient interpolation degrees 64 and 80, two radial starting cuts
and two logarithmic integration depths. Refining the source projection
changes the spin coefficients and source norm by less than 3e-13. These are numerical
comparisons, without interval certification of the full continuum.

From the repository root use the environment in REPLAY_RECEIPT.json
and replace SITE with the inspected global site-packages path.

```text
python -I -S artifacts/operation_muon_coupled_return_20261213/verify_coupled_return.py --site-packages SITE --output REPLAY.json
```

The remaining calculation is to evaluate the two current contractions and
the scalar RHS **per calibrated incident field** on the same formed state.
This requires a consistent applied-source variation of the momentum,
charged and native-relative currents and geometry, with the Gauss and
retarded matching equations. The stored static profiles are checks on
the map. The earlier compact source matrices do not provide this physical
variation. A normalized interacting spin pair and the subtracted soft
transverse vertex remain necessary for physical a_mu and g_mu. No prior
QED or calibrated Higgs term was added. The original guard and t=2^-9
temporal-only admission are unchanged.
