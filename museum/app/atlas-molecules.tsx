import type { CSSProperties } from 'react';
// The overview and close-up share the same bent water glyph. Each state
// keeps the same molecules and changes their positions or motion.
function Water({
  x,
  y,
  angle = 0,
  size = 1,
}: {
  x: number;
  y: number;
  angle?: number;
  size?: number;
}) {
  return (
    <g transform={`translate(${x} ${y}) rotate(${angle}) scale(${size})`}>
      <path
        d="M-10 -7.7 L0 0 L10 -7.7"
        fill="none"
        stroke="#c9e5f3"
        strokeWidth="4"
      />
      <circle r="7.3" fill="#f87965" stroke="#ffb5a2" />
      <circle cx="-2" cy="-2.5" r="2.6" fill="#ffb1a3" />
      {[-10, 10].map((cx) => (
        <circle
          key={cx}
          cx={cx}
          cy="-7.7"
          r="4.1"
          fill="#e8f7ff"
          stroke="#95cfea"
        />
      ))}
    </g>
  );
}

const waterStates = [
  [
    [92, 101],
    [122, 83],
    [149, 100],
    [178, 84],
    [206, 104],
    [234, 86],
    [115, 122],
    [173, 122],
    [223, 128],
  ],
  [
    [87, 105],
    [104, 37],
    [141, 100],
    [179, 85],
    [200, 34],
    [228, 101],
    [113, 125],
    [171, 124],
    [260, 51],
  ],
  [
    [35, 37],
    [112, 51],
    [64, 116],
    [177, 24],
    [219, 99],
    [278, 32],
    [148, 128],
    [163, 78],
    [281, 125],
  ],
];
const orientations = [30, -35, 135, 77, -145, 15, -60, 45, 165];

export function ThermalWater({ step }: { step: number }) {
  return (
    <g>
      <path
        d="M10 12 V135 Q10 147 22 147 H298 Q310 147 310 135 V12"
        stroke="#7fb4cd"
        strokeWidth="1.5"
        fill="none"
        opacity=".58"
      />
      {step < 2 && (
        <path
          d={
            step === 0
              ? 'M11 68 Q85 62 160 68 T309 68 V135 Q309 146 298 146 H22 Q11 146 11 135 Z'
              : 'M11 84 Q80 80 160 84 T309 84 V135 Q309 146 298 146 H22 Q11 146 11 135 Z'
          }
          fill="#62d6fa"
          fillOpacity=".09"
          stroke="#75d7ff"
          strokeOpacity=".46"
        />
      )}
      {step === 0 && (
        <path
          d="M92 101 L122 83 L149 100 L178 84 L206 104 L234 86 M92 101 L115 122 L149 100 L173 122 L206 104 L223 128"
          stroke="#93dff8"
          strokeDasharray="2 4"
          fill="none"
        />
      )}
      {waterStates[step].map(([x, y], i) => (
        <g
          key={i}
          className="water-molecule"
          transform={`translate(${x} ${y})`}
        >
          {step > 0 && (step === 2 || y < 80) && (
            <path
              transform={`rotate(${step === 1 ? 0 : orientations[i]})`}
              d="M-4 17 v12 M1 16 v7"
              stroke="#ffb582"
              opacity=".8"
              strokeWidth="1.6"
              strokeLinecap="round"
            />
          )}
          <Water x={0} y={0} angle={orientations[i]} />
        </g>
      ))}
    </g>
  );
}

function Cluster({ x, y }: { x: number; y: number }) {
  return (
    <g transform={`translate(${x} ${y})`}>
      <ellipse
        rx="33"
        ry="32"
        fill="#a9a0ff"
        fillOpacity=".08"
        stroke="#c5bfff"
        strokeDasharray="2 3"
      />
      <Water x={-11} y={-13} angle={-45} />
      <Water x={13} y={-12} angle={45} />
      <Water x={-12} y={11} angle={-130} />
      <Water x={12} y={12} angle={135} />
    </g>
  );
}

function Velocity({ x, y, speed }: { x: number; y: number; speed: number }) {
  if (!speed) return null;
  return (
    <path
      transform={`translate(${x} ${y}) scale(${Math.sign(speed)} 1)`}
      d={`M0 0 H${Math.abs(speed) * 21} l-6 -4 m6 4 l-6 4`}
      fill="none"
      stroke="#ffe3a6"
      strokeWidth="2"
      strokeLinecap="round"
    />
  );
}

// A one-dimensional comparison in relative units. Initial masses are 1 and 4.
// The outgoing velocities conserve momentum in either illustrated outcome.
export function ClusterCollision({ step }: { step: number }) {
  const joined = step === 2;
  const velocity = [5, -3, 1][step];
  const clusterVelocity = [0, 2, 1][step];
  // At contact the centers are 38 units apart. Each outgoing body travels
  // for the same interval, at its own signed velocity.
  const left = step === 0 ? 44 : 166 + 20 * velocity;
  const right = 204 + 20 * clusterVelocity;
  const path = (start: number, contact: number, end: number) =>
    ({
      '--start-x': `${start - end}px`,
      '--contact-x': `${contact - end}px`,
    }) as CSSProperties;
  return (
    <g key={step} className={step ? 'atlas-encounter' : undefined}>
      <path
        d="M14 80 H306"
        stroke="#bab7ef"
        strokeDasharray="2 5"
        opacity=".3"
      />
      <g className="atlas-moving" style={path(204, 204, right)}>
        <Cluster x={right} y={80} />
      </g>
      <g className="atlas-moving" style={path(44, 166, left)}>
        <Water x={left} y={80} angle={-40} />
      </g>
      <g className="atlas-result">
        {joined && (
          <ellipse
            cx={right - 11}
            cy="80"
            rx="53"
            ry="41"
            stroke="#96dfb1"
            fill="#96dfb1"
            fillOpacity=".09"
          />
        )}
        <Velocity x={joined ? right - 21 : left} y={26} speed={velocity} />
        {step === 1 && <Velocity x={right} y={26} speed={clusterVelocity} />}
        <g fontSize="12" fill="#f0edff" textAnchor="middle">
          <text x={joined ? right - 11 : left} y="143">
            {joined ? '5m  ·  v' : step === 0 ? 'm  ·  5v' : 'm  ·  −3v'}
          </text>
          {!joined && (
            <text x={right} y="143">
              {step === 0 ? '4m  ·  at rest' : '4m  ·  2v'}
            </text>
          )}
        </g>
      </g>
    </g>
  );
}

export function MolecularProcesses({ heat, y }: { heat: boolean; y: number }) {
  return (
    <g transform={`translate(240 ${y})`}>
      {heat ? (
        <>
          {[-98, -71, -44].map((x) => (
            <Water key={x} x={x} y={9} angle={x} size={0.8} />
          ))}
          <Water x={-60} y={-11} angle={30} size={0.8} />
          <path
            d="M-13 0 H16 l-6 -4 m6 4 l-6 4"
            stroke="#ffb582"
            strokeWidth="2"
            fill="none"
          />
          {[
            [46, 11],
            [64, -15],
            [103, -9],
            [93, 15],
          ].map(([x, dy]) => (
            <Water key={x} x={x} y={dy} angle={x} size={0.72} />
          ))}
        </>
      ) : (
        <>
          <Water x={-98} y={0} angle={-44} />
          <Velocity x={-76} y={0} speed={2} />
          <g transform="scale(.72)">
            <Cluster x={0} y={0} />
          </g>
          <Velocity x={37} y={0} speed={1} />
          <g transform="translate(99 0) scale(.67)">
            <Cluster x={0} y={0} />
            <Water x={-36} y={0} angle={-38} />
          </g>
        </>
      )}
    </g>
  );
}
