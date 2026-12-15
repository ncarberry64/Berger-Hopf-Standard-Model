import { useId } from 'react';
import { OriginBuild } from './atlas-origins';

type Scene = { time: number; uid: string };
const { sin, cos, PI } = Math;
const cyan = '#71e5eb';
const amber = '#ffbc77';
const lilac = '#bda7f5';
const ink = '#0a1528';
const sky = '#f4f9ff';

function ease(a: number, b: number, t: number) {
  const p = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return p * p * (3 - 2 * p);
}

const stars = Array.from({ length: 3 }, (_, depth) =>
  Array.from({ length: 90 - 22 * depth }, (_, i) => {
    const seed = i + 107 * depth;
    return `M${Math.round(324 * cos(seed * 7.7))} ${Math.round(186 * sin(seed * 17.3))}h.2`;
  }).join(''),
);

function Pearl({
  x = 0,
  y = 0,
  r = 4,
  color,
}: {
  x?: number;
  y?: number;
  r?: number;
  color: string;
}) {
  return (
    <g transform={`translate(${x} ${y})`} fill={color}>
      <circle r={r * 3.6} opacity=".08" />
      <circle r={r * 1.8} opacity=".25" />
      <circle r={r} />
      <circle r={r * 0.54} fill={sky} />
    </g>
  );
}

function Orbit({ time }: { time: number }) {
  return (
    <g>
      {[cyan, lilac, amber].map((color, i) => {
        const angle = time * (0.8 + i * 0.12) + 2 * i;
        return (
          <g key={color} transform={`rotate(${i * 60 + time * 4})`}>
            <ellipse
              rx="86"
              ry="27"
              fill="none"
              stroke={color}
              strokeWidth="6"
              opacity=".1"
            />
            <ellipse
              rx="86"
              ry="27"
              fill="none"
              stroke={color}
              strokeWidth="1.6"
            />
            <Pearl
              x={86 * cos(angle)}
              y={27 * sin(angle)}
              r={6}
              color={color}
            />
          </g>
        );
      })}
      <Pearl r={10} color={amber} />
    </g>
  );
}

// Invented shapes illustrate the order of a test. They have no data units.
const sample = (i: number) =>
  48 -
  124 * Math.exp(-((i - 4) ** 2) / 4) -
  69 * Math.exp(-((i - 9) ** 2) / 2.3);
const curve = Array.from(
  { length: 121 },
  (_, j) =>
    `${j ? 'L' : 'M'}${(j * 2.7 - 74).toFixed(1)} ${sample(j / 10).toFixed(1)}`,
).join('');
const observations = [7, -7, 17, 19, 11, -16, -6, 10, -15, 7, 13, -4, -7];

function PredictiveTest({ time }: Scene) {
  const shift = ease(3, 6, time);
  const draw = ease(5, 10, time);
  const lock = ease(10, 11.3, time);
  const compare = ease(17.5, 23.5, time);
  const scanX = -87 + 350 * compare;
  return (
    <>
      <g
        transform={`translate(${-211 * shift} -12) scale(${1.52 - 0.77 * shift})`}
      >
        <Orbit time={time} />
      </g>
      <g opacity={1 - shift} fill={sky}>
        <text y="151">Independent assumptions</text>
      </g>
      <g opacity={shift}>
        <text x="-212" y="98" fill={sky}>
          Inputs
        </text>
        <g fill="none" stroke="#8497b5" strokeOpacity=".23">
          {[-84, -45, -6, 33, 72].map((y) => (
            <path key={y} d={`M-92 ${y} H269`} />
          ))}
          <path d="M-92 -98 V73 H269" strokeOpacity=".75" strokeWidth="2" />
        </g>
        <text x="80" y="-127" fill="#b3c6de" fontSize="19">
          Illustrative test
        </text>
        <g fill="none" stroke={amber} strokeDasharray={`${draw} 1`}>
          <path d={curve} pathLength="1" strokeWidth="10" opacity=".13" />
          <path d={curve} pathLength="1" strokeWidth="3.5" />
        </g>
        {draw > 0 && draw < 1 && (
          <path
            d={curve}
            pathLength="1"
            stroke={sky}
            strokeDasharray={`.001 1`}
            strokeDashoffset={-draw}
            strokeWidth="8"
            fill="none"
          />
        )}
        <g transform="translate(236 -76)" opacity={lock}>
          <path
            d={`M-7 -5 v${-4 * lock} a7 7 0 0 1 14 0 v${4 * lock}`}
            stroke={amber}
            strokeWidth="3"
            fill="none"
          />
          <rect x="-12" y="-6" width="24" height="18" rx="4" fill={amber} />
          <circle r="2" cy="2" fill={ink} />
        </g>
        {observations.map((dy, i) => {
          const x = i * 27 - 74;
          const y = sample(i) + dy;
          const shown = ease(12 + i * 0.32, 12.65 + i * 0.32, time);
          const focus =
            Math.exp(-(((x - scanX) / 27) ** 2)) * ease(17, 18, time);
          return (
            <g
              key={x}
              opacity={shown}
              transform={`translate(${x} ${y - (1 - shown) * 35})`}
            >
              <path
                d="M0 -12 V12 M-4 -12 H4 M-4 12 H4"
                fill="none"
                stroke={cyan}
                strokeWidth="1.6"
              />
              <circle r="4.7" fill={cyan} stroke={ink} strokeWidth="1.3" />
              <circle
                r={9 + 6 * focus}
                opacity={focus}
                stroke={sky}
                fill="none"
              />
            </g>
          );
        })}
        <path
          d={`M${scanX} -94 V73`}
          stroke={sky}
          strokeWidth="1.4"
          strokeDasharray="4 4"
          opacity={ease(17, 18, time) * (1 - ease(23, 24, time))}
        />
        <text x="84" y="119" fill={amber}>
          {lock === 1 ? 'Fixed result' : 'Calculation'}
        </text>
        <text x="84" y="148" fill={cyan} opacity={ease(11.7, 12.7, time)}>
          Independent measurements
        </text>
      </g>
    </>
  );
}

// The example is the archived release in CITATION.cff, not the current head.
function Documents({
  uid,
  time,
  spread,
  scan,
}: Scene & { spread: number; scan: number }) {
  return (
    <>
      <g fill="none" stroke={amber} strokeWidth="2" opacity={spread}>
        <path d="M-188 53 Q0 207 188 53" strokeOpacity=".55" />
        <path
          d="M-188 53 Q0 207 188 53"
          pathLength="1"
          strokeDasharray=".065 .935"
          strokeDashoffset={-time * 0.21}
          strokeWidth="4"
        />
      </g>
      {[-1, 1, 0].map((side) => {
        const color = side < 0 ? cyan : side > 0 ? lilac : amber;
        const s = side ? 0.94 : 1;
        return (
          <g
            key={side}
            transform={`translate(${side * (18 + 174 * spread)} ${side ? -13 + 13 * spread : 0}) rotate(${side * (4 + 4 * spread)}) scale(${s})`}
          >
            <rect
              x="-82"
              y="-103"
              width="164"
              height="217"
              rx="10"
              fill="#00091b"
              stroke={color}
              strokeOpacity=".36"
            />
            <rect
              x="-80"
              y="-110"
              width="160"
              height="218"
              rx="10"
              fill={`url(#${uid}-page)`}
              stroke={color}
              strokeWidth="1.65"
            />
            <path d="M-61 -61 H61" stroke={color} opacity=".55" />
            <text y="-76" fill={color}>
              {side === 0 ? 'BHSM' : side < 0 ? 'Code' : 'Archive'}
            </text>
            {side === 0 ? (
              <>
                <g transform="translate(0 -6) scale(.54)">
                  <Orbit time={time} />
                </g>
                <text y="73" fontSize="26" fill={sky}>
                  v1.1.0
                </text>
              </>
            ) : (
              <>
                {side < 0 ? (
                  <g stroke={cyan} strokeWidth="3" fill={ink}>
                    <path
                      d="M-22 -38 V30 M-22 19 C-22 -5 24 10 24 -17 V-38"
                      fill="none"
                    />
                    {[-38, -5, 30].map((y) => (
                      <circle key={y} cx="-22" cy={y} r="6" />
                    ))}
                    <circle cx="24" cy="-38" r="6" />
                  </g>
                ) : (
                  <g stroke={lilac} strokeWidth="1.7">
                    {[23, 3, -17, -37].map((y) => (
                      <g key={y} transform={`translate(0 ${y})`}>
                        <path
                          d="M-39 0 V10 A39 10 0 0 0 39 10 V0"
                          fill="#373252"
                        />
                        <ellipse rx="39" ry="10" fill="#231e3e" />
                      </g>
                    ))}
                  </g>
                )}
                {[54, 66, 78].map((y, i) => (
                  <path
                    key={y}
                    d={`M-52 ${y} h${[97, 72, 84][i]}`}
                    stroke={color}
                    strokeOpacity=".65"
                    strokeWidth="3"
                  />
                ))}
              </>
            )}
            <g
              transform={`translate(0 ${scan * 192 - 96})`}
              opacity={sin(scan * PI)}
            >
              <rect
                x="-76"
                y="-23"
                width="152"
                height="23"
                fill={`url(#${uid}-scan)`}
              />
              <path d="M-76 0 H76" stroke={sky} strokeWidth="2" />
            </g>
          </g>
        );
      })}
    </>
  );
}

function Provenance({ time, uid }: Scene) {
  const open = ease(4, 9, time);
  return (
    <>
      <g transform={`translate(0 -12) scale(${1.2 - 0.2 * open})`}>
        <Documents
          time={time}
          uid={uid}
          spread={open}
          scan={ease(8.8, 14, time)}
        />
      </g>
      <text y="151" fill={amber} opacity={1 - ease(4, 6, time)}>
        Cite the version you used
      </text>
      <text y="151" fill={sky} opacity={ease(12.5, 14.5, time)}>
        Norman P. Carberry · 26 June 2026
      </text>
    </>
  );
}

const layers = [
  '#ffbc77',
  '#ff968a',
  '#71e5eb',
  '#bda7f5',
  '#96dfb1',
  '#ffb582',
  '#a9a0ff',
  '#f4ce77',
  '#a7baff',
];

function ReturnToAtlas({ time, uid }: Scene) {
  const release = ease(3.5, 6.5, time);
  const spread = ease(5.5, 10, time);
  const fold = ease(14.5, 17.5, time);
  const orb = ease(15.7, 18.2, time);
  const thread = ease(10.7, 14.4, time);
  return (
    <>
      {release < 1 && (
        <g opacity={1 - release} transform={`scale(${1 - release * 0.72})`}>
          <Documents
            uid={uid}
            time={time}
            spread={1 - release}
            scan={ease(0, 4, time)}
          />
        </g>
      )}
      {release > 0 && fold < 1 && (
        <g
          opacity={release * (1 - fold)}
          transform={`scale(${0.36 + 0.64 * (1 - fold)})`}
        >
          {layers.map((color, i) => {
            const y = (4 - i) * 33 * spread * (1 - fold);
            const r = 99 + 72 * sin((i * PI) / 8);
            const phase = 1.45 * time + i * 1.5;
            return (
              <g key={i} transform={`translate(0 ${y})`}>
                <ellipse
                  rx={r}
                  ry="22"
                  fill={ink}
                  stroke={color}
                  strokeOpacity=".65"
                  cy="5"
                />
                <ellipse rx={r} ry="22" fill={ink} />
                <ellipse
                  rx={r}
                  ry="22"
                  fill={color}
                  fillOpacity=".12"
                  stroke={color}
                  strokeWidth="1.8"
                />
                {[0.5, 0.74, 0.88].map((d) => (
                  <ellipse
                    key={d}
                    rx={r * d}
                    ry={22 * d}
                    fill="none"
                    stroke={color}
                    opacity=".34"
                  />
                ))}
                {i > 0 && i < 8 && (
                  <Pearl
                    x={r * 0.88 * cos(phase)}
                    y={19 * sin(phase)}
                    color={color}
                  />
                )}
                {i === 8 && (
                  <g opacity={ease(8.5, 10, time)}>
                    {[-50, 0, 50].map((x) => (
                      <g
                        key={x}
                        transform={`translate(${x} ${x ? -4 : 5}) rotate(-14)`}
                      >
                        <circle
                          r="10.5"
                          fill="#000209"
                          stroke={amber}
                          strokeWidth="2.5"
                        />
                        <ellipse
                          rx="19"
                          ry="4.5"
                          fill="none"
                          stroke="#ffdc98"
                          strokeWidth="2"
                        />
                      </g>
                    ))}
                  </g>
                )}
              </g>
            );
          })}
          {thread > 0 && (
            <g
              fill="none"
              stroke={amber}
              strokeWidth="2.5"
              opacity={1 - ease(14.5, 15.3, time)}
            >
              {[-50, 0, 50].map((x) => (
                <path
                  key={x}
                  d={`M${x + 17} ${x ? -136 : -127} Q167 -167 196 -91`}
                  pathLength="1"
                  strokeDasharray={`${Math.min(1, thread * 3)} 1`}
                />
              ))}
              <path
                d="M196 -91 C217 -12 214 82 189 109 Q165 137 0 132"
                pathLength="1"
                strokeDasharray={`${Math.max(0, thread * 1.5 - 0.5)} 1`}
              />
            </g>
          )}
        </g>
      )}
      {release > 0 && orb < 1 && (
        <g
          transform={`translate(0 ${132 * spread * (1 - fold) ** 2})`}
          opacity={release * (1 - orb)}
        >
          <Pearl color={amber} r={11 + 32 * fold} />
        </g>
      )}
      {orb > 0 && (
        <g
          opacity={orb}
          transform={`scale(${1.78 * orb}) rotate(${18 * (1 - orb)}) translate(-180 -98)`}
        >
          <OriginBuild level={0} t={0} uid={uid + '-core'} />
        </g>
      )}
    </>
  );
}

export function CinemaRecord({ id, time }: { id: string; time: number }) {
  const uid = 'cinema-record-' + useId().replace(/[^a-z0-9_-]/gi, '');
  const Scene =
    id === 'details'
      ? PredictiveTest
      : id === 'creator'
        ? Provenance
        : ReturnToAtlas;
  const title =
    id === 'details'
      ? 'A fixed calculation meets an independent measurement'
      : id === 'creator'
        ? 'Code, a cited release and its archive'
        : 'From the records back to the nine slices and their core';
  return (
    <svg
      viewBox="-320 -180 640 360"
      width="100%"
      height="100%"
      style={{ maxWidth: '100%', maxHeight: '100%', display: 'block' }}
      textAnchor="middle"
      fontFamily="var(--font-geist-sans), sans-serif"
      fontSize="22"
      strokeLinecap="round"
      aria-labelledby={uid + '-title'}
    >
      <title id={uid + '-title'}>{title}</title>
      <defs>
        <radialGradient id={uid + '-sky'}>
          <stop stopColor="#142d47" />
          <stop offset="1" stopColor="#040914" />
        </radialGradient>
        <linearGradient id={uid + '-page'} x1="0" y1="0" x2=".8" y2="1">
          <stop stopColor="#203950" />
          <stop offset="1" stopColor="#091326" />
        </linearGradient>
        <linearGradient id={uid + '-scan'} x1="0" x2="0" y1="0" y2="1">
          <stop stopColor={cyan} stopOpacity="0" />
          <stop offset="1" stopColor={cyan} stopOpacity=".52" />
        </linearGradient>
      </defs>
      <rect
        x="-320"
        y="-180"
        width="640"
        height="360"
        fill={`url(#${uid}-sky)`}
      />
      {stars.map((d, i) => (
        <path
          key={i}
          d={d}
          stroke="#d1e6ff"
          strokeWidth={0.85 + i * 0.58}
          opacity={0.34 + 0.1 * i + 0.14 * sin(time + i * 2)}
          transform={`translate(${(i + 1) * sin(time * 0.2) * 5} ${6 * cos(time * 0.34 + i)})`}
        />
      ))}
      <Scene time={time} uid={uid} />
    </svg>
  );
}
