'use client';

import { useState } from 'react';
import { ExhibitReview } from './exhibit-review';
import { SCIENCE } from './exhibits';

const documents = './research/';

const tests = [
  {
    name: 'Extra modes',
    title: 'Could an extra particle mode be too light?',
    claim:
      'BHSM proposes a lower limit for modes outside the protected particle sector. Compare one extra mode with that limit.',
    unit: 'Mode value ÷ limit',
    rule: 'A ratio below 1 violates the bound.',
    against:
      'One verified mode below the limit in the full spectrum would overturn this bound.',
    within:
      'This mode meets the limit. Another mode could still fall below it.',
    evidence:
      'Calculations with a finite set of modes clear the bound. The full spectrum remains open.',
    detail:
      'The ratio uses an eigenvalue of the full stability operator H_T on the unprotected sector, divided by the proposed lower bound (4π²v)². Here v is the electroweak scale. The dial assumes an exact value. Uncertainty spanning the limit would leave the test unresolved.',
    source: SCIENCE + '/theory/proof_gap_report.md',
    sourceTitle: 'Finite spectrum and proof gaps',
    related: '#science-predictions',
    visit: 'Explore matter',
  },
  {
    name: 'Shared state',
    title: 'Can two numbers describe every sightline?',
    claim:
      'One version of BHSM cosmology uses the same pair of numbers to explain a pattern across the sky. The test measures what that pair leaves unexplained.',
    unit: 'Gate A · p-value',
    rule: 'Reject this two-component model if p < 0.01.',
    against:
      'The mismatch would be too large for this shared state under the agreed test.',
    within:
      'The mismatch falls short of rejection. Other models could also fit.',
    evidence:
      'The decision rule is fixed. Researchers still need a separate survey sample and a calibrated error model.',
    detail:
      'Gate A needs more than two independent measurements with a fixed response of rank two. For N measurements with Gaussian errors, known positive-definite covariance and no fitted nuisance terms, the minimum weighted sum of squared residuals follows a chi-square law with N − 2 degrees of freedom. Other designs need their own calibration.',
    source: documents + 'cosmology-test-prerequisites.md',
    sourceTitle: 'Survey prerequisites',
    related: '#other-work',
    visit: 'Explore the sky tests',
  },
  {
    name: 'One signal',
    title: 'Can a single signal explain the fluctuations?',
    claim:
      'In the simplest version, one common random signal makes measurements vary together. A second independent pattern would challenge that explanation.',
    unit: 'Gate B · p-value',
    rule: 'Reject this one-signal model if p < 0.01.',
    against:
      'The second pattern would be too strong for this single signal after accounting for noise.',
    within:
      'The second pattern falls short of rejection. A weak second signal could still be present.',
    evidence:
      'A simulation tests the method. Researchers still need to establish how a real survey’s selection and noise affect the result.',
    detail:
      'One globally coherent random amplitude allows a covariance of rank at most one. Gate B tests the second-largest signed eigenvalue after subtracting standard contributions and noise, with units fixed in advance. A single local source can generate several patterns along a path. Global coherence is an extra assumption.',
    source: documents + 'cosmology-two-gate-protocol.json',
    sourceTitle: 'Two-test protocol',
    related: '#other-work',
    visit: 'Explore the sky tests',
  },
] as const;

// Whole steps keep a result exactly on the strict threshold unambiguous.
// A step changes the mode ratio by 0.01 or a hypothetical p-value by 0.0005.
const extent = 18;
function readout(index: number, step: number) {
  return index === 0
    ? ((100 + step) / 100).toFixed(2)
    : ((100 + step * 5) / 10000).toFixed(4);
}

// The film uses the exhibit clock. It dwells exactly at each boundary so
// pause and seek give the same decision as the interactive slider.
function demonstration(time: number) {
  const seconds = Math.min(36, Math.max(0, time));
  const index = Math.min(2, Math.floor(seconds / 12));
  const t = seconds - index * 12;
  const sweep = (start: number) =>
    0.5 - 0.5 * Math.cos(Math.PI * Math.min(1, Math.max(0, (t - start) / 2.5)));
  return { index, step: Math.round(12 * (1 - sweep(2.5) - sweep(6))) };
}

function Dial({ index, step }: { index: number; step: number }) {
  return (
    <svg className="challenge-dial" viewBox="0 0 320 202" aria-hidden="true">
      <g fill="none" strokeWidth="6">
        <path d="M30 164 A130 130 0 0 1 160 34" stroke="#ff907e" />
        <path d="M160 34 A130 130 0 0 1 290 164" stroke="#71e5eb" />
        <path
          d="M20 164 A140 140 0 0 1 300 164"
          stroke="#343f58"
          strokeWidth="1"
        />
      </g>
      <g stroke="#aec5dc" transform="translate(160 164)">
        {Array.from({ length: 37 }, (_, i) => (
          <path
            key={i}
            transform={`rotate(${5 * (i - extent)})`}
            d={i % 3 === 0 ? 'M0 -121 v11' : 'M0 -121 v5'}
            strokeWidth={i % 3 === 0 ? 1.6 : 0.8}
          />
        ))}
      </g>
      <path d="M154 23 h12 l-6 8 Z" fill="#ffcd81" />
      <g transform={`rotate(${5 * step} 160 164)`} fill="currentColor">
        <circle cx="160" cy="34" r="16" opacity=".2" />
        <circle cx="160" cy="34" r="8" stroke="white" strokeWidth="2" />
        <path d="M155 48 h10 l-5 15 Z" />
      </g>
      <g transform="translate(160 101)" stroke="currentColor" fill="none">
        {index === 0 &&
          Array.from({ length: 14 }, (_, i) => (
            <ellipse
              key={i}
              rx="32"
              ry="12"
              opacity=".74"
              transform={`rotate(${i * 13 + step}) scale(1 .73)`}
            />
          ))}
        {index === 1 &&
          [-32, 0, 32].map((x) => (
            <g key={x}>
              <path d={`M-17 17 L${x} -18 L17 17`} opacity=".85" />
              <circle cx={x} cy="-18" r="4" fill="currentColor" />
            </g>
          ))}
        {index === 1 &&
          [-17, 17].map((x) => (
            <circle key={x} cx={x} cy="17" r="6" fill="#ffcd81" stroke="none" />
          ))}
        {index === 2 &&
          [-2, -1, 0, 1, 2].map((i) => (
            <path
              key={i}
              transform={`translate(0 ${i * 6})`}
              d="M-44 0 Q-33 -19 -22 0 T0 0 T22 0 T44 0"
              opacity={1 - Math.abs(i) * 0.24}
              strokeWidth="1.65"
            />
          ))}
      </g>
      <g textAnchor="middle" fill="#c8d6e4" fontSize="14">
        <text x="160" y="15" fill="#ffcd81">
          Limit {readout(index, 0)}
        </text>
        <text
          x="160"
          y="161"
          fontWeight="650"
          fontSize="26"
          fill="currentColor"
        >
          {readout(index, step)}
        </text>
        <text x="160" y="187">
          {tests[index].unit}
        </text>
        <text x="34" y="187">
          {readout(index, -extent)}
        </text>
        <text x="286" y="187">
          {readout(index, extent)}
        </text>
      </g>
    </svg>
  );
}

function Observations() {
  return (
    <div className="challenge-observations">
      <h3>What do the supernova surveys show?</h3>
      <p>
        Two earlier checks of the same sky pattern lean in opposite directions.
        Neither survey supplies the new data required for Gate A or B.
      </p>
      <div className="challenge-surveys">
        <p>
          <strong>Pantheon · 1,208 held-out rows</strong>Small preference for
          the proposed pattern (Δχ² = −0.883).
        </p>
        <p>
          <strong>DES · 1,467 transfer rows</strong>Small preference for the
          model without it (Δχ² = +1.321).
        </p>
      </div>
      <p>
        Δχ² compares the fit with the fixed pattern against the fit without it,
        using each survey’s stated error assumptions. A common signal remains
        unconfirmed.{' '}
        <a href={documents + 'sn-sightline-report.md'}>
          Read the sightline report ↗
        </a>
      </p>
    </div>
  );
}

export function BhsmFalsifiability({ cinemaTime }: { cinemaTime?: number }) {
  const [setting, setSetting] = useState({ index: 0, step: 12 });
  const cinema = cinemaTime !== undefined;
  const { index, step } = cinema ? demonstration(cinemaTime) : setting;
  const test = tests[index];
  const verdict =
    step < 0
      ? index === 0
        ? 'Bound violated'
        : 'Reject this model'
      : step === 0
        ? 'Exactly at the limit'
        : index === 0
          ? 'Above the limit'
          : 'No rejection';
  const value = readout(index, step);
  if (cinema)
    return (
      <section
        id="falsifiability"
        className="other-work-wing falsifiability challenge-film"
        aria-label={'Hypothetical result · ' + test.name}
        data-reject={step < 0}
      >
        <p className="challenge-label">Hypothetical · {test.name}</p>
        <Dial index={index} step={step} />
        <span className="sr-only">
          {test.unit} {value}. {test.rule}
        </span>
        <strong>{verdict}</strong>
      </section>
    );
  return (
    <section
      id="falsifiability"
      className="other-work-wing falsifiability"
      aria-labelledby="challenge-title"
    >
      <div className="challenge-body">
        <h2 id="challenge-title">What would prove BHSM wrong?</h2>
        <fieldset className="challenge-tests">
          <legend className="sr-only">Choose a claim to test</legend>
          {tests.map((item, i) => (
            <button
              key={item.name}
              type="button"
              aria-pressed={i === index}
              onClick={() => setSetting({ index: i, step: 12 })}
            >
              {item.name}
            </button>
          ))}
        </fieldset>
        <div className="challenge-panel" data-reject={step < 0}>
          <div className="challenge-claim">
            <h3>{test.title}</h3>
            <p>{test.claim}</p>
          </div>
          <div className="challenge-instrument">
            <p className="challenge-label">Hypothetical result</p>
            <Dial index={index} step={step} />
            <label>
              <span>Move the result across the limit</span>
              <input
                type="range"
                min={-extent}
                max={extent}
                value={step}
                aria-valuetext={test.unit + ' ' + value}
                onChange={(event) =>
                  setSetting({ index, step: Number(event.currentTarget.value) })
                }
              />
            </label>
            <div className="challenge-presets">
              {['Below', 'At limit', 'Above'].map((name, i) => (
                <button
                  key={name}
                  type="button"
                  onClick={() => setSetting({ index, step: (i - 1) * 12 })}
                >
                  {name}
                </button>
              ))}
            </div>
          </div>
          <div className="challenge-finding">
            <p className="challenge-rule">{test.rule}</p>
            <output aria-atomic="true">
              <strong>{verdict}</strong>
              <span>{step < 0 ? test.against : test.within}</span>
            </output>
            <p className="challenge-status">
              <b>Current evidence</b> · {test.evidence}
            </p>
          </div>
        </div>
        <details key={index} className="challenge-method">
          <summary>How would researchers test this?</summary>
          <p>{test.detail}</p>
          {index > 0 && (
            <p>
              The dial assumes a valid, predeclared survey test. A p-value gives
              the probability of a result at least this extreme if the tested
              model holds. Each gate uses its own strict 1% cutoff. The two
              tests together have a false rejection probability of at most 2%
              when both models hold.
            </p>
          )}
          <p>
            Changing the model after seeing the result creates a new claim. A
            failed test rules out only the version that made the claim.
          </p>
          <a href={test.source}>{test.sourceTitle} ↗</a> ·{' '}
          <a href={test.related}>{test.visit} →</a>
        </details>
        <Observations />
        <ExhibitReview id="falsifiability" />
      </div>
    </section>
  );
}
