GW019A / MG0414 RESEARCH PROGRESS SNAPSHOT — 4 DECEMBER 2026

Claim class: reviewed calibration and inference-development progress.
This snapshot does not claim a detected BHSM counterpart, a validated BHSM lensing
prediction, or superiority over established lensing models. The manuscript and
historical frozen forecasts are not revised by this packet.

PACKET CONTENTS

PACKET_MANIFEST.json identifies the original relative path, SHA256, bytes and
scientific status of every retained small file. snapshot/ preserves those original
bytes and their dependency layout. Absolute local paths in retained JSON are
historical provenance, not portable replay destinations. EXTERNAL_DATA.json gives
public archive URLs, exact sizes and SHA256 hashes. The associated paper is Stacey,
Lafontaine & McKean (2020), DOI 10.1093/mnras/staa494, arXiv:2002.07186. The official
archive explicitly lists observation DOI 10.48717/f7vn-s471; SOURCE_INDEX.html
preserves that citation and the archive file index.

The 18 original FITS-IDI files (30,815,000,640 bytes), approximately 6 GB of generated
native-channel chunks, large intermediate fit arrays, third-party source archives
and Python runtime packages remain outside Git. Their receipts and reconstruction
inputs are retained. Public files are downloaded only by an explicit replay command.

SIGN CORRECTION AND HISTORICAL RECORD

The importer correctly matches the AIPS/UVFITS data convention. The later sky model
initially used the wrong physical east/north Fourier sign. Correct AIPS sky phase
is +2pi*i*(u*l+v*m+w*(n-1)); instrumental and sky delay/rate terms therefore add in
the native averaging kernel. The source audits and SIGN_CORRECTION_NOTICE.txt
explain the correction. Native V2 arrays and calibration reproduction remain valid.

Files classified as superseded_negative_sky_* in the manifest are retained only
as development history. Their counterpart coefficients, maps, and old physical
inferences are not current results. The frozen conditional predicted positions
remain unchanged; their original forecast file and hash are retained separately.
Older stream manifests contain a conditional
response formula explicitly premised on a negative sky exponent; that historical
metadata is not the physical convention to use. Current response.py and the
SKY_HANDEDNESS_AUDIT supersede that premise without changing the native arrays.

The AIPS general spherical helper agrees with positive w*(n-1). An isolated legacy
SMODEL branch has a different w sign; AIPS_SKY_SIGN_REVIEW and W_SIGN_KERNEL_EFFECT
bound the discrepancy and preserve the source evidence. Source-reference translation
and averaging-centre consistency remain distinct from handedness.

REPLAY

From the repository root, use a Python environment with numpy, scipy, astropy,
requests and matplotlib. The retained environment record identifies tested versions.

  python tools/prepare_gw019a_progress_replay.py
  python tools/prepare_gw019a_progress_replay.py --destination tmp/gw019a_replay

The first command verifies all retained hashes. The second stages only current
code and necessary small inputs into an ignored, writable replay tree. It does not
copy stream completion receipts, which would incorrectly skip regeneration.

Cheap numerical checks that do not need the large radio files:

  python tmp/gw019a_replay/gw019a_finechannel_20261204/injection/response.py
  python tmp/gw019a_replay/gw019a_finechannel_20261204/raw/review_joint_response.py
  python tmp/gw019a_replay/gw019a_finechannel_20261204/extended/check_solver.py

To reconstruct the calibrated native stream, explicitly download the data:

  python tools/prepare_gw019a_progress_replay.py --destination tmp/gw019a_replay --download calibration --download raw
  python tmp/gw019a_replay/gw019a_finechannel_20261204/calibration_import/build_stream.py
  python tmp/gw019a_replay/gw019a_finechannel_20261204/calibration_import/validate_compression_control.py

This needs more than 40 GB free disk space, substantial memory and runtime. The
calibration group includes the archive calibration tables, old SPLIT reference and
small pipeline records; raw means all 18 original IDI files. A failed checksum
leaves its download-part file for inspection and never replaces an existing file.

After reconstruction, create the list safely from the newly completed native
manifest. The helper checks all 18 files, chunk count, presence, size and containment
inside this replay; it does not reuse historical absolute paths:

  python tools/prepare_gw019a_progress_replay.py --destination tmp/gw019a_replay --write-chunks-list

For the following commands, change directory to
tmp/gw019a_replay/gw019a_finechannel_20261204. The primary baseline repeats training
regularization selection (no --lambda-fixed), with the recorded convergence budget:

  python extended/run_baseline.py --chunks-list extended/REPLAY_CHUNKS.json --samples 300000 --prefix REPLAY_POSITIVE --outer 120 --tolerance 1e-8
  python injection/run_recovery.py --data extended/REPLAY_POSITIVE_DATA.npz --baseline extended/REPLAY_POSITIVE_FIT.npz --summary extended/REPLAY_POSITIVE_SUMMARY.json --output injection/replay_positive_recovery --mode full
  python injection/run_hypothesis.py --data extended/REPLAY_POSITIVE_DATA.npz --baseline extended/REPLAY_POSITIVE_FIT.npz --summary extended/REPLAY_POSITIVE_SUMMARY.json --output injection/replay_positive_hypothesis
  python injection/run_hypothesis.py --data extended/REPLAY_POSITIVE_DATA.npz --baseline extended/REPLAY_POSITIVE_FIT.npz --summary extended/REPLAY_POSITIVE_SUMMARY.json --output injection/replay_positive_control120 --control-rotation 120 --observed-only
  python injection/run_hypothesis.py --data extended/REPLAY_POSITIVE_DATA.npz --baseline extended/REPLAY_POSITIVE_FIT.npz --summary extended/REPLAY_POSITIVE_SUMMARY.json --output injection/replay_positive_control240 --control-rotation 240 --observed-only
  python validation/paired_predictive_loss.py --h0-prefix REPLAY_POSITIVE --candidate actual=injection/replay_positive_hypothesis --candidate control120=injection/replay_positive_control120 --candidate control240=injection/replay_positive_control240 --output-prefix REPLAY_POSITIVE_PAIRED_LOSS --role corrected_positive_sky_replay

Keep each output in its distinct replay folder. The recorded 600k sensitivity uses
the same 300k positive flux reference, not a newly fitted q measurement. Full-native
evaluation is distinct from training on all native samples. Repeat held controls
and full-refit injections before interpreting physical counterpart flux. A
self-consistent synthetic test alone cannot establish physical sky orientation or
a real source detection. The strongest H0-only simultaneous injection reached its
iteration cap; use it only as a nonconverged diagnostic, not a recovery measurement.

Primary-source audits can be reread directly from the retained excerpts and hashes.
To rerun their extraction scripts, obtain the pinned Obit commit from
calibration_import/docs/SKY_SOURCE_RECEIPT.json and the verified official AIPS
31DEC25 source archive identified in raw/aips2025_source/RECEIPT.json. Those source
archives are independently licensed upstream and are not bundled in this packet.

PUBLICATION SCOPE

The progress report must distinguish calibration reproduction, synthetic software
controls, known-image reconstruction, measured candidate coefficients and physical
prediction validation. This packet records progress and adverse controls without
promoting a scientific result beyond its evidence. Corrected H1/control results
are retained with their independent paired-loss review. The dated progress report
in docs/research_packets/2026-12-04 records their limited scientific scope.
