'use client';

import {
  type ReactNode,
  useCallback,
  useEffect,
  useLayoutEffect,
  useRef,
  useState,
} from 'react';

import { slides } from '../lib/museum-slides.mjs';
import {
  announceExhibit,
  EXHIBIT_START_EVENT,
  restartExhibit,
} from '../lib/exhibit-navigation';
import { MuseumSoundtrack } from './museum-soundtrack';
import { MuseumCinema } from './museum-cinema';
import type { CinemaDock } from '../lib/cinema';
import { ExhibitRestarts } from './exhibit-restart';
const aliases: Record<string, string> = {
  top: 'potential',
  exhibits: 'science-predictions',
  comparisons: 'science-test',
};

function retainSlideFragment(index: number) {
  const fragment = document.getElementById(location.hash.slice(1));
  const slide = document.getElementById(slides[index][0]);
  if (!fragment || !slide?.contains(fragment))
    history.replaceState(null, '', `#${slides[index][0]}`);
}

export function MuseumDeck({ children }: { children: ReactNode }) {
  const track = useRef<HTMLDivElement>(null);
  const navigation = useRef<HTMLDivElement>(null);
  const numberLinks = useRef<HTMLElement>(null);
  const activeIndex = useRef(0);
  const trackWidth = useRef(0);
  const initialFragmentRead = useRef(false);
  const fragmentAfterRestart = useRef<{ id: string; slideId: string } | null>(
    null,
  );
  const [active, setActive] = useState(0);
  const dock = useRef<CinemaDock | null>(null);
  const onDock = useCallback((source: CinemaDock | null) => {
    dock.current = source;
  }, []);
  const [cinema, setCinema] = useState(false);
  const restoreFocus = useRef(false);
  const [restarts, setRestarts] = useState<Record<string, number>>({});
  const sizeTrack = useCallback(() => {
    const element = track.current;
    const slide = document.getElementById(slides[activeIndex.current][0]);
    if (!element || !slide) return;
    // Horizontal exhibits retain their natural height. Only the selected
    // exhibit sets the reading length of the document; no nested vertical pane.
    const height = `${Math.ceil(slide.getBoundingClientRect().height)}px`;
    if (element.style.height !== height) element.style.height = height;
    element.scrollTop = 0;
  }, []);
  const revealInDocument = useCallback((target: HTMLElement) => {
    const header = document.querySelector('.site-header');
    const inset =
      (header?.getBoundingClientRect().height ?? 0) +
      (navigation.current?.getBoundingClientRect().height ?? 0) +
      16;
    window.scrollTo({
      top: Math.max(
        0,
        window.scrollY + target.getBoundingClientRect().top - inset,
      ),
      behavior: 'instant',
    });
  }, []);
  const go = useCallback(
    (index: number, smooth = true) => {
      const element = track.current;
      if (!element) return;
      const next = Math.max(0, Math.min(slides.length - 1, index));
      // A deep link may already have scrolled before hydration, so no scroll
      // event is guaranteed. Synchronize the controls and accessible slide too.
      const adjacent = Math.abs(next - activeIndex.current) === 1;
      const changed = next !== activeIndex.current;
      setActive(next);
      activeIndex.current = next;
      sizeTrack();
      announceExhibit(window, slides[next][0]);
      const reduce = window.matchMedia(
        '(prefers-reduced-motion: reduce)',
      ).matches;
      element.scrollTo({
        left: next * element.clientWidth,
        behavior: smooth && adjacent && !reduce ? 'smooth' : 'instant',
      });
      if (changed) revealInDocument(element);
    },
    [sizeTrack, revealInDocument],
  );

  useEffect(() => {
    if (cinema) return;
    const element = track.current;
    if (!element) return;
    let focusFrame = 0;
    let resizeFrame = 0;
    const navigateFragment = (hash: string, freshVisit = false) => {
      const id = aliases[hash] ?? hash;
      const target = document.getElementById(id);
      const index = slides.findIndex(
        ([slideId]) =>
          slideId === id ||
          (target && document.getElementById(slideId)?.contains(target)),
      );
      if (index < 0) return false;
      const slideId = slides[index][0];
      if (freshVisit && (index !== activeIndex.current || id === slideId)) {
        // Restart replaces the destination DOM. Reveal its fresh target after
        // the reset commits, while starting audio inside this link gesture.
        fragmentAfterRestart.current = { id, slideId };
        restartExhibit(window, slideId);
        return true;
      }
      go(index, false);
      // Shared atlas/tour links reveal their owner, then scroll the document
      // below the sticky navigation, including same-exhibit destinations.
      if (target) {
        revealInDocument(target);
        cancelAnimationFrame(focusFrame);
        focusFrame = requestAnimationFrame(() => {
          if (!target.hasAttribute('tabindex')) target.tabIndex = -1;
          target.focus({ preventScroll: true });
        });
      }
      return true;
    };
    const fromHash = () => navigateFragment(location.hash.slice(1));
    const startExhibit = (event: Event) => {
      const detail = (
        event as CustomEvent<{ slideId: string; restart?: boolean }>
      ).detail;
      const slideId = detail?.slideId;
      const index = slides.findIndex(([id]) => id === slideId);
      if (index < 0) return;
      if (detail.restart) {
        setRestarts((current) => ({
          ...current,
          [slideId]: (current[slideId] ?? 0) + 1,
        }));
      }
      go(index, false);
      history.replaceState(null, '', `#${slides[index][0]}`);
    };
    const click = (event: MouseEvent) => {
      if (
        event.defaultPrevented ||
        event.metaKey ||
        event.ctrlKey ||
        event.shiftKey ||
        event.altKey ||
        event.button !== 0
      )
        return;
      const link = (event.target as HTMLElement).closest<HTMLAnchorElement>(
        'a[href^="#"]',
      );
      if (
        !link ||
        link.hasAttribute('download') ||
        (link.target && link.target.toLowerCase() !== '_self')
      )
        return;
      const id = link.hash.slice(1);
      if (numberLinks.current?.contains(link)) {
        // Numbered visits share the fresh start, even for the current exhibit.
        // Handle once here so keyboard focus stays on the selected number.
        event.preventDefault();
        restartExhibit(window, id);
        return;
      }
      if (!navigateFragment(id, true)) return;
      event.preventDefault();
      // Direct destinations must not animate through unrelated exhibits or
      // race a second numbered selection against an unfinished swipe.
      history.replaceState(null, '', `#${id}`);
    };
    // Rebinding observers after a scene reset must not steal keyboard focus
    // from Previous/Next or replay the initial deep-link navigation.
    if (!initialFragmentRead.current) {
      initialFragmentRead.current = true;
      fromHash();
    }
    announceExhibit(window, slides[activeIndex.current][0]);
    window.addEventListener('hashchange', fromHash);
    window.addEventListener(EXHIBIT_START_EVENT, startExhibit);
    document.addEventListener('click', click);
    trackWidth.current = element.clientWidth;
    const updateLayout = () => {
      const header = document.querySelector('.site-header');
      const museum = element.closest<HTMLElement>('.prediction-museum');
      if (museum) {
        museum.style.setProperty(
          '--museum-header-height',
          `${header?.getBoundingClientRect().height ?? 0}px`,
        );
        museum.style.setProperty(
          '--museum-navigation-height',
          `${navigation.current?.getBoundingClientRect().height ?? 0}px`,
        );
      }
      if (trackWidth.current !== element.clientWidth) {
        trackWidth.current = element.clientWidth;
        go(activeIndex.current, false);
      }
      sizeTrack();
    };
    const resize = new ResizeObserver(() => {
      cancelAnimationFrame(resizeFrame);
      resizeFrame = requestAnimationFrame(updateLayout);
    });
    resize.observe(element);
    slides.forEach(([id]) => {
      const slide = document.getElementById(id);
      if (slide) resize.observe(slide);
    });
    const header = document.querySelector('.site-header');
    if (header) resize.observe(header);
    if (navigation.current) resize.observe(navigation.current);
    updateLayout();
    const settled = () => {
      if (!element.clientWidth || element.clientWidth !== trackWidth.current)
        return;
      const index = Math.round(element.scrollLeft / element.clientWidth);
      if (index < 0 || index >= slides.length) return;
      // Commit a native swipe only after it snaps. Crossing a midpoint must
      // not play intermediate tracks or remount a scene under the gesture.
      // go() already commits button, picker, link and resize destinations,
      // so their scrollend cannot trigger a second restart.
      if (index !== activeIndex.current) {
        restartExhibit(window, slides[index][0]);
        return;
      }
      activeIndex.current = index;
      sizeTrack();
      setActive(index);
      announceExhibit(window, slides[index][0]);
      retainSlideFragment(index);
    };
    element.addEventListener('scrollend', settled);
    return () => {
      cancelAnimationFrame(focusFrame);
      cancelAnimationFrame(resizeFrame);
      window.removeEventListener('hashchange', fromHash);
      window.removeEventListener(EXHIBIT_START_EVENT, startExhibit);
      document.removeEventListener('click', click);
      resize.disconnect();
      element.removeEventListener('scrollend', settled);
    };
    // A restarted exhibit has new DOM nodes: attach the size observer again.
  }, [go, sizeTrack, revealInDocument, restarts, cinema]);

  useLayoutEffect(() => {
    if (cinema) return;
    sizeTrack();
    if (restoreFocus.current) {
      restoreFocus.current = false;
      go(activeIndex.current, false);
      document
        .querySelector<HTMLButtonElement>('[aria-controls="museum-cinema"]')
        ?.focus({ preventScroll: true });
    }
    const bar = numberLinks.current;
    const selected = bar?.querySelector<HTMLElement>('a[aria-current]');
    if (bar && selected) {
      const barBox = bar.getBoundingClientRect();
      const linkBox = selected.getBoundingClientRect();
      if (linkBox.left < barBox.left || linkBox.right > barBox.right) {
        bar.scrollTo({
          left:
            bar.scrollLeft +
            linkBox.left -
            barBox.left -
            (bar.clientWidth - linkBox.width) / 2,
          behavior: 'instant',
        });
      }
    }
    slides.forEach(([id], index) => {
      const slide = document.getElementById(id);
      if (slide) {
        slide.inert = index !== active;
        slide.setAttribute(
          'aria-label',
          `${slides[index][1]} · slide ${index + 1} of ${slides.length}`,
        );
      }
    });
    const pending = fragmentAfterRestart.current;
    fragmentAfterRestart.current = null;
    if (pending?.slideId === slides[active][0]) {
      const target =
        document.getElementById(pending.id) ??
        document.getElementById(pending.slideId);
      if (target) {
        revealInDocument(target);
        if (!target.hasAttribute('tabindex')) target.tabIndex = -1;
        target.focus({ preventScroll: true });
      }
    }
  }, [active, restarts, sizeTrack, revealInDocument, cinema, go]);

  function visit(index: number) {
    if (index < 0 || index >= slides.length) return;
    restartExhibit(window, slides[index][0]);
  }

  return (
    <div
      className="museum-deck"
      data-active-slide={slides[active][0]}
      data-exhibit-visit={restarts[slides[active][0]] ?? 0}
    >
      <div ref={navigation} className="deck-navigation">
        <nav className="deck-controls" aria-label="Exhibit slides">
          <button
            onClick={() => visit(active - 1)}
            disabled={active === 0}
            aria-label="Previous exhibit"
          >
            ← <span>Previous</span>
          </button>
          <label>
            <span>
              EXHIBIT {String(active + 1).padStart(2, '0')} / {slides.length}
            </span>
            <select
              aria-label="Choose an exhibit"
              value={active}
              onChange={(event) => visit(Number(event.target.value))}
            >
              {slides.map(([id, title], index) => (
                <option value={index} key={id}>
                  {title}
                </option>
              ))}
            </select>
          </label>
          <p>
            Swipe to explore <span aria-hidden="true">↔</span>
          </p>
          <button
            onClick={() => visit(active + 1)}
            disabled={active === slides.length - 1}
            aria-label="Next exhibit"
          >
            <span>Next</span> →
          </button>
        </nav>
        <nav
          ref={numberLinks}
          className="deck-numbers"
          aria-label="Jump to an exhibit"
        >
          {slides.map(([id, title], index) => (
            <a
              key={id}
              href={`#${id}`}
              title={`${String(index + 1).padStart(2, '0')} · ${title}`}
              aria-label={`Exhibit ${index + 1}: ${title}`}
              aria-current={active === index ? 'step' : undefined}
            >
              {String(index + 1).padStart(2, '0')}
            </a>
          ))}
        </nav>
        <MuseumSoundtrack onDock={onDock} />
        <div className="deck-progress" aria-hidden="true">
          <i style={{ width: `${((active + 1) / slides.length) * 100}%` }} />
        </div>
      </div>
      {/* A focusable carousel region supports arrow-key navigation between exhibits. */}
      {/* oxlint-disable jsx-a11y/no-noninteractive-element-interactions, jsx-a11y/no-noninteractive-tabindex */}
      <section
        ref={track}
        className="museum-track"
        aria-roledescription="carousel"
        aria-label="Museum exhibits"
        tabIndex={0}
        onKeyDown={(event) => {
          if (
            (event.target as HTMLElement).closest(
              'input,select,button,textarea,a,summary,[contenteditable="true"]',
            )
          )
            return;
          if (event.key === 'ArrowRight' || event.key === 'ArrowLeft') {
            event.preventDefault();
            visit(active + (event.key === 'ArrowRight' ? 1 : -1));
          }
        }}
      >
        <ExhibitRestarts.Provider value={restarts}>
          {!cinema && children}
        </ExhibitRestarts.Provider>
      </section>
      {/* oxlint-enable jsx-a11y/no-noninteractive-element-interactions, jsx-a11y/no-noninteractive-tabindex */}
      <MuseumCinema
        dock={dock}
        onActive={setCinema}
        onExit={(exhibit) => {
          restoreFocus.current = !exhibit;
          setCinema(false);
          if (exhibit) {
            const next = slides.findIndex(([id]) => id === exhibit);
            activeIndex.current = next;
            setActive(next);
            fragmentAfterRestart.current = { id: exhibit, slideId: exhibit };
            history.replaceState(null, '', '#' + exhibit);
            restartExhibit(window, exhibit);
            requestAnimationFrame(() => go(next, false));
          }
        }}
      />
      <span className="sr-only" aria-live="polite">
        {slides[active][1]}, exhibit {active + 1} of {slides.length}
      </span>
    </div>
  );
}
