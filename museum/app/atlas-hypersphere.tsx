'use client';

import {
  useEffect,
  useId,
  useLayoutEffect,
  useRef,
  useState,
  type CSSProperties,
  type PointerEvent,
} from 'react';
import { Pause, Play, RotateCcw, ZoomIn } from 'lucide-react';
import {
  drawHypersphere,
  pickRim,
  type SpherePose,
} from '../lib/atlas-hypersphere';

const initial: SpherePose = { yaw: 0.45, pitch: 0.32, separation: 0 };
const number = (level: number) => String(level + 1).padStart(2, '0');
const noMotion = '(prefers-reduced-motion: reduce)';

type Props = {
  layers: readonly { name: string; color: string }[];
  onSlice: (level: number) => void;
};

export function AtlasHypersphere({ layers, onSlice }: Props) {
  const help = useId();
  const canvas = useRef<HTMLCanvasElement>(null);
  const pose = useRef({ ...initial });
  const rims = useRef<ReturnType<typeof drawHypersphere>>([]);
  const paint = useRef<() => void>(() => {});
  const drag = useRef<{ id: number; x: number; y: number } | null>(null);
  const moved = useRef(false);
  const [running, setRunning] = useState(
    () => typeof window !== 'undefined' && !window.matchMedia(noMotion).matches,
  );
  const [level, setLevel] = useState(0);
  const [highlight, setHighlight] = useState(-1);
  const [spread, setSpread] = useState(0);
  const focus = useRef(-1);

  useLayoutEffect(() => {
    focus.current = highlight;
    paint.current();
  }, [highlight]);

  useLayoutEffect(() => {
    const screen = canvas.current;
    const ctx = screen?.getContext('2d');
    if (!screen || !ctx) return;
    let width = 0,
      height = 0;
    function draw() {
      if (width && height && ctx)
        rims.current = drawHypersphere(
          ctx,
          width,
          height,
          pose.current,
          layers,
          focus.current,
        );
    }
    function resize() {
      if (!screen || !ctx) return;
      width = screen.clientWidth;
      height = screen.clientHeight;
      if (!width || !height) return;
      const ratio = Math.min(2, window.devicePixelRatio || 1);
      const w = Math.round(width * ratio),
        h = Math.round(height * ratio);
      if (w !== screen.width || h !== screen.height) {
        screen.width = w;
        screen.height = h;
      }
      ctx.setTransform(w / width, 0, 0, h / height, 0, 0);
      draw();
    }
    paint.current = draw;
    resize();
    const observer = new ResizeObserver(resize);
    observer.observe(screen);
    return () => observer.disconnect();
  }, [layers]);

  useEffect(() => {
    if (!running) return;
    let handle = 0;
    let previous = performance.now();
    function tick(now: number) {
      const elapsed = now - previous;
      if (elapsed >= 1000 / 30 - 1) {
        pose.current.yaw += Math.min(80, elapsed) * 0.00018;
        previous = now;
        paint.current();
      }
      handle = requestAnimationFrame(tick);
    }
    const preference = window.matchMedia(noMotion);
    function sync() {
      cancelAnimationFrame(handle);
      previous = performance.now();
      if (!document.hidden) handle = requestAnimationFrame(tick);
    }
    function respectPreference() {
      if (preference.matches) setRunning(false);
    }
    document.addEventListener('visibilitychange', sync);
    preference.addEventListener('change', respectPreference);
    sync();
    return () => {
      cancelAnimationFrame(handle);
      document.removeEventListener('visibilitychange', sync);
      preference.removeEventListener('change', respectPreference);
    };
  }, [running]);

  function turn(dx: number, dy: number) {
    setRunning(false);
    setHighlight(-1);
    const p = pose.current;
    p.yaw -= dx;
    p.pitch = Math.max(-1.25, Math.min(1.35, p.pitch + dy));
    paint.current();
  }

  function pick(event: {
    currentTarget: HTMLCanvasElement;
    clientX: number;
    clientY: number;
  }) {
    const box = event.currentTarget.getBoundingClientRect();
    return pickRim(
      rims.current,
      event.clientX - box.left,
      event.clientY - box.top,
      pose.current.separation >= 0.8,
    );
  }
  function move(event: PointerEvent<HTMLCanvasElement>) {
    const start = drag.current;
    if (!start) {
      if (event.pointerType === 'mouse') setHighlight(pick(event));
      return;
    }
    if (start.id !== event.pointerId) return;
    const dx = event.clientX - start.x,
      dy = event.clientY - start.y;
    if (!moved.current && Math.hypot(dx, dy) < 5) return;
    moved.current = true;
    start.x = event.clientX;
    start.y = event.clientY;
    const scale =
      3 /
      Math.min(
        event.currentTarget.clientWidth,
        event.currentTarget.clientHeight,
      );
    turn(dx * scale, dy * scale);
  }
  function separate(value: number) {
    pose.current.separation = value / 100;
    setSpread(value);
    paint.current();
  }

  return (
    <div className="atlas-sphere">
      <div className="sphere-stage">
        <canvas
          ref={canvas}
          aria-label="Rotating 3D view of linked Hopf fibers and nine BHSM scale slices"
          aria-describedby={help}
          aria-keyshortcuts="ArrowLeft ArrowRight ArrowUp ArrowDown Space"
          tabIndex={0}
          data-rim={highlight >= 0}
          onPointerDown={(event) => {
            if (!event.isPrimary || event.button !== 0) return;
            drag.current = {
              id: event.pointerId,
              x: event.clientX,
              y: event.clientY,
            };
            moved.current = false;
            event.currentTarget.setPointerCapture(event.pointerId);
          }}
          onPointerMove={move}
          onLostPointerCapture={() => {
            drag.current = null;
          }}
          onPointerLeave={() => setHighlight(-1)}
          onClick={(event) => {
            if (moved.current) return;
            const target = pick(event);
            if (target >= 0) onSlice(target);
          }}
          onKeyDown={(event) => {
            if (event.key === ' ') setRunning((value) => !value);
            else if (event.key === 'ArrowLeft') turn(-0.15, 0);
            else if (event.key === 'ArrowRight') turn(0.15, 0);
            else if (event.key === 'ArrowUp') turn(0, -0.1);
            else if (event.key === 'ArrowDown') turn(0, 0.1);
            else return;
            event.stopPropagation();
            event.preventDefault();
          }}
        />
        <p id={help}>Drag or use arrow keys to rotate. Tap a rim to explore.</p>
      </div>
      <fieldset className="sphere-index" aria-label="Open a scale slice">
        {layers
          .map(({ name, color }, i) => (
            <button
              type="button"
              key={name}
              style={{ '--rim-color': color } as CSSProperties}
              data-active={highlight === i}
              onMouseEnter={() => setHighlight(i)}
              onMouseLeave={() => setHighlight(-1)}
              onFocus={() => setHighlight(i)}
              onBlur={() => setHighlight(-1)}
              onClick={() => onSlice(i)}
            >
              <span>{number(i)}</span>
              {name}
              <ZoomIn size={16} aria-hidden="true" />
            </button>
          ))
          .reverse()}
      </fieldset>
      <div className="sphere-tools">
        <button type="button" onClick={() => setRunning((value) => !value)}>
          {running ? (
            <Pause size={16} aria-hidden="true" />
          ) : (
            <Play size={16} aria-hidden="true" />
          )}
          {running ? 'Pause spin' : 'Start spin'}
        </button>
        <button
          type="button"
          onClick={() => {
            pose.current = { ...initial };
            setRunning(false);
            setLevel(0);
            setHighlight(-1);
            separate(0);
          }}
        >
          <RotateCcw size={16} aria-hidden="true" />
          Reset
        </button>
        <label>
          Separate slices
          <input
            type="range"
            min="0"
            max="100"
            step="1"
            aria-label="Separate slices"
            value={spread}
            aria-valuetext={
              spread === 0
                ? 'Joined'
                : spread === 100
                  ? 'Fully separated'
                  : spread + '% separated'
            }
            onChange={(event) => separate(event.currentTarget.valueAsNumber)}
          />
          <span>{spread}%</span>
        </label>
      </div>
      <div className="sphere-picker">
        <select
          aria-label="Choose a scale slice"
          value={level}
          onChange={(event) => {
            const i = Number(event.target.value);
            setLevel(i);
            setHighlight(i);
          }}
        >
          {layers.map(({ name }, i) => (
            <option key={name} value={i}>
              {number(i)} · {name}
            </option>
          ))}
        </select>
        <button
          type="button"
          onClick={() => onSlice(level)}
          aria-label={'Open ' + layers[level].name}
        >
          <ZoomIn size={17} aria-hidden="true" />
          Open
        </button>
      </div>
      <p className="sphere-note">
        The linked circles are Hopf fibers projected from S³. The colored slices
        show the BHSM scale map. Their spacing is schematic.
      </p>
    </div>
  );
}
