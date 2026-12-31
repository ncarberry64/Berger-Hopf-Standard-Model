# Replaying the moving-surface coefficients

The research checkpoint is `92ab8ee2` (same tree as `aafd6d8c`). No archived
forces, coefficients, frequencies, observables or claim flags were regenerated.
This repair concerns the coordinates and precision of the replay. It supplies
no new evidence for self-sustaining encapsulation.

## What the legacy files need

The eigenvectors of a real symmetric sector can change sign between LAPACK
builds. Applying coefficients from an old basis directly to a new basis can
then reverse individual charged components. The timing and deformation
forcing also use this convention. Independent, newly started calculations
continue to choose their own coordinates.

The two supplemental `artifacts/systems/even_frame_{16,24}.npz` files store
signed, one-based pivot indices for each primary and axial sideband column
and the three primary modes with the optical coordinates removed. They
contain no higher-order loads or expected test outputs. The archive reader
checks their SHA-256 digests. It orients every relevant charged basis before
forming vertices or using coefficients. This assumes the original column
ordering and isolated eigenvalues. A pivot check rejects mismatched sizes
or a pivot that has ceased to be near maximal. A sign choice alone cannot
undo a rotation in a degenerate eigenspace.

With the original single-threaded Windows build (Python 3.14.3, NumPy 2.4.6,
SciPy 1.17.1, SkylakeX), set `PYTHONPATH=src;.` and run
`python -B scripts/bhsm_capture_frame.py` twice. This requires exact agreement
with the original frequencies, creates missing frames only and checks existing
frames byte for byte. Ordinary replay needs no CPU override.

## Checks before using a saved mode

The reader recomputes the contour pole and normalized column on the local
machine. It reconstructs optical coordinates by solving the diagonal optical
rows at the archived frequency in the local factorization. For reconstructed
column w and archived frequency z the following checks precede field synthesis.

- The residual H w − z G w must be below 1e-10 in maximum norm. The full column
  must agree with the fresh contour solution within 1e-9 in relative 2-norm.
  The constraint and dipole checks in `triad.start` remain in force.
- On the held-fixed column, compute the complex symmetric Rayleigh correction
  wᵀ(H w − z G w)/(wᵀG w). The difference between the fresh pole shift and this
  correction must be below 1e-13.
- The raw shift has a separate cap. Use the larger of 1e-13 and twice machine
  epsilon times the largest absolute charged diagonal entry times
  ‖w_ch‖²/|wᵀG w|. This is a first-order sensitivity estimate for rounding the
  charged frequencies on two backends, not a rigorous bound on LAPACK error.
  The old absolute-only check failed at order 24 by returning 1.14924e-13.
  The first mode's cap is 1.842e-13 and its unexplained shift is below 3e-15
  on the tested Haswell build. The other five modes retain a 1e-13 cap.

The largest measured residual over these six Haswell columns was 9.76e-12
or less. The largest relative column difference was 3.34e-10 or less. The
following order-16 tests recompute the quintic products. Their original
relative limit remains 5e-13.

| Product | Direct Haswell replay | Signs only | Restored coordinates |
| --- | ---: | ---: | ---: |
| Loads 0 | 8.795e-5 | 1.370e-12 | 4.37e-16 |
| Charge 0 | 4.990e-1 | 7.741e-12 | 7.45e-15 |
| Loads 23 | 5.841e-3 | 6.080e-13 | 2.38e-14 |
| Charge 23 | 6.069e-1 | 2.317e-13 | 5.55e-15 |

## Other reproducibility checks

Five serialized audits pin the original LF-normalized file hashes and require
two byte-identical local replays. Only named floating-point outputs have
numerical allowances, specified beside each test. These include signed zero,
decimal rounding, angular quadrature, orbit integration and differentiated
work. Types, keys and research claims must match exactly. The moving-edge
spline rate is also checked against a separate dense solve with a componentwise
roundoff estimate. Storage and the remaining rates still match exactly.

The restored Ubuntu run at `b0cf568d` exposed two further differences. The
first quarter-contour intensity varied by two binary64 steps. The replay now
checks intensity in units of the last place, radius extrema at the resolution
of the 42 bisections and arc stresses with the small-radius conditioning
included. A changed input radius still fails.

The pressure mean at the fixed width −0.00708605 was 0.002101738 on that run.
The locally measured slope is approximately 79,811 per unit width, giving
an estimated root offset of 2.63e-8. A fixed-coordinate residual below 0.001
is therefore not reproducible across these builds. The test now brackets
the zero within 5e-8 of the archived width, checks the solved width against
that interval and requires residual below 0.001 at the solved zero. It also
repeats the audit with both alternate median-fit intervals. This tests a
nearby pressure balance. It does not establish equality at the old fixed
width or give a law for the environmental pressure.

For a controlled comparison, run the systems test suite with one thread per
numerical library, using each supported OpenBLAS kernel on compatible hardware.
GitHub runs the suite using its native kernel. The checks do not establish
identical replay on every platform or with other numerical package versions.
