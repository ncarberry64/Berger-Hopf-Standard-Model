'use client';
/* oxlint-disable jsx-a11y/prefer-tag-over-role -- Inline SVG carries the accessible animated scene. */

import { useEffect, useId, useState, type ReactNode } from 'react';
import { useSceneClock } from './use-scene-clock';
import { ExhibitReview } from './exhibit-review';
import { MuseumVisitorGuide } from './museum-visitor-guide';
import { MuseumEvidenceGuide } from './museum-evidence-guide';
import { followExhibit } from '../lib/exhibit-navigation';
import {
  PARTICLE_CYCLE_SECONDS,
  PARTICLE_SURFACE_Y,
  particleCycleFrame,
  particleSurfaceHeight,
  bubbleOutline,
  fluidCrestOutline,
  fluidCrestPoints,
  fluidCrestUpperPath,
} from '../lib/particle-cycle';

type BubbleProps = {
  id: string;
  x: number;
  y: number;
  r: number;
  opacity: number;
  time: number;
  color: string;
  wobble?: number;
  seed?: number;
  squeeze?: number;
  pilot?: boolean;
  surfaceY: number;
  contactY: number;
  contactWidth: number;
  frame: ReturnType<typeof particleCycleFrame>;
  outlineOverride?: string;
  materialProgress?: number;
  strokeOverride?: string;
  formationFloor?: number;
};

/** A refractive membrane with moving wave fronts visible through its interior. */
function Bubble({
  id,
  x,
  y,
  r,
  opacity,
  time,
  color,
  wobble = 0.018,
  seed = 0,
  squeeze = 0,
  pilot = false,
  surfaceY,
  contactY,
  frame,
  outlineOverride,
  materialProgress = 1,
  strokeOverride,
  formationFloor,
}: BubbleProps) {
  const outline =
    outlineOverride ?? bubbleOutline(r, wobble, time, seed, squeeze);
  if (opacity <= 0.001) return null;
  return (
    <g transform={`translate(${x} ${y})`} opacity={opacity}>
      <defs>
        {outlineOverride && (
          <>
            <linearGradient
              id={`${id}-fluid-fade`}
              gradientUnits="userSpaceOnUse"
              x1="0"
              y1={-r}
              x2="0"
              y2={formationFloor ?? r}
            >
              <stop stopColor="white" />
              <stop offset=".5" stopColor="white" />
              <stop
                offset=".88"
                stopColor="white"
                stopOpacity={materialProgress ** 3}
              />
              <stop
                offset="1"
                stopColor="white"
                stopOpacity={materialProgress ** 3}
              />
            </linearGradient>
            <mask
              id={`${id}-fluid-material`}
              maskUnits="userSpaceOnUse"
              x="-500"
              y="-500"
              width="1000"
              height="1200"
            >
              <rect
                x="-500"
                y="-500"
                width="1000"
                height="1200"
                fill={`url(#${id}-fluid-fade)`}
              />
            </mask>
          </>
        )}
        <clipPath id={`${id}-clip`}>
          <path d={outline} />
        </clipPath>
        <radialGradient id={`${id}-glass`} cx="31%" cy="23%" r="81%">
          <stop stopColor="#fffef5" stopOpacity=".99" />
          <stop offset=".17" stopColor="#e8f4f1" stopOpacity=".94" />
          <stop offset=".39" stopColor={color} stopOpacity=".78" />
          <stop offset=".64" stopColor="#7591b2" stopOpacity=".86" />
          <stop offset=".84" stopColor="#324c72" stopOpacity=".95" />
          <stop offset="1" stopColor="#102b43" stopOpacity=".99" />
        </radialGradient>
        <linearGradient id={`${id}-shade`} x1="0" y1="0" x2=".25" y2="1">
          <stop offset=".3" stopColor="#0b1d37" stopOpacity="0" />
          <stop offset=".76" stopColor="#102a43" stopOpacity=".23" />
          <stop offset="1" stopColor="#041222" stopOpacity=".82" />
        </linearGradient>
        <radialGradient id={`${id}-shine`}>
          <stop stopColor="#ffffff" stopOpacity=".95" />
          <stop offset=".4" stopColor="#f5ffff" stopOpacity=".6" />
          <stop offset="1" stopColor="#f3fdff" stopOpacity="0" />
        </radialGradient>
        <linearGradient id={`${id}-rim`} x1="0" y1="0" x2="1" y2="1">
          <stop stopColor="#f1fff9" />
          <stop offset=".35" stopColor={color} />
          <stop offset=".64" stopColor="#ba9ddd" />
          <stop offset=".84" stopColor="#668fbc" />
          <stop offset="1" stopColor="#aef3e8" />
        </linearGradient>
      </defs>
      <g mask={outlineOverride ? `url(#${id}-fluid-material)` : undefined}>
        <path
          d={outline}
          fill={`url(#${id}-glass)`}
          fillOpacity={0.28 + materialProgress * 0.72}
          stroke={strokeOverride ? 'none' : `url(#${id}-rim)`}
          strokeOpacity={0.45 + materialProgress * 0.55}
          strokeWidth="1.1"
        />
        {strokeOverride && (
          <path
            d={strokeOverride}
            fill="none"
            stroke={`url(#${id}-rim)`}
            strokeWidth="1.1"
            strokeOpacity={0.45 + materialProgress * 0.55}
          />
        )}
        <g clipPath={`url(#${id}-clip)`} fill="none" opacity={materialProgress}>
          {Array.from({ length: pilot ? 5 : 3 }, (_, row) => {
            const points = Array.from({ length: 41 }, (_, point) => {
              const px = -r * 1.2 + (point / 40) * r * 2.4;
              const py =
                (row - (pilot ? 2 : 1)) * r * 0.28 +
                Math.sin(px * 0.085 - time * 2.7 + seed + row * 0.9) * r * 0.16;
              return `${point ? 'L' : 'M'}${px.toFixed(2)} ${py.toFixed(2)}`;
            }).join(' ');
            return (
              <path
                key={row}
                d={points}
                stroke={row % 2 ? '#f4d6ff' : '#b8f6ff'}
                strokeWidth={pilot ? 1.5 : 0.9}
                opacity={pilot ? 0.24 : 0.11}
              />
            );
          })}
          {Array.from({ length: 6 }, (_, row) => {
            const points = Array.from({ length: 35 }, (_, i) => {
              const px = (i / 34 - 0.5) * r * 2.3;
              const sampled = particleSurfaceHeight(
                x + px * 1.55,
                surfaceY + (row - 2) * 7,
                frame,
              );
              const bend = (px / r) ** 2 * r * 0.16;
              const py =
                r * 0.18 + (row - 2) * r * 0.14 - sampled * 0.16 + bend;
              return `${i ? 'L' : 'M'}${px.toFixed(2)} ${py.toFixed(2)}`;
            }).join(' ');
            return (
              <path
                key={`refracted-${row}`}
                d={points}
                stroke={row % 2 ? '#d0d9ff' : '#b6f6ec'}
                strokeWidth="1.1"
                opacity=".25"
              />
            );
          })}
          <ellipse
            cx={-r * 0.18}
            cy={r * 0.5}
            rx={r * 0.72}
            ry={r * 0.15}
            stroke={color}
            opacity=".32"
          />
        </g>
        <path
          d={outline}
          fill={`url(#${id}-shade)`}
          opacity={materialProgress}
        />
        <g clipPath={`url(#${id}-clip)`} opacity={materialProgress}>
          <ellipse
            cx={-r * 0.27}
            cy={-r * 0.43}
            rx={r * 0.61}
            ry={r * 0.27}
            fill={`url(#${id}-shine)`}
            transform={`rotate(-35 ${-r * 0.27} ${-r * 0.43})`}
          />
          <path
            d={`M${-r * 0.88} ${-r * 0.05} Q${-r * 0.35} ${-r * 0.42} ${r * 0.76} ${-r * 0.09} Q${r * 0.18} ${-r * 0.14} ${-r * 0.82} ${r * 0.08}Z`}
            fill="#edf8ff"
            opacity=".16"
          />
          <ellipse
            cx={r * 0.36}
            cy={r * 0.44}
            rx={r * 0.36}
            ry={r * 0.16}
            fill={color}
            opacity=".16"
            transform={`rotate(-25 ${r * 0.36} ${r * 0.44})`}
          />
          <ellipse
            cx="0"
            cy={contactY - y - r * 0.055}
            rx={r * 0.52}
            ry={r * 0.055}
            fill="#a7f2e9"
            opacity={0.36 * materialProgress ** 6}
          />
          <path
            d={`M${-r * 0.7} ${-r * 0.16} Q${-r * 0.63} ${-r * 0.7} ${-r * 0.08} ${-r * 0.79}`}
            fill="none"
            stroke="#f5fbff"
            strokeWidth="2.2"
            strokeLinecap="round"
            opacity=".68"
          />
          <path
            d={`M${r * 0.69} ${r * 0.16} Q${r * 0.65} ${r * 0.65} ${r * 0.22} ${r * 0.82}`}
            fill="none"
            stroke={color}
            strokeWidth="2"
            strokeLinecap="round"
            opacity=".66"
          />
          <ellipse
            cx={-r * 0.36}
            cy={-r * 0.55}
            rx={r * 0.1}
            ry={r * 0.06}
            fill="#fff"
            opacity=".8"
            transform="rotate(-30)"
          />
        </g>
      </g>
    </g>
  );
}

/** Shadow, caustic and meniscus are drawn before every membrane for consistent depth. */
function ContactPatch({
  id,
  x,
  contactY,
  contactWidth,
  r,
  opacity,
  time,
  color,
  activity = 1,
}: {
  id: string;
  x: number;
  contactY: number;
  contactWidth: number;
  r: number;
  opacity: number;
  time: number;
  color: string;
  activity?: number;
}) {
  if (opacity <= 0.001) return null;
  const width = Math.max(r * 0.6, contactWidth);
  return (
    <g opacity={opacity}>
      <defs>
        <radialGradient id={`${id}-contact-shadow`}>
          <stop stopColor="#020710" stopOpacity=".92" />
          <stop offset=".45" stopColor="#061323" stopOpacity=".63" />
          <stop offset="1" stopColor="#061323" stopOpacity="0" />
        </radialGradient>
        <radialGradient id={`${id}-contact-caustic`}>
          <stop stopColor={color} stopOpacity=".32" />
          <stop offset=".6" stopColor={color} stopOpacity=".12" />
          <stop offset="1" stopColor={color} stopOpacity="0" />
        </radialGradient>
      </defs>
      <ellipse
        cx={x + r * 0.16}
        cy={contactY + 5}
        rx={width * 1.65}
        ry={r * 0.24}
        fill={`url(#${id}-contact-shadow)`}
      />
      <ellipse
        cx={x - r * 0.15}
        cy={contactY + 1}
        rx={width * 1.35}
        ry={r * 0.19}
        fill={`url(#${id}-contact-caustic)`}
      />
      <g fill="none" stroke={color} strokeWidth="1.2">
        {[0, 1, 2].map((ring) => {
          const ripple = (time * 0.24 + ring / 3) % 1;
          return (
            <ellipse
              key={ring}
              cx={x - ripple * 18 * activity}
              cy={contactY + 2}
              rx={width * (0.7 + ripple * 1.6)}
              ry={r * (0.07 + ripple * 0.22)}
              opacity={Math.sin(ripple * Math.PI) * 0.32 * activity}
            />
          );
        })}
        <path
          d={`M${x - width} ${contactY}Q${x} ${contactY - r * 0.17} ${x + width} ${contactY}Q${x} ${contactY + r * 0.14} ${x - width} ${contactY}`}
          strokeWidth="1.5"
          opacity=".58"
        />
        <path
          d={`M${x - width * 0.68} ${contactY + 2}Q${x} ${contactY + r * 0.14} ${x + width * 0.68} ${contactY + 2}`}
          stroke="#e6fff2"
          strokeWidth="1.7"
          opacity=".56"
        />
      </g>
    </g>
  );
}

/** Raised, irregular wave fronts follow the liquid instead of a flat diagram ring. */
function SurfaceRipple({
  x,
  surfaceY,
  radius,
  opacity,
  color,
  frame,
  clipId,
}: {
  x: number;
  surfaceY: number;
  radius: number;
  opacity: number;
  color: string;
  frame: ReturnType<typeof particleCycleFrame>;
  clipId: string;
}) {
  if (opacity < 0.001) return null;
  return (
    <g
      fill="none"
      strokeLinecap="round"
      opacity={opacity}
      clipPath={`url(#${clipId})`}
    >
      {[0, 22, 45, 69].map((offset, ring) => {
        const r = radius - offset;
        if (r < 2) return null;
        const path =
          Array.from({ length: 81 }, (_, i) => {
            const angle = (i / 80) * Math.PI * 2;
            const wave =
              r +
              Math.sin(angle * 5 + frame.motionTime * 0.8) *
                Math.min(r * 0.06, 3.5);
            const px = x + Math.cos(angle) * wave;
            const baseY = surfaceY + Math.sin(angle) * wave * 0.28;
            const py = baseY - particleSurfaceHeight(px, baseY, frame) * 0.64;
            return `${i ? 'L' : 'M'}${px.toFixed(2)} ${py.toFixed(2)}`;
          }).join(' ') + 'Z';
        return (
          <g key={ring} opacity={(1 - ring * 0.17) * Math.min(1, r / 14)}>
            <path
              d={path}
              stroke="#061b2b"
              strokeWidth="7"
              opacity=".65"
              transform="translate(0 2)"
            />
            <path d={path} stroke={color} strokeWidth="5" opacity=".22" />
            <path
              d={path}
              stroke="#d2fff2"
              strokeWidth={2.5 - ring * 0.25}
              opacity=".9"
            />
          </g>
        );
      })}
    </g>
  );
}

function LifecycleDrawing({
  seconds,
  prefix,
}: {
  seconds: number;
  prefix: string;
}) {
  const f = particleCycleFrame(seconds);
  const y = PARTICLE_SURFACE_Y;
  const wavePath = (baseY: number, left = 20, right = 980) =>
    Array.from({ length: 151 }, (_, i) => {
      const x = left + (i / 150) * (right - left);
      return `${i ? 'L' : 'M'}${x.toFixed(1)} ${(baseY - particleSurfaceHeight(x, baseY, f)).toFixed(1)}`;
    }).join(' ');
  const fluidOutline = f.formation.active ? fluidCrestOutline(f) : undefined;
  const fluidPoints = f.formation.active ? fluidCrestPoints(f) : undefined;
  const fluidUpper = f.formation.active ? fluidCrestUpperPath(f) : undefined;
  const withoutMove = (path: string) => path.replace(/^M[-\d.]+ [-\d.]+/, '');
  const waveFace = fluidPoints
    ? wavePath(y, 20, f.parent.x + fluidPoints[0].x) +
      withoutMove(fluidCrestUpperPath(f, true)) +
      withoutMove(wavePath(y, f.parent.x + fluidPoints.at(-1)!.x, 980))
    : wavePath(y);
  const waterFace = `${waveFace} L980 475H20Z`;
  // Broad, tapered ribbons drift with the water. No intersecting mesh lines.
  const reflectionRibbon = (index: number) => {
    const phase = (f.t / PARTICLE_CYCLE_SECONDS) * Math.PI * 2;
    const left = 10 + ((index * 173) % 290);
    const right = Math.min(990, left + 300 + ((index * 97) % 430));
    const baseY = 347 + index * 7.1 + Math.sin(index * 2.7 + phase * 3) * 3.4;
    const thickness = 2.8 + (index % 4) * 1.35;
    const points = Array.from({ length: 65 }, (_, i) => {
      const u = i / 64;
      const px = left + (right - left) * u;
      const bend =
        Math.sin(px * 0.013 + index * 2.1 - phase * 5) * (4 + index * 0.27);
      const depth = baseY + bend;
      const py = depth - particleSurfaceHeight(px, depth, f);
      const width =
        Math.sin(Math.PI * u) ** 0.65 *
        thickness *
        (0.6 + 0.4 * Math.sin(px * 0.036 + phase * 9 + index));
      return { x: px, y: py, width };
    });
    return (
      points
        .map(
          (point, i) =>
            `${i ? 'L' : 'M'}${point.x.toFixed(2)} ${(point.y - point.width).toFixed(2)}`,
        )
        .join(' ') +
      points
        .reverse()
        .map(
          (point) =>
            `L${point.x.toFixed(2)} ${(point.y + point.width).toFixed(2)}`,
        )
        .join(' ') +
      'Z'
    );
  };
  const ruptureAngles = [-2.75, -1.9, -0.9, 0.15, 1.1, 2.05];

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
        A continuous conceptual BHSM cycle: converging ripples construct a rogue
        wave; its advancing lip curls around a pocket and pinches off into a
        rounded, translucent bubble that remains supported by the rippled
        surface. Pilot waves pass through the traveling bubble while its contact
        meniscus and wake deform the field. It collides with another
        surface-supported bubble and forms three independently wobbling
        daughters. Each daughter flattens and ruptures at its contact with the
        surface, spreading ripples outward until the starting ripple pattern
        returns. The scene illustrates the proposed return of residual inertia
        without calculating a decay channel or transfer law.
      </desc>
      <defs>
        <clipPath id={`${prefix}-water-clip`}>
          <path d={waterFace} />
        </clipPath>
        {fluidOutline && (
          <mask
            id={`${prefix}-fluid-replacement`}
            maskUnits="userSpaceOnUse"
            x="0"
            y="0"
            width="1000"
            height="500"
          >
            <rect width="1000" height="500" fill="white" />
            <path
              d={fluidOutline}
              transform={`translate(${f.parent.x} ${f.parent.y})`}
              fill="black"
              opacity={f.formation.visibility}
            />
          </mask>
        )}
        <radialGradient id={`${prefix}-atmosphere`}>
          <stop stopColor="#20475b" stopOpacity=".58" />
          <stop offset="1" stopColor="#08101d" stopOpacity="0" />
        </radialGradient>
        <linearGradient
          id={`${prefix}-surface`}
          gradientUnits="userSpaceOnUse"
          x1="0"
          y1="190"
          x2="0"
          y2="475"
        >
          <stop stopColor="#71c7ce" stopOpacity=".8" />
          <stop offset=".48" stopColor="#277c8d" stopOpacity=".9" />
          <stop offset=".71" stopColor="#175065" />
          <stop offset="1" stopColor="#092032" />
        </linearGradient>
        <linearGradient
          id={`${prefix}-reflection`}
          x1="0"
          y1="0"
          x2="1"
          y2=".25"
        >
          <stop stopColor="#5f9cae" stopOpacity=".12" />
          <stop offset=".28" stopColor="#c7eee6" stopOpacity=".6" />
          <stop offset=".58" stopColor="#75bbc6" stopOpacity=".32" />
          <stop offset="1" stopColor="#2b637d" stopOpacity=".04" />
        </linearGradient>
        <radialGradient id={`${prefix}-impact`}>
          <stop stopColor="#fff6d8" stopOpacity=".65" />
          <stop offset=".2" stopColor="#ffb3b0" stopOpacity=".25" />
          <stop offset="1" stopColor="#a88cf3" stopOpacity="0" />
        </radialGradient>
      </defs>
      <ellipse
        cx="500"
        cy="260"
        rx="480"
        ry="230"
        fill={`url(#${prefix}-atmosphere)`}
      />
      <path d={waterFace} fill={`url(#${prefix}-surface)`} />
      <g
        clipPath={`url(#${prefix}-water-clip)`}
        mask={fluidOutline ? `url(#${prefix}-fluid-replacement)` : undefined}
      >
        {Array.from({ length: 18 }, (_, ribbon) => {
          const path = reflectionRibbon(ribbon);
          return (
            <g key={ribbon}>
              <path
                d={path}
                fill="#031a2c"
                opacity=".3"
                transform="translate(0 5)"
              />
              <path
                d={path}
                fill={`url(#${prefix}-reflection)`}
                opacity={ribbon % 3 === 0 ? 0.88 : 0.54}
              />
            </g>
          );
        })}
      </g>
      <path
        d={waveFace}
        fill="none"
        stroke="#8edbd4"
        strokeWidth="7"
        opacity=".16"
      />
      <path
        d={waveFace}
        fill="none"
        stroke="#a2f5ec"
        strokeWidth="2.4"
        opacity=".85"
      />

      <SurfaceRipple
        {...f.impactRipple}
        color="#cffbef"
        frame={f}
        clipId={`${prefix}-water-clip`}
      />

      {/* Contact shadows and menisci share the surface depth before any body is painted. */}
      <ContactPatch
        id={`${prefix}-parent-foot`}
        {...f.parent}
        opacity={f.parent.opacity * f.formation.progress}
        time={f.motionTime}
        color="#9be8e5"
        activity={0.55 + f.travel * 0.45}
      />
      <ContactPatch
        id={`${prefix}-incoming-foot`}
        {...f.incoming}
        time={f.motionTime + 1.2}
        color="#edc4a5"
      />
      <ContactPatch
        id={`${prefix}-merge-foot`}
        {...f.mergeBody}
        time={f.motionTime}
        color="#d6b8f0"
        activity={0.6}
      />
      {f.daughters.map((daughter, index) => (
        <ContactPatch
          key={`foot-${index}`}
          id={`${prefix}-daughter-foot-${index}`}
          {...daughter}
          opacity={Math.max(daughter.opacity, daughter.returnOpacity * 0.65)}
          time={f.motionTime + index}
          color={daughter.color}
          activity={0.7}
        />
      ))}

      {f.daughters.map((daughter, index) => {
        const burstRadius = daughter.radius;
        return (
          <g key={`surface-return-${index}`}>
            {daughter.returnOpacity > 0.001 && (
              <g opacity={daughter.returnOpacity}>
                <ellipse
                  cx={daughter.x}
                  cy={daughter.contactY + 2}
                  rx={burstRadius * (1 + daughter.collapseProgress * 0.7)}
                  ry={burstRadius * 0.15}
                  fill={daughter.color}
                  opacity=".19"
                />
                {[0, 1, 2].map((arc) => (
                  <path
                    key={arc}
                    d={`M${daughter.x - burstRadius * (1 + arc * 0.2)} ${daughter.contactY} Q${daughter.x} ${daughter.contactY - (12 + arc * 4) * (1 - daughter.collapseProgress)} ${daughter.x + burstRadius * (1 + arc * 0.2)} ${daughter.contactY}`}
                    fill="none"
                    stroke={daughter.color}
                    strokeWidth="1.4"
                    opacity={0.65 - arc * 0.13}
                  />
                ))}
              </g>
            )}
            <SurfaceRipple
              x={daughter.x}
              surfaceY={daughter.surfaceY}
              radius={daughter.ringRadius}
              opacity={daughter.ringOpacity}
              color={daughter.color}
              frame={f}
              clipId={`${prefix}-water-clip`}
            />
          </g>
        );
      })}

      {(f.formation.active || f.formation.formed) && (
        <Bubble
          id={`${prefix}-parent`}
          {...f.parent}
          opacity={
            f.formation.active ? f.formation.visibility : f.parent.opacity
          }
          outlineOverride={fluidOutline}
          strokeOverride={fluidUpper}
          formationFloor={
            fluidPoints
              ? Math.max(fluidPoints[0].y, fluidPoints.at(-1)!.y)
              : undefined
          }
          materialProgress={f.formation.active ? f.formation.progress : 1}
          time={f.motionTime}
          color="#b9e8e3"
          frame={f}
          pilot
        />
      )}
      <Bubble
        id={`${prefix}-incoming`}
        {...f.incoming}
        time={f.motionTime}
        color="#f2c6ac"
        frame={f}
        pilot
      />

      {f.merge > 0.001 && (
        <>
          <ellipse
            cx={f.mergeBody.x}
            cy={f.mergeBody.contactY}
            rx={f.mergeBody.r * 1.9}
            ry={f.mergeBody.r * 0.37}
            fill={`url(#${prefix}-impact)`}
            opacity={f.merge * 0.5}
          />
          <Bubble
            id={`${prefix}-merge`}
            {...f.mergeBody}
            time={f.motionTime}
            color="#e4c7ee"
            frame={f}
            pilot
          />
        </>
      )}

      {f.daughters
        .map((daughter, index) => ({ daughter, index }))
        .sort((a, b) => a.daughter.surfaceY - b.daughter.surfaceY)
        .map(({ daughter, index }) => {
          const burstRadius = daughter.radius;
          const spread = burstRadius * (1 + daughter.collapseProgress * 0.5);
          const height = burstRadius * (1 - daughter.collapseProgress * 0.96);
          return (
            <g key={index}>
              <Bubble
                id={`${prefix}-daughter-${index}`}
                {...daughter}
                time={f.motionTime}
                frame={f}
              />
              {daughter.ruptureOpacity > 0.001 && (
                <g
                  transform={`translate(${daughter.x} ${daughter.contactY})`}
                  fill="none"
                  stroke={daughter.color}
                  opacity={daughter.ruptureOpacity}
                  strokeWidth="1.65"
                >
                  {ruptureAngles.map((angle, piece) => (
                    <path
                      key={piece}
                      d={`M${Math.cos(angle) * spread} ${Math.sin(angle) * height - height} Q${Math.cos(angle + 0.18) * spread * 1.08} ${Math.sin(angle + 0.18) * height * 1.08 - height} ${Math.cos(angle + 0.43) * spread} ${Math.sin(angle + 0.43) * height - height}`}
                    />
                  ))}
                </g>
              )}
            </g>
          );
        })}
    </svg>
  );
}

export function ParticleLifecycle({
  motion,
  setMotion,
  children,
}: {
  motion: boolean;
  setMotion: (enabled: boolean) => void;
  children?: ReactNode;
}) {
  const prefix = useId().replace(/:/g, '');
  const [playing, setPlaying] = useState(false);
  const running = playing && motion;
  const { ref, time } = useSceneClock(
    running,
    Infinity,
    0.05,
    'independent',
    undefined,
    undefined,
    undefined,
    30,
  );
  const [offset, setOffset] = useState(0);
  const frame = particleCycleFrame(time + offset);

  useEffect(() => {
    const pauseWhenAway = () => {
      setPlaying(false);
      window.dispatchEvent(new Event('bhsm:lifecycle-pause'));
    };
    const visibility = () => {
      if (document.hidden) pauseWhenAway();
    };
    const stopFollowing = followExhibit(window, (slideId) => {
      // The destination exhibit owns its soundtrack; only reset this scene's
      // button so returning to it requires one explicit Play gesture.
      if (slideId !== 'potential') setPlaying(false);
    });
    window.addEventListener('blur', pauseWhenAway);
    document.addEventListener('visibilitychange', visibility);
    return () => {
      window.removeEventListener('blur', pauseWhenAway);
      document.removeEventListener('visibilitychange', visibility);
      stopFollowing();
    };
  }, []);

  function pause() {
    setPlaying(false);
    setMotion(false);
    window.dispatchEvent(new Event('bhsm:lifecycle-pause'));
  }
  function seek(next: number) {
    pause();
    setOffset(next - time);
  }
  function togglePlayback() {
    if (running) pause();
    else {
      setPlaying(true);
      setMotion(true);
      // Dispatch inside the visitor gesture so music can begin on mobile.
      window.dispatchEvent(new Event('bhsm:lifecycle-play'));
    }
  }

  return (
    <section
      id="potential"
      className="engine-hero particle-home"
      aria-labelledby="potential-title"
    >
      <div className="particle-home-overline">
        <span>BERGER–HOPF STANDARD MODEL</span>
        <span>THE MUSEUM / BEGIN HERE</span>
      </div>
      <div className="particle-home-intro">
        <div>
          <p className="eyebrow">A journey through scale</p>
          <h1 id="potential-title">
            One framework.
            <br />
            <em>Many forms of matter.</em>
          </h1>
        </div>
        <div className="particle-home-invitation">
          <p>
            BHSM proposes geometric organization across scales. Follow one
            excitation from overlapping ripples to a bubble, a collision and a
            return to the surface.
          </p>
          <div className="particle-home-links">
            <a href="#museum-visitor-guide">Take the three-minute tour ↓</a>
            <a href="#bhsm-scale-map">Explore the scales ↓</a>
            <a href="#bhsm-lifecycle">Enter the exhibits →</a>
          </div>
        </div>
      </div>

      <div
        id="particle-lifecycle-theatre"
        ref={ref}
        className="particle-theatre"
        data-lifecycle-phase={frame.phaseIndex}
        data-lifecycle-playing={running ? 'true' : 'false'}
      >
        <h2 className="sr-only">
          The life of an excitation: a continuous conceptual BHSM cycle
        </h2>
        <LifecycleDrawing seconds={frame.t} prefix={prefix} />
        <div className="particle-transport">
          <button
            className="particle-play"
            type="button"
            onClick={togglePlayback}
            aria-label={
              running
                ? 'Pause particle lifecycle and music'
                : 'Play particle lifecycle with music'
            }
          >
            {running ? 'Pause' : 'Play'}
          </button>
          <label className="sr-only" htmlFor={`${prefix}-progress`}>
            Explore the {PARTICLE_CYCLE_SECONDS}-second cycle
          </label>
          <input
            id={`${prefix}-progress`}
            type="range"
            min="0"
            max={PARTICLE_CYCLE_SECONDS - 0.01}
            step=".05"
            value={frame.t}
            aria-valuetext={`${frame.phase.name}, ${Math.round((frame.t / PARTICLE_CYCLE_SECONDS) * 100)} percent of the conceptual cycle`}
            onChange={(event) => seek(Number(event.target.value))}
          />
          <button type="button" onClick={() => seek(0)}>
            Restart
          </button>
        </div>
        <p className="sr-only">
          Conceptual BHSM cycle · The return to ripples depicts the proposed
          transfer of residual inertia to the surface. Wave heights, timing,
          decay channels and inertia transfer are illustrative; no quantitative
          law is calculated.
        </p>
      </div>
      <MuseumVisitorGuide />
      {children}
      <MuseumEvidenceGuide />
      <ExhibitReview id="potential" />
    </section>
  );
}
