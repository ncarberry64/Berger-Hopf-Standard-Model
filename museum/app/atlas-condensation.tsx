import { encounter, ramp, smooth } from '../lib/atlas-motion';
import { cluster, neighbors, coolingSample } from '../lib/atlas-water';
import { WaterGlyph, WaterPaint } from './atlas-chemistry';
import { CosmicBuild } from './atlas-cosmos';

type Point = { x: number; y: number; angle: number };
type Scene = { t: number; uid: string };

const mix = (a: number, b: number, t: number) => a + (b - a) * t;
const warm = '#ffb478';
const cool = '#78dbff';

function Bond({ a, b, opacity }: { a: Point; b: Point; opacity: number }) {
  return (
    <line
      x1={a.x}
      y1={a.y}
      x2={b.x}
      y2={b.y}
      opacity={opacity}
      stroke="#84f4ff"
      strokeLinecap="round"
      strokeWidth="1.8"
      strokeDasharray="1 4"
    />
  );
}

// Brief outward strokes indicate energy leaving the local group. Neither
// their size nor their number measures heat or emitted radiation.
function Release({ phase, x, y }: { phase: number; x: number; y: number }) {
  if (phase <= 0 || phase >= 1) return null;
  return (
    <g
      transform={`translate(${x} ${y})`}
      fill="none"
      stroke={warm}
      strokeWidth="1.8"
      strokeLinecap="round"
      opacity={Math.sin(phase * Math.PI) * 0.88}
    >
      {Array.from({ length: 10 }, (_, i) => {
        const r = 20 + ((i % 3) * 9 + 62) * phase;
        return (
          <path
            key={i}
            transform={`rotate(${i * 36 + phase * 8}) translate(${r} 0)`}
            d="M0 0 q4 -4 8 0 t8 0"
          />
        );
      })}
    </g>
  );
}

function Velocity({ x, y, speed }: { x: number; y: number; speed: number }) {
  const width = Math.abs(speed) * 16;
  if (!speed) return null;
  return (
    <g
      transform={`translate(${x} ${y}) scale(${Math.sign(speed)} 1)`}
      fill="none"
      stroke="#ffe69f"
      strokeWidth="2"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <path d={`M0 0 H${width} l-6 -4 m6 4 l-6 4`} />
    </g>
  );
}

function Sample({
  uid,
  x,
  single,
  recoil,
  joined,
  angle,
}: {
  uid: string;
  x: number;
  single: number;
  recoil: number;
  joined: number;
  angle: number;
}) {
  const points = cluster.map((p, i) => ({
    x: p.x + x + recoil / 4 + recoil * Math.cos((i * Math.PI) / 2),
    y: p.y + 98 + recoil * Math.sin((i * Math.PI) / 2),
    angle: p.angle + recoil * 4,
  }));
  const visitor = { x: single, y: 98, angle };
  return (
    <g>
      {points.map((p, i) => (
        <Bond key={i} a={p} b={points[(i + 1) % 4]} opacity={0.9} />
      ))}
      <Bond a={visitor} b={points[0]} opacity={joined} />
      {points.map((p, i) => (
        <WaterGlyph key={i} uid={uid} {...p} size={1.44} />
      ))}
      <WaterGlyph uid={uid} {...visitor} size={1.44} />
    </g>
  );
}

function Condensation({ t, uid }: Scene) {
  const zoom = smooth(t, 0.775, 0.98);
  const incoming = encounter(0);
  const heat = smooth(t, 0, 0.06) * (1 - smooth(t, 0.18, 0.42));
  const points = coolingSample(t);
  const links = [
    [1, 2],
    [2, 5],
    [5, 4],
    [4, 1],
    [0, 1],
    [3, 4],
    [6, 3],
    [4, 7],
    [7, 8],
    [8, 5],
    [3, 0],
  ];
  return (
    <g>
      <ellipse
        cx="180"
        cy="100"
        rx="167"
        ry="96"
        opacity={0.33 * (1 - smooth(t, 0, 0.1))}
        fill={`url(#${uid}-aura)`}
      />
      <ellipse
        cx="176"
        cy="101"
        rx="90"
        ry="76"
        fill={`url(#${uid}-dew)`}
        opacity={smooth(t, 0.27, 0.6) * (1 - zoom)}
      />
      <ellipse
        cx={incoming.cluster}
        cy="98"
        rx="56"
        ry="54"
        fill={`url(#${uid}-dew)`}
        opacity={zoom * 0.75}
      />
      {links.map(([a, b], i) => {
        const together =
          1 -
          smooth(
            Math.hypot(points[a].x - points[b].x, points[a].y - points[b].y),
            36,
            50,
          );
        const light = 0.56 + 0.42 * Math.cos(t * 48 + i * 1.7);
        return (
          <Bond
            key={i}
            a={points[a]}
            b={points[b]}
            opacity={mix(together * light, i < 4 ? 0.9 : 0, zoom)}
          />
        );
      })}
      <Release x={190} y={94} phase={ramp(t, 0.414, 0.59)} />
      <Release x={165} y={110} phase={ramp(t, 0.558, 0.76)} />
      {points.map((p, i) => {
        const hero = neighbors.includes(i);
        return (
          <g key={i} opacity={hero ? 1 : 1 - smooth(t, 0.774, 0.89)}>
            <g
              opacity={heat * 0.65}
              transform={`translate(${p.x} ${p.y}) rotate(${p.heading})`}
              strokeLinecap="round"
              stroke={warm}
              strokeWidth="1.35"
            >
              <path d="M-19 0 h-10 M-19 5 h-5" />
            </g>
            <WaterGlyph uid={uid} {...p} size={mix(1.18, 1.44, zoom)} />
          </g>
        );
      })}
      {zoom > 0 && (
        <g opacity={zoom}>
          <WaterGlyph
            uid={uid}
            x={mix(-20, incoming.single, zoom)}
            y={98}
            angle={8}
            size={1.44}
          />
          <Velocity x={incoming.single} y={43} speed={incoming.speed} />
          <g fontSize="13" fill="#dbeaf8" textAnchor="middle">
            <text x={incoming.single} y="161">
              H₂O
            </text>
            <text x={incoming.cluster} y="161">
              4 H₂O
            </text>
          </g>
        </g>
      )}
    </g>
  );
}

// Shift from molecular encounters to the larger environment of icy dust.
// This camera move illustrates a change of scale, not a single growth law.
function Collision({ t, uid }: Scene) {
  const { single, cluster: x, capture, time, speed, bulkSpeed } = encounter(t);
  const after = Math.max(0, time);
  const shake = capture ? Math.sin(after * 1.48) * Math.exp(-after * 0.1) : 0;
  const joined = capture ? smooth(time, 0, 4) : 0;
  const guide = 1 - smooth(t, 0.66, 0.73);
  const reset = 1 - 0.86 * (smooth(t, 0.31, 0.338) - smooth(t, 0.338, 0.36));
  const pullback = smooth(t, 0.725, 0.955);
  const focus = x - 10;
  const size = 1 - 0.92 * pullback;

  return (
    <g>
      {t > 0.725 && (
        <g opacity={pullback}>
          <CosmicBuild uid={uid + '-disk'} level={7} t={(t - 1) * 0.64} />
        </g>
      )}
      <g
        opacity={reset * (1 - smooth(t, 0.915, 0.99))}
        transform={`translate(${mix(focus, 290, pullback)} ${98 - 42 * pullback}) scale(${size}) translate(${-focus} -98)`}
      >
        <ellipse
          cx={x}
          cy="98"
          rx={56 + 16 * joined}
          ry="54"
          fill={`url(#${uid}-dew)`}
          opacity=".75"
        />
        <g opacity={guide}>
          <path
            stroke="#9edcff"
            strokeDasharray="1 6"
            strokeLinecap="round"
            opacity=".38"
            d="M20 98H340"
          />
          <Velocity x={joined > 0 ? focus - 8 : single} y={43} speed={speed} />
          {!capture && <Velocity x={x} y={43} speed={bulkSpeed} />}
        </g>
        <Sample
          uid={uid}
          x={x}
          single={single - shake * 2}
          recoil={shake * 2}
          joined={joined}
          angle={8 + shake * 12}
        />
        {capture && <Release x={x - 18} y={98} phase={ramp(time, 0, 22)} />}
        <g fontSize="13" fill="#dbeaf8" textAnchor="middle" opacity={guide}>
          {joined > 0 ? (
            <text x={focus} y="161">
              5 H₂O
            </text>
          ) : (
            <>
              <text x={single} y="161">
                H₂O
              </text>
              <text x={x} y="161">
                4 H₂O
              </text>
            </>
          )}
        </g>
      </g>
    </g>
  );
}

export function WaterBuild({ level, t, uid }: Scene & { level: number }) {
  const warmVapor =
    level === 5 ? smooth(t, 0, 0.08) * (1 - smooth(t, 0.13, 0.61)) : 0;
  return (
    <g>
      <WaterPaint uid={uid} />
      <defs>
        <radialGradient id={uid + '-dew'}>
          <stop stopColor="#548edd" stopOpacity=".21" />
          <stop offset=".69" stopColor={cool} stopOpacity=".14" />
          <stop offset="1" stopColor={cool} stopOpacity="0" />
        </radialGradient>
        <radialGradient id={uid + '-temperature'}>
          <stop stopColor={warm} stopOpacity=".02" />
          <stop offset="1" stopColor={warm} stopOpacity=".14" />
        </radialGradient>
      </defs>
      {warmVapor > 0 && (
        <rect
          width="360"
          height="196"
          fill={`url(#${uid}-temperature)`}
          opacity={warmVapor}
        />
      )}
      {level === 5 ? (
        <Condensation t={t} uid={uid} />
      ) : (
        <Collision t={t} uid={uid} />
      )}
    </g>
  );
}
