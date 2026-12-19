'use client';

import { useState } from 'react';
import { ArrowRight } from 'lucide-react';
import {
  bareRatios,
  neutralModes,
  scaleCases,
  shape,
} from '../lib/museum-findings';
import { SCIENCE } from './exhibits';

const findings = [
  [
    '05 · Matter',
    'bare-ratios',
    'Six ratios from one geometric rule',
    'Compare the charged leptons and quarks with the archived BHSM values.',
  ],
  [
    '04 · Forces',
    'scale-translation',
    'Two ways to set the same scale',
    'Try three sample inputs in the electroweak and universal equations.',
  ],
  [
    '11 · Comparisons',
    'neutral-phase',
    'What changes a neutrino’s flavor?',
    'Turn all three phases together and watch the differences between them.',
  ],
  [
    '06 · Magnetism',
    'muon-response',
    'The muon beyond the tree approximation',
    'See which part of the magnetic response Operation Muon has calculated.',
  ],
] as const;

export function ResearchFindings() {
  return (
    <section
      id="latest-findings"
      aria-labelledby="findings-title"
      className="findings-index"
    >
      <p className="eyebrow">BHSM research update · 15 December 2026</p>
      <h3 id="findings-title">Four calculations to explore</h3>
      <p>
        These checks test how parts of BHSM fit together. Each exhibit shows
        what remains before the result can be tested against a measurement.
      </p>
      {findings.map(([exhibit, id, title, detail]) => (
        <a key={id} href={'#' + id}>
          <small>{exhibit}</small>
          <span>
            <strong>{title}</strong>
            {detail}
          </span>
          <ArrowRight aria-hidden="true" size={19} />
        </a>
      ))}
    </section>
  );
}

export function FamilyRatios() {
  const [index, choose] = useState(0);
  const active = bareRatios[index];
  return (
    <section
      className="finding"
      id="bare-ratios"
      aria-labelledby="ratios-title"
    >
      <p className="eyebrow">Family hierarchy · internal consistency</p>
      <h4 id="ratios-title">Six ratios from one geometric rule</h4>
      <p>
        Compare each lighter particle with the heaviest member of its group. The
        same rule gives all six <strong>bare ratios</strong>, the geometric
        weights before interactions modify them.
      </p>
      <div className="finding-split ratio-study">
        <div>
          <div className="ratio-axis" aria-hidden="true">
            <span>Particle pair</span>
            <span>
              10⁻⁵ <span>10⁻³</span> 10⁻¹
            </span>
            <span>Bare ratio</span>
          </div>
          {bareRatios.map(({ label, key, ratio, display }, i) => (
            <button
              type="button"
              key={key}
              aria-pressed={i === index}
              onClick={() => choose(i)}
            >
              <span>{label}</span>
              <span className="ratio-track" aria-hidden="true">
                <i
                  style={{ left: ((Math.log10(ratio) + 5) / 4) * 100 + '%' }}
                />
              </span>
              <span>{display}</span>
            </button>
          ))}
          <p className="finding-note">
            Select a pair. Each step on the logarithmic scale is a factor of
            ten.
          </p>
        </div>
        <div className="finding-calc" aria-live="polite">
          <small>Selected pair</small>
          <strong>{active.label}</strong>
          <span>
            Mode (k, j) = ({active.k}, {active.j})
          </span>
          <span>Geometric cost λ ≈ {active.lambda.toFixed(6)}</span>
          <div className="finding-formula">
            r = e<sup>−λ / (4π)</sup>
          </div>
          <strong>≈ {active.display}</strong>
        </div>
      </div>
      <p>
        Before rounding, every reconstruction agrees with the BHSM archive to
        better than 10<sup>−14</sup> relative error. For the assigned modes,
        −ln(r) / λ has the same value for all six pairs. Comparing five pairs
        with the first gives{' '}
        <strong>five independent consistency checks</strong>.
      </p>
      <details>
        <summary>How the geometry sets the cost</summary>
        <p>
          The archived shape is s = {shape}. Each pair uses the lighter
          particle’s mode (k, j). The heavy member has mode (0, 0) and unit
          weight.
        </p>
        <div className="finding-formula">λ = k(k + 2) + (s² − 1)(k − 2j)²</div>
        <p>
          The shape and assignments are historical inputs. The agreement
          measures reconstruction accuracy, independent of any comparison with
          experimental masses.
        </p>
      </details>
      <p className="finding-open">
        <b>Open question</b> How do interactions turn the geometric weights into
        observable masses? The historical step of halving charm / top requires a
        separate mechanism.
      </p>
      <div className="finding-links">
        <a href={SCIENCE + '/theory/bhsm_prediction_ledger.json'}>
          Archived ratios ↗
        </a>
        <a href={SCIENCE + '/docs/systems_mass.md'}>Shape and modes ↗</a>
        <a href={SCIENCE + '/theory/virtual_dressing_theorem_report.md'}>
          Charm correction ↗
        </a>
        <a href="#latest-findings">All four findings →</a>
      </div>
    </section>
  );
}

export function ScaleTranslation() {
  const [index, choose] = useState(0);
  const { vHat, gf, cF, electroweak, universal } = scaleCases[index];
  return (
    <section
      className="finding"
      id="scale-translation"
      aria-labelledby="scale-check-title"
    >
      <p className="eyebrow">Electroweak calibration · algebraic check</p>
      <h4 id="scale-check-title">Two ways to set the same scale</h4>
      <p>
        How does a dimensionless calculation acquire units? Both BHSM equations
        use the Fermi constant G<sub>F</sub> as a common reference. With the
        same tree-level convention, they give the same mass scale Λ.
      </p>
      <fieldset className="scale-example" aria-label="Synthetic scale inputs">
        {scaleCases.map((row, i) => (
          <button
            key={row.vHat}
            type="button"
            aria-pressed={i === index}
            onClick={() => choose(i)}
          >
            Example {i + 1}
          </button>
        ))}
      </fieldset>
      <div aria-live="polite">
        <p className="finding-note">
          Synthetic inputs in consistent units · v̂ = {vHat} · G<sub>F</sub> ={' '}
          {gf}
        </p>
        <div className="finding-split scale-calc">
          <div className="finding-calc">
            <small>Electroweak equation</small>
            <div className="finding-formula">
              v = 1 / √(√2 G<sub>F</sub>)
            </div>
            <span>v̂ is the dimensionless value of v</span>
            <strong>Λ = v / v̂ ≈ {electroweak.toFixed(8)}</strong>
          </div>
          <div className="finding-calc">
            <small>Universal equation</small>
            <div className="finding-formula">
              G<sub>F</sub> = c<sub>F</sub> / Λ²
            </div>
            <span>
              c<sub>F</sub> = 1 / (√2 v̂²) ≈ {cF.toFixed(6)}
            </span>
            <strong>
              Λ = √(c<sub>F</sub> / G<sub>F</sub>) ≈ {universal.toFixed(8)}
            </strong>
          </div>
        </div>
      </div>
      <p>
        The two implementations agree to numerical precision for all three
        examples. Both use the same input, so this checks the translation
        between them.
      </p>
      <p className="finding-open">
        <b>Open question</b> Can the current BHSM action determine the
        coefficient c<sub>F</sub> and establish how it matches the physical
        interaction?
      </p>
      <div className="finding-links">
        <a
          href={
            SCIENCE +
            '/src/bhsm/interface/master_action/observable_transport.py#L53-L64'
          }
        >
          Electroweak calculation ↗
        </a>
        <a href={SCIENCE + '/src/bhsm/interface/universal_gf_scale.py#L33-L40'}>
          Universal equation ↗
        </a>
        <a href="#latest-findings">All four findings →</a>
      </div>
    </section>
  );
}

const colors = ['#71e5eb', '#ffbc77', '#cab0ff'];

export function NeutralPhase() {
  const [phase, turn] = useState(0);
  const modes = neutralModes(phase);
  return (
    <section
      className="finding"
      id="neutral-phase"
      aria-labelledby="neutral-title"
    >
      <p className="eyebrow">Neutrino propagation · coordinate check</p>
      <h4 id="neutral-title">What changes a neutrino’s flavor?</h4>
      <p>
        BHSM’s old and new labels describe the same three neutral modes. The
        coordinate change is exact. In the older notation, q = k − 2j. Here q is
        a mode label distinct from electric charge.
      </p>
      <div className="finding-split phase-study">
        <svg viewBox="-110 -110 220 220" aria-hidden="true">
          <circle r="86" stroke="#4c607b" fill="none" />
          <circle
            r="80"
            stroke="#6b7a91"
            strokeWidth="5"
            strokeDasharray="1 9.472"
            fill="none"
          />
          <path d="M-71 0H71 M0 -71V71" stroke="#30405a" />
          {modes.map(({ degrees }, i) => (
            <g
              key={i}
              transform={'rotate(' + (degrees - 90) + ')'}
              fill={colors[i]}
            >
              <path d="M0 -1.4H61V-5L73 0 61 5V1.4H0Z" />
              <text
                x="96"
                y="4"
                fontSize="12"
                fontWeight="600"
                textAnchor="middle"
                transform={'rotate(' + (90 - degrees) + ' 96 0)'}
              >
                {i + 1}
              </text>
            </g>
          ))}
          <circle r="4" fill="white" />
        </svg>
        <div>
          <div className="phase-labels">
            <span>Mode</span>
            <span>Current (k, j)</span>
            <span>Earlier (q, j)</span>
          </div>
          {modes.map(({ k, j, q }, i) => (
            <div key={k + '-' + j} className="phase-labels">
              <strong style={{ color: colors[i] }}>{i + 1}</strong>
              <span>
                ({k}, {j})
              </span>
              <span>
                ({q}, {j})
              </span>
            </div>
          ))}
          <label htmlFor="phase-turn">
            Shared phase <output htmlFor="phase-turn">{phase}°</output>
          </label>
          <input
            id="phase-turn"
            type="range"
            value={phase}
            onChange={(event) => turn(Number(event.target.value))}
            min="0"
            max="360"
            step="5"
            aria-valuetext={phase + ' degrees'}
          />
          <p className="finding-note">
            Gaps from mode 1 · {modes[1].degrees - modes[0].degrees}° and{' '}
            {modes[2].degrees - modes[0].degrees}°
          </p>
        </div>
      </div>
      <p>
        Move the slider. All three arrows rotate together, keeping the same
        angles between them. A shared environmental phase leaves flavor
        probabilities unchanged, so it cannot drive oscillations. The angles
        here are illustrative.
      </p>
      <p className="finding-open">
        <b>Open question</b> How does each mode respond differently to the
        environment? BHSM still needs two relative phases and a rule connecting
        the flavor at production to the three traveling modes.
      </p>
      <div className="finding-links">
        <a
          href={
            SCIENCE + '/theory/ae31_c2_neutral_seed_identification_bridge.md'
          }
        >
          Mode coordinates ↗
        </a>
        <a
          href={
            SCIENCE + '/theory/ae31_c2_capture_neutrino_propagation_gate.md'
          }
        >
          Propagation and flavor ↗
        </a>
        <a href="#latest-findings">All four findings →</a>
      </div>
    </section>
  );
}
