# Does a changing magnetic connection help the seed settle?

[Follow the next return](BHSM_GROUNDING.md) · [Two-angle contact](BHSM_SEED_FLOW.md) · [Pressure condition](seed_balance.md) · [Saved data](../artifacts/systems/field_reconnection.json) · [Calculation](../src/bhsm/systems/field_reconnection.py) · [Tests](../tests/test_systems_field_reconnection.py)

Norman P. Carberry suggests that magnetic reconnection may act as **spacetime grounding**. A working interpretation for testing is that the surrounding field changes its connections, giving a disturbance near the seed a path to exchange energy and momentum with the parent while the surface stays connected. The proposed identification with spacetime remains open.

**Two separate tests on all five saved states rule out simple transport by a smooth flow in the retained optical field.** One concerns magnetic flux and the other concerns how neighboring field lines wind around a closed line. Neither test identifies a localized reconnection region, a dissipation mechanism or a stabilizing force.

## Distinguish changing flux from changing lines

The distinction between flux conservation and field-line conservation matters in [magnetic reconnection theory](https://link.springer.com/article/10.1007/s41116-022-00032-9). A time-dependent rescaling of the whole magnetic field can alter the flux while leaving the lines exactly as they were. The [older pressure result](forward_transfer.md#read-the-existing-cuts-with-no-extra-flight) found a change of magnetic flux through moving regions of charge. Here the first test uses an actual closed magnetic line and the second tests the lines independently of field strength.

On the unit optical sphere write the [saved potential](circulation_moving.md) as

$$
 A=H(y)d\phi+H(1-y)d\psi,\qquad H(y)=y p(y).
$$

Use the full potential derivative from the saved coupled equations. The canonical field variable alone misses the response of the parent. The magnetic lines lie in the kernel of $dA$, directed up to scale by

$$
 H'(1-y)\partial_\phi+H'(y)\partial_\psi.
$$

At $y=1/2$, $H'$ is nonzero. Around the diagonal line in increasing angles the loop electromotive force is

$$
 \mathcal V=\oint E=-4\pi\dot H(1/2).
$$

Any single-valued electric potential contributes zero to the integral. If a smooth velocity transported the magnetic two-form exactly, Faraday's law would make the electric one-form corrected by contraction of that velocity with the magnetic two-form closed. Every closed one-form on the three-sphere integrates to zero around this loop, and the velocity correction vanishes on its tangent. The observed nonzero integral rules out such transport. It is in the model's charge-weighted optical units.

## Check the neighboring lines

At $y=1$, $\phi$ runs along the axis and $z_2=\sqrt{1-y}\exp(i\psi)$ is a regular transverse disk coordinate. Follow a nearby line for one positive circuit in $\phi$. Its disk coordinate is multiplied by $\exp[2\pi i H'(y)/H'(1-y)]$. The linear return at the origin is a rotation with turns $\tau=H'(1)/H'(0)$. Its trace and rate are

$$
 C=2\cos(2\pi\tau),\qquad
 \dot C=-4\pi\sin(2\pi\tau)\,
 \frac{\dot H'(1)-\tau\dot H'(0)}{H'(0)} .
$$

The inverse return has the same trace. Here $H'(0)\ne0$ and $C\ne2$, so the axis is an isolated transverse fixed point with unique local continuation. Smooth transport of the field lines as unparameterized curves would conjugate their local return maps, preserving the trace at this point. The axis persists in the angularly invariant solution, yet its trace changes. This excludes even smooth transport of the line pattern alone. It does not require cutting the underlying spatial manifold. All the displayed magnetic lines remain on tori or axes in this model. A changing return trace by itself cannot show which two physical regions exchanged connections.

| Trip 1431, original arm | Value |
|---|---:|
| Loop electromotive force | −0.02471742 |
| Transverse turns per positive circuit | −2.15141 |
| Return trace | +1.16116 |
| Instantaneous trace derivative | −352.65711 |

The trace is bounded between −2 and 2. Its derivative is instantaneous in optical time and must not be extrapolated over a whole trip. Across the five cases the derivative lies between −352.72 and −352.60. Evaluating just the first 14, 18, 22 and 26 of 27 coefficients preserves the sign. That is a sensitivity check on the same data, with no new solution at a different resolution. The tests also integrate an independent polynomial derivative and check a field rescaling that passes the line transport test while failing the flux test.

## What grounding would have to accomplish

In plasma physics reconnection can convert magnetic energy into particle motion, as studied by [NASA's MMS mission](https://science.nasa.gov/science-research/heliophysics/mms-mission-turns-10/). A separate theoretical construction by [Comisso and Asenjo](https://journals.aps.org/prd/abstract/10.1103/lmqy-pf9k) defines reconnection of gravitational field sheets in a tetrad formulation. Neither establishes that magnetic and gravitational reconnection are the same process or that an electron forms this way.

The present field observables still have both angular symmetries. Their unperturbed stress has no first angular force on the central tube. The [timing test](seed_balance.md#minimum-incoming-preparation-and-an-alternative-force-test) needs the pressure response to the actual distortion, including any change of arriving rays. Compare two neighboring perturbed histories. Track the field connections, energy and angular momentum leaving the local region and arriving in the parent. Require the same transfer to reduce the growing distortion in both angles without removing the localized charge. A nonzero voltage alone cannot answer that test.

From checkpoint `0c157ab2` run `python scripts/bhsm_field_reconnection.py --check` and `python -m pytest -q tests/test_systems_field_reconnection.py`. The [driver](../scripts/bhsm_field_reconnection.py) reads the two saved files by hash and advances no histories.
