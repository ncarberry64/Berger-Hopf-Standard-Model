/* oxlint-disable jsx-a11y/prefer-tag-over-role -- The SVG is one accessible illustration. */
import {
  PARTICLE_CYCLE_SECONDS,
  PARTICLE_CYCLE_RATE,
  PARTICLE_SURFACE_Y,
  particleCycleFrame,
  particleSurfaceHeight,
  particleSurfacePoint,
  fluidCrestPoints,
  bubbleOutline,
  fluidCrestOutline,
  fluidCrestUpperPath,
} from '../lib/particle-cycle';
import {
  collisionEvent,
  collisionProductPath,
} from '../lib/particle-collision';

type Frame = ReturnType<typeof particleCycleFrame>;
type Body = Frame['parent'];
const DEPTH = 0.16;
const WATER_BOTTOM = 530;

/** A low camera angle compresses depth, while preserving the sampled wave height. */
function waterPoint(x: number, baseY: number, frame: Frame) {
  const point = particleSurfacePoint(x, baseY, frame);
  return {
    x: point.x,
    y: point.y - (baseY - PARTICLE_SURFACE_Y) * (1 - DEPTH),
  };
}
function visibleBody(body: Body) {
  const shift = (body.surfaceY - PARTICLE_SURFACE_Y) * (1 - DEPTH);
  return { ...body, y: body.y - shift, contactY: body.contactY - shift };
}
function pathThrough(points: { x: number; y: number }[]) {
  return points
    .map((p, i) => `${i ? 'L' : 'M'}${p.x.toFixed(2)} ${p.y.toFixed(2)}`)
    .join(' ');
}

/** The water boundary includes the actual gathering crest and its narrowing neck. */
function waterInterface(frame: Frame) {
  const points: { x: number; y: number }[] = [];
  if (frame.formation.active) {
    const crest = fluidCrestPoints(frame).map((point) => ({
      x: point.x + frame.parent.x,
      y: point.y + frame.parent.y,
    }));
    const left = crest[0].x;
    const right = crest.at(-1)!.x;
    for (let x = 55; x < left; x += 4)
      points.push(waterPoint(x, PARTICLE_SURFACE_Y, frame));
    let path = pathThrough(points);
    path += ` ${fluidCrestUpperPath(frame, true).replace(/^M/, 'L')}`;
    for (let x = right + 4; x <= 965; x += 4) {
      const point = waterPoint(x, PARTICLE_SURFACE_Y, frame);
      path += ` L${point.x.toFixed(2)} ${point.y.toFixed(2)}`;
    }
    return path;
  }
  for (let x = 55; x <= 965; x += 4)
    points.push(waterPoint(x, PARTICLE_SURFACE_Y, frame));
  return pathThrough(points);
}

/** Fine concentric fronts, flattened to the same low viewing angle as the water. */
function Ripple({
  x,
  y,
  radius,
  opacity = 1,
  frame,
  strength = 1,
}: {
  x: number;
  y: number;
  radius: number;
  opacity?: number;
  frame?: Frame;
  strength?: number;
}) {
  if (radius < 2 || opacity < 0.002) return null;
  const path = pathThrough(
    Array.from({ length: 73 }, (_, i) => {
      const angle = (i / 72) * Math.PI * 2;
      if (frame)
        return waterPoint(
          x + Math.cos(angle) * radius,
          y + Math.sin(angle) * radius * 0.29,
          frame,
        );
      return {
        x: x + Math.cos(angle) * radius,
        y: y + Math.sin(angle) * radius * 0.29 * DEPTH,
      };
    }),
  );
  return (
    <g fill="none" opacity={opacity}>
      <path
        d={path}
        stroke="#31576d"
        strokeWidth={2.8 * strength}
        opacity={Math.min(0.6, 0.34 * strength)}
        transform="translate(0 1.4)"
      />
      <path d={path} stroke="#ffffff" strokeWidth={1.1 * strength} opacity=".9" />
    </g>
  );
}
function SpreadingRipples({
  x,
  y,
  radius,
  opacity,
  frame,
  strength = 1,
}: {
  x: number;
  y: number;
  radius: number;
  opacity: number;
  frame: Frame;
  strength?: number;
}) {
  return (
    <g>
      {[0, 38, 76].map((offset, index) => (
        <Ripple
          key={index}
          x={x}
          y={y}
          radius={radius - offset}
          frame={frame}
          strength={strength}
          opacity={
            opacity *
            (1 - index * 0.17) *
            Math.min(1, Math.max(0, radius - offset) / 15)
          }
        />
      ))}
    </g>
  );
}

function Contact({
  body,
  frame,
  bodyId,
  opacity = body.opacity,
}: {
  body: Body;
  frame: Frame;
  bodyId: string;
  opacity?: number;
}) {
  if (opacity < 0.002) return null;
  const b = visibleBody(body);
  return (
    <g opacity={opacity}>
      {[0, 1, 2, 3].map((index) => {
        const progress =
          (frame.motionTime * 0.36 + index / 4 + body.seed * 0.11) % 1;
        const earlier = particleCycleFrame(
          Math.max(0, frame.t - progress / (PARTICLE_CYCLE_RATE * 0.18)),
        );
        const origin = visibleBody(
          bodyId === 'parent'
            ? earlier.parent
            : bodyId === 'incoming'
              ? earlier.incoming
              : earlier.daughters[Number(bodyId.split('-')[1])],
        );
        return (
          <Ripple
            key={index}
            x={origin.x}
            y={origin.contactY}
            radius={body.r * 0.6 + progress * 94}
            opacity={Math.sin(progress * Math.PI) * 0.45}
          />
        );
      })}
      <ellipse
        cx={b.x}
        cy={b.contactY + 2.4}
        rx={b.r * 0.7}
        ry={b.r * 0.08}
        fill="#5b7c92"
        opacity=".2"
      />
      <ellipse
        cx={b.x}
        cy={b.contactY + 0.8}
        rx={b.r * 0.46}
        ry={b.r * 0.06}
        fill="none"
        stroke="#25485f"
        strokeWidth="1.5"
        opacity=".55"
      />
      <ellipse
        cx={b.x}
        cy={b.contactY}
        rx={b.r * 0.62}
        ry={b.r * 0.07}
        fill="none"
        stroke="white"
        strokeWidth="1.2"
        opacity=".9"
      />
    </g>
  );
}

/** Thin transparent films: dark refracted rims, clear centers and crisp white glints. */
function Bubble({
  body,
  frame,
  id,
  formation = false,
  color,
}: {
  body: Body;
  frame: Frame;
  id: string;
  formation?: boolean;
  color: string;
}) {
  const opacity = formation ? frame.formation.visibility : body.opacity;
  if (opacity < 0.002) return null;
  const { x, y, r } = visibleBody(body);
  const outline = formation
    ? fluidCrestOutline(frame)
    : bubbleOutline(r, body.wobble, frame.motionTime, body.seed, body.squeeze);
  const edge = formation ? fluidCrestUpperPath(frame) : outline;
  const material = formation ? 0.3 + frame.formation.progress * 0.7 : 1;
  const opening = formation ? 0 : body.ruptureProgress;
  const holeRadius = r * opening * 2.7;
  const holeX = r * (body.seed % 2 ? 0.22 : -0.2);
  const holeY = -r * 0.48;
  const drift =
    Math.sin((frame.t / PARTICLE_CYCLE_SECONDS) * Math.PI * 4 + body.seed) *
    r *
    0.055;
  return (
    <g
      transform={`translate(${x} ${y})`}
      opacity={opacity}
      data-bubble-envelope={formation ? 'forming' : 'formed'}
    >
      <defs>
        <clipPath id={`${id}-shape`}>
          <path d={outline} />
        </clipPath>
        <mask
          id={`${id}-opening`}
          maskUnits="userSpaceOnUse"
          x={-r * 2}
          y={-r * 2}
          width={r * 4}
          height={r * 4}
        >
          <rect
            x={-r * 2}
            y={-r * 2}
            width={r * 4}
            height={r * 4}
            fill="white"
          />
          {opening > 0 && (
            <ellipse
              cx={holeX}
              cy={holeY}
              rx={holeRadius}
              ry={holeRadius * 0.94}
              fill="black"
            />
          )}
        </mask>
        <radialGradient id={`${id}-glass`} cx="44%" cy="40%" r="57%">
          <stop stopColor="#effaff" stopOpacity=".02" />
          <stop offset=".65" stopColor="#c8e7f5" stopOpacity=".06" />
          <stop offset=".84" stopColor="#bad7e7" stopOpacity=".28" />
          <stop offset=".94" stopColor="#33516b" stopOpacity=".7" />
          <stop offset="1" stopColor="#eaf7ff" stopOpacity=".94" />
        </radialGradient>
        <linearGradient id={`${id}-edge`} x1=".2" y1="0" x2=".8" y2="1">
          <stop stopColor="#8195a5" />
          <stop offset=".28" stopColor="#d3e7f5" />
          <stop offset=".54" stopColor="#29465e" />
          <stop offset=".8" stopColor="#4d6f87" />
          <stop offset="1" stopColor="#f7ffff" />
        </linearGradient>
        <linearGradient id={`${id}-refraction`} x1="0" y1="0" x2="0" y2="1">
          <stop stopColor="#e8f9ff" stopOpacity=".02" />
          <stop offset=".52" stopColor="#b8d9ec" stopOpacity=".04" />
          <stop offset=".71" stopColor="#25465e" stopOpacity=".48" />
          <stop offset=".76" stopColor="#e1f8ff" stopOpacity=".7" />
          <stop offset=".84" stopColor="#6d91ab" stopOpacity=".3" />
          <stop offset="1" stopColor="#e9fbff" stopOpacity=".06" />
        </linearGradient>
      </defs>
      <g mask={opening > 0 ? `url(#${id}-opening)` : undefined}>
        <path d={outline} fill={`url(#${id}-glass)`} />
        <g clipPath={`url(#${id}-shape)`}>
          <path
            d={outline}
            fill={`url(#${id}-refraction)`}
            opacity={material * 0.8}
          />
          <path
            d={`M${-r} ${r * 0.31 + drift} Q${-r * 0.1} ${r * 0.6 + drift} ${r} ${r * 0.21 - drift}`}
            fill="none"
            stroke="#f7fdff"
            strokeWidth={r * 0.09}
            opacity={0.68 * material}
          />
          <path
            d={`M${-r * 0.83} ${r * 0.27} Q${-r * 0.99} ${-r * 0.5} ${-r * 0.15} ${-r * 0.86}`}
            fill="none"
            stroke="white"
            strokeWidth={Math.max(1.8, r * 0.055)}
            strokeLinecap="round"
            opacity={0.9 * material}
          />
          <path
            d={`M${r * 0.53} ${-r * 0.74} Q${r * 0.95} ${-r * 0.42} ${r * 0.81} ${r * 0.18}`}
            fill="none"
            stroke="#ecfaff"
            strokeWidth={Math.max(1, r * 0.022)}
            strokeLinecap="round"
            opacity={0.85 * material}
          />
          <ellipse
            cx={-r * 0.44}
            cy={-r * 0.66}
            rx={r * 0.13}
            ry={r * 0.045}
            fill="white"
            opacity={material}
            transform={`rotate(-39 ${-r * 0.44} ${-r * 0.66})`}
          />
          <path
            d={outline}
            fill="none"
            stroke={color}
            strokeWidth="3"
            opacity=".18"
          />
        </g>
        <path
          d={edge}
          fill="none"
          stroke={`url(#${id}-edge)`}
          strokeWidth="1.15"
          opacity=".9"
        />
      </g>
      {opening > 0 && opening < 0.95 && (
        <g clipPath={`url(#${id}-shape)`} fill="none">
          <ellipse
            cx={holeX}
            cy={holeY}
            rx={holeRadius + 1.4}
            ry={(holeRadius + 1.4) * 0.94}
            stroke="#31516b"
            strokeWidth="2.2"
            opacity=".4"
          />
          <ellipse
            cx={holeX}
            cy={holeY}
            rx={holeRadius + 2}
            ry={(holeRadius + 2) * 0.94}
            stroke="white"
            strokeWidth="1.5"
          />
        </g>
      )}
    </g>
  );
}

/** Retracting film drains into the contact, leaving a traveling wave in the water. */
function RuptureRim({ body, color }: { body: Body; color: string }) {
  if (body.ruptureOpacity < 0.002) return null;
  const b = visibleBody(body);
  const spread = b.ruptureProgress;
  const width = b.r * (1 + spread * 1.4);
  const height = b.r * (1.1 - spread * 0.78);
  return (
    <g fill="none" strokeLinecap="round" opacity={b.ruptureOpacity}>
      {[-1, 1].map((side) => {
        const path = `M${b.x + side * width * 0.3} ${b.contactY - height} Q${b.x + side * width * 1.15} ${b.contactY - height * 0.78} ${b.x + side * width} ${b.contactY} Q${b.x + side * width * 0.76} ${b.contactY + width * 0.03} ${b.x + side * width * 0.42} ${b.contactY + width * 0.02}`;
        return (
          <g key={side}>
            <path d={path} stroke="#496e88" strokeWidth="1.8" opacity=".65" />
            <path d={path} stroke="white" strokeWidth=".8" />
            <path d={path} stroke={color} strokeWidth=".6" opacity=".45" />
          </g>
        );
      })}
    </g>
  );
}

/** Moving refracted light stays below the interface, never a grid drawn over it. */
function SurfaceFlow({ frame, prefix }: { frame: Frame; prefix: string }) {
  const phase = (frame.t / PARTICLE_CYCLE_SECONDS) * Math.PI * 2;
  return (
    <g data-water-flow="continuous" clipPath={`url(#${prefix}-water-clip)`}>
      {Array.from({ length: 10 }, (_, index) => {
        const centerX = 510 + Math.sin(phase + index * 2.399) * 410;
        const row = 350 + index * 19 + Math.sin(phase * 2 + index) * 7;
        const width = 110 + (index % 3) * 70;
        const points = Array.from({ length: 45 }, (_, sample) => {
          const u = sample / 44;
          const x = centerX + (u - 0.5) * width * 2;
          return {
            x,
            y:
              row +
              Math.sin(u * Math.PI * 1.4 + phase * 2 + index) * 7 -
              particleSurfaceHeight(x, row, frame) * 0.75,
          };
        });
        const path = pathThrough(points);
        return (
          <g
            key={index}
            opacity={0.12 + 0.07 * Math.sin(phase * 2 + index) ** 2}
          >
            <path
              d={path}
              fill="none"
              stroke="#fff"
              strokeWidth={3 + (index % 3) * 2}
              filter={`url(#${prefix}-soft)`}
            />
            <path d={path} fill="none" stroke="#d8f4ff" strokeWidth="1" />
          </g>
        );
      })}
    </g>
  );
}

export function LifecycleDrawing({
  seconds,
  prefix,
}: {
  seconds: number;
  prefix: string;
}) {
  const f = particleCycleFrame(seconds);
  const boundary = waterInterface(f);
  const waterShape = `${boundary} L965 ${WATER_BOTTOM} L55 ${WATER_BOTTOM}Z`;
  const surfaceY = (x: number, y = PARTICLE_SURFACE_Y) => waterPoint(x, y, f).y;
  const bodies = [
    {
      body: f.parent,
      id: 'parent',
      color: collisionEvent.incoming[0].color,
      formation: f.formation.active,
    },
    {
      body: f.incoming,
      id: 'incoming',
      color: collisionEvent.incoming[1].color,
      formation: false,
    },
    ...f.daughters.map((body, i) => ({
      body,
      id: `daughter-${i}`,
      color: collisionEvent.outgoing[i].color,
      formation: false,
    })),
  ].sort((a, b) => a.body.surfaceY - b.body.surfaceY);
  return (
    <svg
      viewBox="70 145 880 330"
      role="img"
      aria-labelledby={`${prefix}-title ${prefix}-description`}
    >
      <title
        id={`${prefix}-title`}
      >{`Particle lifecycle: ${f.phase.name.toLowerCase()}`}</title>
      <desc id={`${prefix}-description`}>
        A conceptual BHSM cycle shown across a clear, moving waterline.
        Overlapping ripples build an upright rogue wave. Its thickness gathers
        at the top, rounds into a transparent bulb, and pinches off with a short
        recoil and a spreading surface wave. This BHSM picture represents an
        electron, carried by pilot waves into an electron–positron collision.
        The scene reuses the museum’s selected ten-GeV two-body demonstration: a
        negative and a positive muon leave the encounter with conserved
        four-momentum. Incoming membranes rupture and reform as two irregular
        daughter envelopes. These wobble and pop in turn, sending ripples from
        their surface contacts. Ripples visualize proposed energy release in the
        BHSM picture; their amplitudes and the {PARTICLE_CYCLE_SECONDS}-second
        pace are illustrative, not a calibrated energy transfer or a physical
        muon-decay sequence.
      </desc>
      <defs>
        <linearGradient id={`${prefix}-air`} x1="0" y1="0" x2="0" y2="1">
          <stop stopColor="#ffffff" />
          <stop offset="1" stopColor="#edf8ff" />
        </linearGradient>
        <linearGradient
          id={`${prefix}-water`}
          gradientUnits="userSpaceOnUse"
          x1="0"
          y1="300"
          x2="0"
          y2={WATER_BOTTOM}
        >
          <stop stopColor="#f6fcff" />
          <stop offset=".23" stopColor="#d9f1ff" />
          <stop offset=".62" stopColor="#bce4fc" />
          <stop offset="1" stopColor="#91caf2" />
        </linearGradient>
        <linearGradient id={`${prefix}-water-edge`} x1="0" y1="0" x2="0" y2="1">
          <stop stopColor="#4b647a" />
          <stop offset=".45" stopColor="#a8c5d9" />
          <stop offset="1" stopColor="#faffff" />
        </linearGradient>
        <clipPath id={`${prefix}-water-clip`}>
          <path d={waterShape} />
        </clipPath>
        <filter
          id={`${prefix}-soft`}
          x="-10%"
          y="-70%"
          width="120%"
          height="240%"
        >
          <feGaussianBlur stdDeviation="3" />
        </filter>
      </defs>
      <rect
        x="70"
        y="145"
        width="880"
        height="330"
        fill={`url(#${prefix}-air)`}
      />
      <g transform="translate(0 -45)">
        <path
          d={waterShape}
          fill={`url(#${prefix}-water)`}
          data-water-interface="clear"
        />
        <SurfaceFlow frame={f} prefix={prefix} />
        <g clipPath={`url(#${prefix}-water-clip)`}>
          <path
            d={boundary}
            fill="none"
            stroke="#35546c"
            strokeWidth="15"
            opacity=".16"
            transform="translate(0 5)"
          />
          <path
            d={boundary}
            fill="none"
            stroke="#a8c6d9"
            strokeWidth="8"
            opacity=".65"
            transform="translate(0 3)"
          />
          <path
            d={boundary}
            fill="none"
            stroke="white"
            strokeWidth="2.2"
            transform="translate(0 5)"
            opacity=".92"
          />
          {bodies.map(({ body, id, formation }) => {
            const b = visibleBody(body);
            const opacity = formation ? f.formation.visibility : b.opacity;
            return (
              opacity > 0.002 && (
                <ellipse
                  key={`reflection-${id}`}
                  cx={b.x}
                  cy={b.contactY + b.r * 0.28}
                  rx={b.r * 0.69}
                  ry={b.r * 0.31}
                  fill="#88bad5"
                  stroke="white"
                  strokeWidth="1.4"
                  opacity={opacity * 0.12}
                  filter={`url(#${prefix}-soft)`}
                />
              )
            );
          })}
        </g>
        <path
          d={boundary}
          fill="none"
          stroke="#536d83"
          strokeWidth="2.2"
          opacity=".8"
        />
        <path
          d={boundary}
          fill="none"
          stroke="white"
          strokeWidth=".8"
          transform="translate(0 -1)"
          opacity=".95"
        />
        {[
          { x: 185, y: 312 },
          { x: 795, y: 363 },
        ].map((center, index) => (
          <g key={index}>
            {[0, 1, 2, 3].map((ring) => {
              const p =
                ((f.t / PARTICLE_CYCLE_SECONDS) * 3 + ring / 4 + index * 0.23) %
                1;
              return (
                <Ripple
                  key={ring}
                  x={center.x}
                  y={center.y}
                  radius={25 + p * 200}
                  opacity={Math.sin(p * Math.PI) * 0.15}
                  frame={f}
                />
              );
            })}
          </g>
        ))}
        <SpreadingRipples
          x={f.formation.pinchRipple.x}
          y={f.formation.pinchRipple.surfaceY}
          radius={f.formation.pinchRipple.radius}
          opacity={f.formation.pinchRipple.opacity}
          frame={f}
        />
        <SpreadingRipples
          x={f.impactRipple.x}
          y={f.impactRipple.surfaceY}
          radius={f.impactRipple.radius}
          opacity={f.impactRipple.opacity}
          frame={f}
          strength={1.45}
        />
        {f.eventReveal > 0 &&
          collisionEvent.outgoing.map((product, index) => {
            const path = pathThrough(
              collisionProductPath(index, f.eventReveal, f.eventVertex).map(
                (point) => waterPoint(point.x, point.surfaceY, f),
              ),
            );
            return (
              <g
                key={`event-track-${index}`}
                opacity={f.daughters[index].opacity}
                fill="none"
              >
                <path
                  d={path}
                  stroke="#527f99"
                  strokeWidth="3.4"
                  opacity=".15"
                />
                <path d={path} stroke="white" strokeWidth="1.5" opacity=".65" />
                <path
                  d={path}
                  stroke={product.color}
                  strokeWidth=".7"
                  opacity=".3"
                />
              </g>
            );
          })}
        {f.collisionBurst.opacity > 0.002 && (
          <g opacity={f.collisionBurst.opacity} fill="none">
            <ellipse
              cx={f.collisionBurst.x}
              cy={surfaceY(f.collisionBurst.x)}
              rx={f.collisionBurst.radius}
              ry={f.collisionBurst.radius * 0.29 * DEPTH}
              stroke="#496b82"
              strokeWidth="5"
              opacity=".2"
            />
            <ellipse
              cx={f.collisionBurst.x}
              cy={surfaceY(f.collisionBurst.x)}
              rx={f.collisionBurst.radius}
              ry={f.collisionBurst.radius * 0.29 * DEPTH}
              stroke="white"
              strokeWidth="1.6"
              opacity=".95"
            />
          </g>
        )}
        {f.daughters.map((body, index) => (
          <SpreadingRipples
            key={index}
            x={body.x}
            y={body.surfaceY}
            radius={body.ringRadius}
            opacity={body.ringOpacity}
            frame={f}
            strength={1.3}
          />
        ))}
        {bodies.map(({ body, id, formation }) => (
          <Contact
            key={id}
            body={body}
            frame={f}
            bodyId={id}
            opacity={formation ? f.formation.visibility * 0.8 : body.opacity}
          />
        ))}
        {bodies.map(
          ({ body, id, color, formation }) =>
            (id !== 'parent' || f.formation.active || f.formation.formed) && (
              <Bubble
                key={id}
                body={body}
                frame={f}
                id={`${prefix}-${id}`}
                color={color}
                formation={formation}
              />
            ),
        )}
        {bodies.map(({ body, id, color }) => (
          <RuptureRim key={`rupture-${id}`} body={body} color={color} />
        ))}
        {bodies.map(({ body, id, formation }) => {
          const b = visibleBody(body);
          const opacity = formation ? f.formation.progress : body.opacity;
          return (
            opacity > 0.001 && (
              <path
                key={id}
                d={`M${b.x - b.r * 0.5} ${b.contactY} Q${b.x} ${b.contactY + b.r * 0.07} ${b.x + b.r * 0.5} ${b.contactY}`}
                fill="none"
                stroke="white"
                strokeWidth="1.5"
                opacity={opacity * 0.9}
              />
            )
          );
        })}
      </g>
    </svg>
  );
}
