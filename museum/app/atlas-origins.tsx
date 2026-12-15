import { coreFrame, fieldSpacing, surfaceRipple } from '../lib/atlas-surface';
import { VirtualField } from './atlas-virtual';

// The first two slices share a wave field. Their boundary frames coincide.
// These are changes of representation, with no microscopic time or length scale.
type Scene = { t: number; uid: string };

const cyan = '#71e5eb';
const amber = '#ffbc77';
const coral = '#ff968a';
const families = [
  { color: cyan, numeral: 'I', symbols: ['u', 'd', 'e', 'νe'] },
  { color: amber, numeral: 'II', symbols: ['c', 's', 'μ', 'νμ'] },
  { color: '#d1b8ff', numeral: 'III', symbols: ['t', 'b', 'τ', 'ντ'] },
];

function ease(start: number, end: number, t: number) {
  const p = Math.min(1, Math.max(0, (t - start) / (end - start)));
  return p * p * (3 - 2 * p);
}

function Light({
  uid,
  color,
  radius,
}: {
  uid: string;
  color: string;
  radius: number;
}) {
  return <circle r={radius} fill={`url(#${uid}-light-${color.slice(1)})`} />;
}

function Core({ t, uid }: Scene) {
  const { radius, offset, tilt, phase, height, field } = coreFrame(t);
  const white = (1 - ease(0.83, 0.963, t)) ** 3;
  const waves = Array.from({ length: 8 }, (_, i) => {
    const distance = (i + phase) * 3 * fieldSpacing;
    return {
      crest: surfaceRipple(radius, offset, distance),
      glint: surfaceRipple(radius, offset, distance + 1.7),
      opacity: ease(0, 9, distance) * (1 - ease(72, 134, distance)),
    };
  });
  return (
    <>
      {field < 1 && (
        <g transform="translate(180 98)">
          <defs>
            <radialGradient id={`${uid}-pearl`} cx=".38" cy=".31" r=".72">
              <stop stopColor="#fff" />
              <stop offset=".49" stopColor="#fdfefe" />
              <stop offset=".78" stopColor="#eaf4ff" />
              <stop offset=".93" stopColor="#bad3ed" />
              <stop offset="1" stopColor="#edfaff" />
            </radialGradient>
            <radialGradient id={`${uid}-rim`}>
              <stop offset=".78" stopColor="#fff" stopOpacity="0" />
              <stop offset=".96" stopColor="#edf7ff" stopOpacity=".31" />
              <stop offset="1" stopColor="#fff" stopOpacity=".93" />
            </radialGradient>
            <radialGradient id={`${uid}-aura`}>
              <stop offset=".57" stopColor="#d9f3ff" stopOpacity=".43" />
              <stop offset=".72" stopColor="#93c4ff" stopOpacity=".14" />
              <stop offset="1" stopColor="#7daaff" stopOpacity="0" />
            </radialGradient>
            <radialGradient id={`${uid}-depth`}>
              <stop stopColor="#16517a" />
              <stop offset=".65" stopColor="#0f284c" />
              <stop offset="1" stopColor="#061122" stopOpacity="0" />
            </radialGradient>
            <clipPath id={`${uid}-surface`}>
              <circle r={radius} />
            </clipPath>
          </defs>
          <circle
            r="195"
            fill={`url(#${uid}-depth)`}
            opacity={(1 - white) * (1 - field)}
          />
          <g opacity={white}>
            <circle r={radius * 1.62} fill={`url(#${uid}-aura)`} />
            <circle r={radius} fill={`url(#${uid}-pearl)`} />
          </g>
          <g clipPath={`url(#${uid}-surface)`} opacity={1 - field}>
            <g transform={`scale(1 ${height}) rotate(${tilt})`} fill="none">
              {[-1, 1].map((side) => (
                <g
                  key={side}
                  transform={`scale(${side} 1)`}
                  stroke={side < 0 ? '#008dbd' : '#ef5364'}
                >
                  {waves.map(({ crest, glint, opacity }, i) => (
                    <g key={i} opacity={opacity}>
                      <path d={crest} strokeWidth="6" strokeOpacity=".13" />
                      <path d={crest} strokeWidth="2.8" strokeOpacity=".31" />
                      <path d={crest} strokeWidth="1.32" strokeOpacity=".93" />
                      <path
                        d={glint}
                        stroke="#fff"
                        strokeWidth=".98"
                        strokeOpacity=".95"
                      />
                    </g>
                  ))}
                  <circle cx={offset} r="4" strokeWidth="2.7" opacity=".24" />
                  <circle cx={offset} r="1.8" strokeWidth="1.6" fill="#fff" />
                </g>
              ))}
            </g>
          </g>
          <circle
            r={radius}
            fill={`url(#${uid}-rim)`}
            stroke="white"
            opacity={white}
          />
        </g>
      )}
      {field > 0 && (
        <g opacity={field}>
          <WaveField t={t} uid={uid} />
        </g>
      )}
    </>
  );
}

function WaveField({ t, uid }: Scene) {
  const offset = 43 - 21 * ease(1, 1.34, t);
  const phase = (t * 10) % 1;
  // Concentric wavefronts are foreshortened by the same projection.
  // Their common crests lie on the perpendicular bisector.
  const radii = Array.from(
    { length: 22 },
    (_, i) => (i + phase) * fieldSpacing,
  );
  return (
    <g transform="translate(180 98)">
      {[-1, 1].map((side) => {
        const color = side < 0 ? cyan : coral;
        return (
          <g key={side} transform={`translate(${side * offset} 0)`}>
            <Light uid={uid} color={color} radius={36} />
            {radii.map((r, i) => (
              <ellipse
                key={i}
                rx={r}
                ry={r * 0.64}
                fill="none"
                stroke={color}
                strokeWidth="1.12"
                opacity={
                  ease(0, 10, r) *
                  (1 - ease(94, 133, r)) *
                  (1 - ease(127, 140, r)) *
                  (0.65 + 0.23 * Math.cos(r * 0.19 - t * 11))
                }
              />
            ))}
            <circle r={3.5 + Math.sin(t * 24) * 0.7} fill="#efffff" />
          </g>
        );
      })}
      <g opacity=".92">
        {radii.map((r, i) => {
          if (r <= offset) return null;
          const h = 0.64 * Math.sqrt(r * r - offset * offset);
          return (
            <path
              key={i}
              d={`M0 ${h}h.01 M0 ${-h}h.01`}
              stroke="#fff1d4"
              strokeWidth="2.5"
              strokeLinecap="round"
              opacity={ease(offset, offset + 6, r) * (1 - ease(85, 124, r))}
            />
          );
        })}
      </g>
    </g>
  );
}

function Generations({ t, uid }: Scene) {
  const gather = ease(0.13, 0.45, t);
  const rootY = 98 + 68 * gather;
  const route = ease(0.24, 0.56, t);
  const show = ease(0.56, 0.73, t);
  const height = (112 - 70 * show) * route;
  const y = rootY - height;
  return (
    <g>
      <g
        transform={`translate(180 ${rootY}) scale(${1 - 0.35 * gather} ${1 - 0.68 * gather}) translate(-180 -98)`}
        opacity={1 - 0.72 * gather}
      >
        <WaveField t={1 + Math.min(0.66, t)} uid={uid} />
        {t > 0 && t < 0.36 && (
          <g
            transform="translate(180 98)"
            opacity={ease(0, 0.05, t) * (1 - ease(0.25, 0.36, t))}
          >
            <VirtualField t={t} />
          </g>
        )}
      </g>
      {families.map(({ color, numeral, symbols }, i) => {
        const x = 180 + (i - 1) * 115 * route;
        const trace = `M180 ${rootY} C180 ${rootY - height * 0.75} ${x} ${y + height * 0.75} ${x} ${y}`;
        return (
          <g key={numeral} opacity={ease(0.26, 0.35, t)}>
            <path
              d={trace}
              fill="none"
              stroke={color}
              strokeWidth="6"
              strokeOpacity=".14"
            />
            <path d={trace} fill="none" stroke={color} strokeWidth="1.9" />
            <g
              transform={`translate(${x} 12) scale(1 ${(y - 12) / 112})`}
              opacity={show}
            >
              <rect
                x="-49"
                width="98"
                height="112"
                rx="16"
                fill="#0b1928"
                stroke={color}
              />
              <rect
                x="-48"
                y="1"
                width="96"
                height="110"
                rx="15"
                fill={color}
                opacity=".06"
              />
              <text
                y="24"
                textAnchor="middle"
                fontSize="15"
                fill={color}
                fontWeight="600"
              >
                {numeral}
              </text>
              {symbols.map((symbol, j) => {
                const row = Math.floor(j / 2);
                const appear = ease(0.62 + row * 0.1, 0.81 + row * 0.1, t);
                return (
                  <g
                    key={symbol}
                    transform={`translate(${j % 2 ? 21 : -21} ${48 + row * 38 + 7 * (1 - appear)})`}
                    opacity={appear}
                  >
                    <circle
                      r="16"
                      stroke={color}
                      strokeOpacity=".38"
                      fill={color}
                      fillOpacity=".08"
                    />
                    <text
                      y="5.5"
                      fontSize="16"
                      fontWeight="550"
                      textAnchor="middle"
                      fill="#f4fbff"
                    >
                      {symbol}
                    </text>
                  </g>
                );
              })}
            </g>
            <g transform={`translate(${x} ${y})`}>
              <Light uid={uid} color={color} radius={17} />
              <circle r="3.2" fill={color} stroke="#fff" strokeWidth=".7" />
            </g>
          </g>
        );
      })}
      <g transform={`translate(180 ${rootY})`} opacity={gather}>
        <Light uid={uid} color={amber} radius={20} />
        <circle r="4" fill="#fff9dc" />
      </g>
    </g>
  );
}

// A stippled density cloud, not a classical electron orbit. Keep the dots
// deterministic so seeking to the same time always reveals the same state.
const cloud = Array.from({ length: 148 }, (_, i) => {
  const a = i * 2.39996;
  const r = 8 + 78 * (i / 148) ** 1.55;
  return `M${(r * Math.cos(a)).toFixed(1)} ${(r * Math.sin(a)).toFixed(1)}h.01`;
}).join('');

function Hydrogen({ t, uid }: Scene) {
  const bind = ease(0.12, 0.52, t);
  const proton = ease(0.44, 0.58, t);
  const capture = ease(0.63, 0.82, t);
  const tile = ease(0.76, 0.94, t);
  const scale = 1 - 0.32 * bind;
  return (
    <g>
      <g transform="translate(132 98)">
        <g opacity={capture}>
          <circle r="93" fill={`url(#${uid}-cloud)`} />
          <path
            d={cloud}
            stroke="#b8f3ff"
            strokeWidth="1.7"
            strokeLinecap="round"
            opacity=".56"
          />
        </g>
        <g transform={`scale(${scale})`} opacity={1 - proton}>
          <Light uid={uid} color={amber} radius={105} />
          <circle
            r="79"
            fill={amber}
            fillOpacity=".07"
            stroke={amber}
            strokeOpacity=".65"
          />
          <circle r="83" fill="none" stroke={amber} strokeOpacity=".28" />
          <g transform={`rotate(${8 * Math.sin(10 * t)})`}>
            {[0, 120, 240].map((angle, i) => {
              const bend = 8 * Math.sin(t * 15 + i * 2);
              return (
                <g key={angle} transform={`rotate(${angle})`}>
                  {[-1, 0, 1].map((k) => (
                    <path
                      key={k}
                      d={`M0 45 Q${20 + k * 12 + bend} ${12 + k * 9 + bend} -39 -22`}
                      stroke={amber}
                      fill="none"
                      strokeOpacity={k === 0 ? 0.88 : 0.44}
                      strokeWidth={k === 0 ? 2 : 1}
                    />
                  ))}
                </g>
              );
            })}
            {[0, 120, 240].map((angle, i) => {
              const color = i === 0 ? coral : cyan;
              return (
                <g key={angle} transform={`rotate(${angle})`}>
                  <g
                    transform={`translate(0 45) rotate(${-angle - 8 * Math.sin(10 * t)})`}
                  >
                    <circle
                      r="20"
                      fill="#102337"
                      stroke={color}
                      strokeWidth="1.6"
                    />
                    <Light uid={uid} color={color} radius={20} />
                    <text
                      textAnchor="middle"
                      y="7"
                      fontSize="23"
                      fontWeight="600"
                      fill="#fff"
                    >
                      {i === 0 ? 'd' : 'u'}
                    </text>
                  </g>
                </g>
              );
            })}
          </g>
        </g>
        <g opacity={proton}>
          <Light uid={uid} color={amber} radius={53} />
          <circle
            r={27 - 10 * capture}
            fill={`url(#${uid}-gold)`}
            stroke={amber}
          />
          <text
            y="5"
            fill="#301808"
            fontWeight="700"
            fontSize="17"
            textAnchor="middle"
          >
            p⁺
          </text>
        </g>
      </g>
      <g
        transform={`translate(${288 - 114 * capture} ${92 - 18 * Math.sin(t * 5) + 14 * capture})`}
        opacity={1 - capture}
      >
        <Light uid={uid} color={cyan} radius={38} />
        <circle r="16" fill="#153647" stroke={cyan} strokeWidth="1.2" />
        <text
          y="5"
          fill="#eeffff"
          fontWeight="600"
          fontSize="18"
          textAnchor="middle"
        >
          e⁻
        </text>
      </g>
      <g
        transform={`translate(284 98) scale(${0.7 + 0.3 * tile})`}
        opacity={tile}
      >
        <rect
          x="-41"
          y="-48"
          width="82"
          height="96"
          rx="9"
          fill="#201d3a"
          stroke="#bda7f5"
          strokeWidth="1.6"
        />
        <text x="-29" y="-25" fill="#d1b8ff" fontSize="16">
          1
        </text>
        <text
          textAnchor="middle"
          y="21"
          fill="#f7edff"
          fontSize="45"
          fontWeight="600"
        >
          H
        </text>
      </g>
    </g>
  );
}

export function OriginBuild({ level, t, uid }: Scene & { level: number }) {
  return (
    <g>
      <defs>
        {[cyan, amber, coral, families[2].color].map((color) => (
          <radialGradient key={color} id={`${uid}-light-${color.slice(1)}`}>
            <stop stopColor={color} stopOpacity=".64" />
            <stop offset="1" stopColor={color} stopOpacity="0" />
          </radialGradient>
        ))}
        <radialGradient id={`${uid}-gold`} cx=".38" cy=".32" r=".7">
          <stop stopColor="#fffeee" />
          <stop offset=".36" stopColor="#ffdb93" />
          <stop offset=".74" stopColor="#f59847" />
          <stop offset="1" stopColor="#913619" />
        </radialGradient>
        <radialGradient id={`${uid}-cloud`}>
          <stop stopColor="#c0f7ff" stopOpacity=".91" />
          <stop offset=".48" stopColor="#55ccff" stopOpacity=".52" />
          <stop offset=".78" stopColor="#486ce6" stopOpacity=".22" />
          <stop offset="1" stopColor="#485feb" stopOpacity="0" />
        </radialGradient>
      </defs>
      {level === 0 ? (
        <Core t={t} uid={uid} />
      ) : level === 1 ? (
        <Generations t={t} uid={uid} />
      ) : (
        <Hydrogen t={t} uid={uid} />
      )}
    </g>
  );
}
