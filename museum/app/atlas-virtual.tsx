// The Mass exhibit uses independent gold marks for BHSM's proposed field.
// Their positions and pulse lengths are graphic choices, without physical units.
const gold = '#ffc277';

function FieldMark({
  x,
  y,
  strength,
  ripple,
}: {
  x: number;
  y: number;
  strength: number;
  ripple?: number;
}) {
  const r = 1 + strength * (ripple ? 1.85 : 0.92);
  return (
    <g transform={`translate(${x} ${y})`} opacity={strength}>
      {ripple && (
        <ellipse
          rx={ripple}
          ry={ripple * 0.63}
          fill="none"
          stroke={gold}
          strokeWidth="1.2"
          opacity=".74"
        />
      )}
      <circle r={r * 3.55} fill={gold} opacity=".1" />
      <circle r={r * 1.95} fill={gold} opacity=".27" />
      <circle r={r} fill="#ffdc92" stroke="#fff6cd" strokeWidth=".65" />
    </g>
  );
}

// The static atlas and the poster leave space for the three family ports.
const band = [
  [133, -8, 0.8],
  [160, 14, 0.6],
  [169, -12, 0.94],
  [179, 5, 0.72],
  [197, -4, 1, 10],
  [205, 12, 0.64],
  [215, -13, 0.68],
  [221, 5, 0.9],
  [253, -15, 0.57],
  [263, 8, 0.8],
  [271, -8, 0.73],
  [287, 4, 1, 11],
  [299, -14, 0.74],
  [307, 12, 0.89],
  [317, -5, 0.8],
  [343, 9, 0.72],
] as const;

export function VirtualFieldBand({ y }: { y: number }) {
  return (
    <g transform={`translate(0 ${y})`} data-virtual-field="band" stroke="none">
      {band.map(([x, dy, strength, ripple]) => (
        <FieldMark key={x} x={x} y={dy} strength={strength} ripple={ripple} />
      ))}
    </g>
  );
}

// A fixed distribution lets scrubbing, pausing and replay reproduce every frame.
const field = Array.from({ length: 116 }, (_, i) => {
  const a = 2.399963 * i;
  const distance = Math.sqrt((i + 1) / 116);
  return {
    x: 152 * distance * Math.cos(a),
    y: 76 * distance * Math.sin(a),
    phase: (i * 0.41421356) % 1,
    period: 1.75 + (i % 7) * 0.23,
  };
});

export function VirtualField({ t }: { t: number }) {
  return (
    <g data-virtual-field="detail">
      {field.map(({ x, y, phase, period }, i) => {
        const age = (phase + (10 * t) / period) % 1;
        if (age >= 0.52) return null;
        const amplitude = Math.sin((Math.PI * age) / 0.52);
        const angle = phase * 2 * Math.PI + age * 3;
        return (
          <FieldMark
            key={i}
            x={x + 3 * Math.sin(angle)}
            y={y + 2 * Math.cos(angle)}
            strength={amplitude ** 1.4}
            ripple={i % 5 === 0 ? 5 + age * 22 : undefined}
          />
        );
      })}
    </g>
  );
}

export function VirtualFieldCloseup() {
  return (
    <g transform="translate(160 80) scale(.9)">
      {[-1, 1].map((side) => (
        <g
          key={side}
          transform={`translate(${side * 36} 0)`}
          stroke={side < 0 ? '#71e5eb' : '#ff968a'}
          fill="none"
        >
          {Array.from({ length: 19 }, (_, i) => (
            <ellipse
              key={i}
              rx={(i + 1) * 6.7}
              ry={(i + 1) * 4.15}
              opacity={0.48 - 0.017 * i}
            />
          ))}
        </g>
      ))}
      <VirtualField t={0.14} />
    </g>
  );
}
