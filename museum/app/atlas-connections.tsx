// All positions are in the atlas viewBox. The poster reuses these paths.
const charge = '#71e5eb';
const gold = '#ffca84';
const centers = [150, 240, 330];

// Trace all three charged symbols per family. The path follows the rims of
// the small rings, leaving the bottom-right neutrino of each family clear.
const chargeLine =
  'M140 -76 C104 -76 86 -46 86 9 V420 Q86 433 106 433' +
  centers
    .map(
      (x) =>
        ` H${x - 25} a8 8 0 0 0 8 8 a7 7 0 0 1 7 7 Q${x - 7} 433 ${x + 9} 433 a8 8 0 0 1 16 0`,
    )
    .join('');

// Time is a fraction of a single guided reading of the diagram.
export function Pulse({
  path,
  color,
  from = 0,
  to = 1,
  reverse = false,
}: {
  path: string;
  color: string;
  from?: number;
  to?: number;
  reverse?: boolean;
}) {
  const keys = [0, from, to, 1].filter(
    (n, i, times) => i === 0 || n !== times[i - 1],
  );
  return (
    <g className="atlas-pulse" aria-hidden="true" opacity="0">
      <animateMotion
        path={path}
        dur="6s"
        repeatCount="indefinite"
        calcMode="linear"
        keyTimes={keys.join(';')}
        keyPoints={keys
          .map((k) => Number(reverse ? k <= from : k >= to))
          .join(';')}
      />
      <animate
        attributeName="opacity"
        dur="6s"
        repeatCount="indefinite"
        keyTimes={[...new Set([0, from, from + 0.018, to - 0.018, to, 1])].join(
          ';',
        )}
        values={[
          ...(from > 0 ? [0] : []),
          0,
          1,
          1,
          0,
          ...(to < 1 ? [0] : []),
        ].join(';')}
      />
      <circle r="13" fill={color} opacity=".15" />
      <circle r="8" fill={color} opacity=".5" />
      <circle r="4.5" stroke={color} strokeWidth="1.8" fill="white" />
    </g>
  );
}

// A reading guide to examples of energy transfer, not a physical trajectory.
const energyLine = 'M112 519 Q52 519 52 466 V-8 Q52 -53 115 -53';
export function EnergyConnections({ animate }: { animate: boolean }) {
  return (
    <g data-atlas-path="energy">
      <path d={energyLine} fill="none" stroke="#07121e" strokeWidth="4" />
      <path
        d={energyLine}
        fill="none"
        stroke="#f5faff"
        strokeWidth="1.7"
        strokeDasharray="9 3 2 3"
      />
      {[
        [112, 519],
        [52, 434],
        [52, 349],
        [52, 264],
        [52, 179],
        [52, 94],
        [52, 9],
        [115, -53],
      ].map(([x, y]) => (
        <path
          key={y}
          d="M0 -6 L5 0 0 6 -5 0Z"
          transform={`translate(${x} ${y})`}
          fill="#e9f6ff"
          stroke="#0d2338"
        />
      ))}
      {animate && <Pulse path={energyLine} color="#e7f6ff" />}
    </g>
  );
}

export function ChargeConnections({ animate }: { animate: boolean }) {
  return (
    <g data-atlas-path="charge">
      <path
        d={chargeLine}
        fill="none"
        stroke={charge}
        strokeWidth="2.3"
        strokeDasharray="1 5"
        strokeLinecap="round"
      />
      {[-76, 9, 94, 179, 264, 349, 420].map((y) => (
        <g key={y} transform={`translate(${y === -76 ? 140 : 86} ${y})`}>
          <circle r="10" fill="#0b202e" stroke={charge} strokeWidth="1.6" />
          <text
            y="5"
            textAnchor="middle"
            fill="#a3f4f6"
            fontFamily="sans-serif"
            fontWeight="700"
            fontSize="15"
          >
            ±
          </text>
        </g>
      ))}
      {centers.map((x) => (
        <g key={x} fill="none" strokeWidth="1.5">
          <circle cx={x - 17} cy="433" r="8" stroke="#ff998a" />
          <circle cx={x + 17} cy="433" r="8" stroke="#79bfff" />
          <circle cx={x - 17} cy="448" r="7" stroke="#79bfff" />
        </g>
      ))}
      {animate && <Pulse path={chargeLine} color={charge} reverse />}
    </g>
  );
}

function BlackHole({
  x,
  y,
  scale,
  tilt,
}: {
  x: number;
  y: number;
  scale: number;
  tilt: number;
}) {
  return (
    <g
      data-black-hole=""
      transform={`translate(${x} ${y}) rotate(${tilt}) scale(${scale})`}
    >
      <circle r="17" fill="#ff9349" opacity=".09" />
      <ellipse
        rx="24"
        ry="5.5"
        fill="none"
        stroke="#ff982d"
        strokeWidth="6"
        strokeOpacity=".23"
      />
      <ellipse
        rx="24"
        ry="5.5"
        fill="#fd852c"
        fillOpacity=".32"
        stroke="#ffb85e"
        strokeWidth="2.1"
      />
      <circle r="12" fill="#01030a" stroke="#f8ac59" strokeWidth="2.8" />
      <circle r="11.4" fill="#01030a" stroke="#fff4d1" strokeWidth="1.2" />
      <path
        d="M-24 0 A24 5.5 0 0 0 24 0"
        fill="none"
        stroke="#ff9b39"
        strokeWidth="3.6"
      />
      <path
        d="M-24 0 A24 5.5 0 0 0 24 0"
        fill="none"
        stroke="#fff4cf"
        strokeWidth="1.4"
      />
    </g>
  );
}

// Three examples on the cosmic web join a single line outside the stack.
// The intermediate levels are crossed without any attachment points.
const coreLine =
  'M404 -52 C415 -34 415 -16 415 12 V514 C415 586 349 604 240 604';

const inlets = [
  'M194 -92 C236 -129 375 -110 404 -52',
  'M239 -66 C282 -39 370 -67 404 -52',
  'M309 -82 Q375 -90 404 -52',
];
export function CoreConnection({ animate }: { animate: boolean }) {
  return (
    <g data-atlas-path="shared-core">
      <g fill="none" stroke={gold} strokeWidth="1.7" strokeLinecap="round">
        {inlets.map((d) => (
          <path key={d} d={d} />
        ))}
        <path d={coreLine} stroke="#09111b" strokeWidth="5.5" />
        <path data-to-core="" d={coreLine} strokeWidth="2.5" />
      </g>
      <circle cx="404" cy="-52" r="4.5" fill={gold} stroke="#fff1d6" />
      <g fill={gold}>
        {[51, 221, 391].map((y) => (
          <path key={y} d={`M409 ${y - 5} l6 3 6 -3 -6 12 Z`} />
        ))}
        <path d="M271 598 l-14 6 14 6 -3 -6 Z" />
        <circle cx="240" cy="604" r="6" stroke="#fff5d6" strokeWidth="1.6" />
      </g>
      {animate && (
        <>
          {inlets.map((d) => (
            <Pulse key={d} path={d} color={gold} to={0.24} />
          ))}
          <Pulse path={coreLine} color={gold} from={0.24} />
        </>
      )}
      <BlackHole x={194} y={-92} tilt={-18} scale={0.78} />
      <BlackHole x={239} y={-66} tilt={15} scale={0.89} />
      <BlackHole x={309} y={-82} tilt={-12} scale={1.15} />
    </g>
  );
}

export function SharedCoreCloseup() {
  return (
    <g>
      <g stroke={gold} strokeWidth="1.6" fill="none">
        <path d="M49 42 C49 81 160 59 160 95 M160 31 V95 M271 42 C271 81 160 59 160 95" />
        <path d="M160 95 V116" strokeWidth="2.8" />
      </g>
      <BlackHole x={49} y={42} scale={1.5} tilt={-22} />
      <BlackHole x={160} y={31} scale={1.85} tilt={12} />
      <BlackHole x={271} y={42} scale={1.35} tilt={-8} />
      <g transform="translate(160 116)" fill="none" stroke={gold}>
        {[19, 31, 43, 55].map((r) => (
          <ellipse key={r} rx={r} ry={r * 0.38} />
        ))}
        <ellipse rx="12" ry="21" />
        <circle r="6" fill="#ffdfaf" stroke="white" />
      </g>
      <text textAnchor="middle" x="160" y="155" fill="#ffe4bb" fontSize="12">
        One shared core
      </text>
    </g>
  );
}
