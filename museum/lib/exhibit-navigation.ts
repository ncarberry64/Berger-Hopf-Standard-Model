export const EXHIBIT_CHANGE_EVENT = 'bhsm:exhibit-change';
export const EXHIBIT_START_EVENT = 'bhsm:exhibit-start';

// Retain the latest selection so a subscriber also sees navigation that happened
// before its effect mounted (including initial deep links).
const selections = new WeakMap<EventTarget, string>();

type SelectionOptions = { restart?: boolean };

export function announceExhibit(
  target: EventTarget,
  slideId: string,
  options: SelectionOptions = {},
) {
  if (selections.get(target) === slideId && !options.restart) return;
  selections.set(target, slideId);
  target.dispatchEvent(
    new CustomEvent(EXHIBIT_CHANGE_EVENT, {
      detail: { slideId, ...options },
    }),
  );
}

/** Select the correct recording before starting it inside the visitor gesture. */
export function startExhibit(target: EventTarget, slideId: string) {
  announceExhibit(target, slideId);
  target.dispatchEvent(
    new CustomEvent(EXHIBIT_START_EVENT, { detail: { slideId } }),
  );
}

/** Navigation is a fresh presentation, including a revisit after Pause. */
export function restartExhibit(target: EventTarget, slideId: string) {
  // Select without playing first, so the following start performs one rewind
  // and one gesture-approved play rather than racing an automatic resume.
  announceExhibit(target, slideId, { restart: true });
  target.dispatchEvent(
    new CustomEvent(EXHIBIT_START_EVENT, {
      detail: { slideId, restart: true },
    }),
  );
}

export function followExhibit(
  target: EventTarget,
  onSelect: (slideId: string, options: SelectionOptions) => void,
) {
  const change = (event: Event) => {
    const detail = (event as CustomEvent<{ slideId: string } & SelectionOptions>)
      .detail;
    if (detail?.slideId) onSelect(detail.slideId, { restart: detail.restart });
  };
  target.addEventListener(EXHIBIT_CHANGE_EVENT, change);
  const current = selections.get(target);
  if (current) onSelect(current, {});
  return () => target.removeEventListener(EXHIBIT_CHANGE_EVENT, change);
}
