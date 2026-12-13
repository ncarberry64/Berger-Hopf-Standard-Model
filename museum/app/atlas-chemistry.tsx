import { gasAt } from '../lib/atlas-water';
import { HydrogenPlasma } from './atlas-plasma';
type Point = { x: number; y: number };
type Frame = { uid: string; t: number };

function ease(t: number, a: number, b: number) {
  const u = Math.min(1, Math.max(0, (t - a) / (b - a)));
  return u * u * (3 - 2 * u);
}

export function WaterPaint({ uid }: { uid: string }) {
  return (
    <defs>
      <radialGradient id={uid + '-oxygen'} cx=".32" cy=".24" r=".8">
        <stop stopColor="#ffded2" />
        <stop offset=".25" stopColor="#ff927b" />
        <stop offset=".57" stopColor="#ef5d4c" />
        <stop offset=".87" stopColor="#952038" />
        <stop offset="1" stopColor="#e06c75" />
      </radialGradient>
      <radialGradient id={uid + '-hydrogen'} cx=".31" cy=".22" r=".82">
        <stop stopColor="white" />
        <stop offset=".42" stopColor="#deeffc" />
        <stop offset=".8" stopColor="#6dabce" />
        <stop offset=".94" stopColor="#3685b4" />
        <stop offset="1" stopColor="#abe5ff" />
      </radialGradient>
      <radialGradient id={uid + '-aura'}>
        <stop stopColor="#76d2ff" stopOpacity=".25" />
        <stop offset="1" stopColor="#76d2ff" stopOpacity="0" />
      </radialGradient>
    </defs>
  );
}

function Atom({
  uid,
  x,
  y,
  r,
  oxygen = false,
  letters = 0,
}: Point & { uid: string; r: number; oxygen?: boolean; letters?: number }) {
  return (
    <g transform={`translate(${x} ${y}) scale(${r})`}>
      <circle
        r="1"
        fill={`url(#${uid}-${oxygen ? 'oxygen' : 'hydrogen'})`}
        stroke={oxygen ? '#ffaf9b' : '#aee4ff'}
        strokeWidth=".035"
      />
      <ellipse
        cx="-.34"
        cy="-.54"
        rx=".27"
        ry=".105"
        fill="#fff"
        opacity=".58"
        transform="rotate(-30 -.34 -.54)"
      />
      <path
        d="M-.77 .44 Q-.45 .94 .19 .87"
        fill="none"
        stroke="#a1ceff"
        strokeWidth=".05"
        opacity=".45"
      />
      {letters > 0 && (
        <text
          textAnchor="middle"
          fontSize=".85"
          y=".31"
          fontWeight="600"
          fill={oxygen ? '#641c26' : '#114868'}
          opacity={letters}
        >
          {oxygen ? 'O' : 'H'}
        </text>
      )}
    </g>
  );
}

function Triad({
  uid,
  oxygen,
  hydrogens,
  size,
  bonds = 1,
  letters = 0,
}: {
  uid: string;
  oxygen: Point;
  hydrogens: Point[];
  size: number;
  bonds?: number;
  letters?: number;
}) {
  return (
    <g>
      {bonds > 0 &&
        hydrogens.map(({ x, y }, i) => (
          <g key={i} opacity={bonds}>
            <path
              d={`M${x} ${y} L${oxygen.x} ${oxygen.y}`}
              stroke="#467e9d"
              strokeWidth={size * 3.7}
            />
            <path
              d={`M${x} ${y} L${oxygen.x} ${oxygen.y}`}
              stroke="#d4f6ff"
              strokeWidth={size * 1.5}
              transform={`translate(0 ${-0.65 * size})`}
            />
          </g>
        ))}
      <Atom uid={uid} {...oxygen} r={7.3 * size} oxygen letters={letters} />
      {hydrogens.map((h, i) => (
        <Atom key={i} uid={uid} {...h} r={4.1 * size} letters={letters} />
      ))}
    </g>
  );
}

// Rotate the bond directions, keeping the light source still.
export function WaterGlyph({
  uid,
  x,
  y,
  size = 1,
  angle = 0,
}: Point & { uid: string; size?: number; angle?: number }) {
  const a = (angle * Math.PI) / 180;
  const hydrogens = [-10, 10].map((dx) => ({
    x: x + size * (dx * Math.cos(a) + 7.7 * Math.sin(a)),
    y: y + size * (dx * Math.sin(a) - 7.7 * Math.cos(a)),
  }));
  return (
    <Triad uid={uid} oxygen={{ x, y }} hydrogens={hydrogens} size={size} />
  );
}

function cell(column: number, period: number) {
  return { x: 22.75 + 18.5 * column, y: 18.5 * period + 18 };
}
const H = cell(0, 0);
const O = cell(15, 1);

// Group the inactive element tiles into paths, keeping the two source
// positions separate so they can glow independently as each atom appears.
function periodicBlocks() {
  const paths = ['', '', '', ''];
  for (let row = 0; row < 9; row++) {
    for (let col = 0; col < 18; col++) {
      if (row === 0 && col !== 17) continue;
      if ((row === 1 || row === 2) && col > 1 && col < 12) continue;
      if (row === 1 && col === 15) continue;
      if (row >= 7 && (col < 3 || col > 16)) continue;
      const { x, y } = cell(col, row < 7 ? row : row + 0.6);
      const block = row >= 7 ? 3 : col < 2 ? 0 : col >= 12 ? 2 : 1;
      paths[block] += `M${x - 7.7} ${y - 7.7}h15.4v15.4h-15.4Z`;
    }
  }
  return paths;
}
const blocks = periodicBlocks();
const size = 7.5;
const center = { x: 180, y: 115 };

function AssembleWater({ uid, t }: Frame) {
  const leave = ease(t, 0.27, 0.55);
  const bond = ease(t, 0.57, 0.86);
  const moveO = ease(t, 0.26, 0.54);
  const oxygen = {
    x: O.x + (center.x - O.x) * moveO,
    y: O.y + (135 - O.y) * moveO - 20 * bond,
  };
  const hydrogens = [-1, 1].map((sign, i) => {
    const u = ease(t, 0.15 + i * 0.15, 0.45 + i * 0.1);
    return {
      x: H.x + (180 + sign * 127 - H.x) * u - sign * (127 - size * 10) * bond,
      y:
        H.y +
        (60 - H.y) * u -
        sign * 11 * Math.sin(Math.PI * u) +
        (center.y - 7.7 * size - 60) * bond,
    };
  });
  return (
    <g>
      <ellipse
        cx="180"
        cy="100"
        rx="167"
        ry="96"
        opacity={leave}
        fill={`url(#${uid}-aura)`}
      />
      {leave < 1 && (
        <g opacity={1 - leave}>
          {blocks.map((d, i) => (
            <path
              key={i}
              d={d}
              stroke={['#9dc4ff', '#b59af9', '#82dae5', '#ffa675'][i]}
              fill={['#9dc4ff', '#b59af9', '#82dae5', '#ffa675'][i]}
              strokeWidth=".6"
              fillOpacity=".24"
              strokeOpacity=".65"
              strokeLinejoin="round"
            />
          ))}
          {[H, O].map(({ x, y }, i) => {
            const glow = ease(t, i * 0.09, 0.14 + i * 0.09);
            const color = i ? '#ff937f' : '#bdecff';
            return (
              <g key={i} transform={`translate(${x} ${y})`}>
                <circle r={16 + 13 * glow} fill={`url(#${uid}-aura)`} />
                <circle
                  r={10 + 13 * glow}
                  fill="none"
                  stroke={color}
                  opacity={1 - glow}
                />
                <rect
                  x="-8"
                  y="-8"
                  width="16"
                  height="16"
                  fill={color}
                  rx="2"
                />
                <text
                  textAnchor="middle"
                  y="5"
                  fill="#0a1824"
                  fontWeight="700"
                  fontSize="14"
                >
                  {i ? 'O' : 'H'}
                </text>
              </g>
            );
          })}
        </g>
      )}
      {t > 0.15 && t < 0.57 && (
        <g opacity={ease(t, 0.15, 0.22)}>
          {hydrogens.map(({ x, y }, i) => (
            <g key={i} opacity={ease(t, 0.15 + i * 0.15, 0.22 + i * 0.15)}>
              <Atom
                uid={uid}
                x={x}
                y={y}
                r={
                  8 +
                  (4.1 * size - 8) * ease(t, 0.15 + i * 0.15, 0.47 + i * 0.1)
                }
                letters={1}
              />
            </g>
          ))}
          <g opacity={ease(t, 0.26, 0.35)}>
            <Atom
              uid={uid}
              {...oxygen}
              oxygen
              r={8 + (7.3 * size - 8) * ease(t, 0.26, 0.57)}
              letters={1}
            />
          </g>
        </g>
      )}
      {t >= 0.57 && (
        <Triad
          uid={uid}
          oxygen={oxygen}
          hydrogens={hydrogens}
          size={size}
          letters={1 - ease(t, 0.83, 0.97)}
          bonds={ease(t, 0.65, 0.83)}
        />
      )}
    </g>
  );
}

function WaterVapor({ t, uid }: Frame) {
  const backTime = t < 0.4 ? 8 - 12.5 * t * t : (1 - t) * 10;
  const zoom = ease(t, 0.045, 0.52);
  const release = ease(t, 0.34, 0.62);
  const magnification = (size / 1.18) ** (1 - zoom);
  const sample = gasAt(-backTime);
  const focus = sample[4];
  return (
    <g>
      <ellipse
        cx="180"
        cy="100"
        rx="167"
        ry="96"
        opacity={1 - 0.67 * zoom}
        fill={`url(#${uid}-aura)`}
      />
      {sample.map((p, i) => (
        <g key={i} opacity={i === 4 ? 1 : ease(t, 0.14, 0.3)}>
          <WaterGlyph
            uid={uid}
            x={
              180 + (p.x - focus.x + (focus.x - 180) * release) * magnification
            }
            y={
              115 -
              17 * zoom +
              (p.y - focus.y + (focus.y - 98) * release) * magnification
            }
            size={magnification * 1.18}
            angle={p.angle}
          />
        </g>
      ))}
    </g>
  );
}

// Pause the water scene behind a separate ionization example, then resume
// the same vapor trajectories so the next slice opens on the same sample.
function Molecules({ t, uid }: Frame) {
  const compare = ease(t, 0.345, 0.43) * (1 - ease(t, 0.8, 0.88));
  const waterTime = t > 0.8 ? 1 - (1 - t) / 0.63 : Math.min(0.43, t) / 0.63;
  return (
    <g>
      {compare < 1 && (
        <g opacity={1 - compare}>
          <WaterVapor uid={uid} t={waterTime} />
        </g>
      )}
      {compare > 0 && (
        <g
          opacity={ease(compare, 0, 0.2)}
          transform={`translate(180 98) scale(${0.4 + 0.6 * compare}) translate(-180 -98)`}
        >
          <HydrogenPlasma uid={uid} t={t} />
        </g>
      )}
    </g>
  );
}

export function ChemistryBuild({ level, t, uid }: Frame & { level: number }) {
  return (
    <g>
      <WaterPaint uid={uid} />
      {level === 3 ? (
        <AssembleWater uid={uid} t={t} />
      ) : (
        <Molecules uid={uid} t={t} />
      )}
    </g>
  );
}
