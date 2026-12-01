/** Left-edge swipe → app "back", like the system gesture. */

type BackHandler = () => boolean; // return true if handled

const stack: BackHandler[] = [];

export function pushBackHandler(handler: BackHandler): () => void {
  stack.push(handler);
  return () => {
    const i = stack.lastIndexOf(handler);
    if (i >= 0) stack.splice(i, 1);
  };
}

/** Prefer in-app layers; otherwise browser history. */
export function goBack(): boolean {
  for (let i = stack.length - 1; i >= 0; i -= 1) {
    try {
      if (stack[i]!()) return true;
    } catch {
      /* ignore broken handler */
    }
  }
  if (typeof window !== "undefined" && window.history.length > 1) {
    window.history.back();
    return true;
  }
  return false;
}

const EDGE_PX = 28;
const THRESHOLD_PX = 72;
const MAX_VERTICAL_RATIO = 0.75;

/** Install once; returns dispose. */
export function installEdgeSwipeBack(root: HTMLElement | Document = document): () => void {
  let startX = 0;
  let startY = 0;
  let tracking = false;
  let moved = false;

  const onStart = (e: TouchEvent) => {
    if (e.touches.length !== 1) {
      tracking = false;
      return;
    }
    const t = e.touches[0]!;
    if (t.clientX > EDGE_PX + (window.visualViewport?.offsetLeft ?? 0)) {
      tracking = false;
      return;
    }
    const target = e.target as HTMLElement | null;
    if (target?.closest?.("[data-no-swipe-back]")) {
      tracking = false;
      return;
    }
    startX = t.clientX;
    startY = t.clientY;
    tracking = true;
    moved = false;
  };

  const onMove = (e: TouchEvent) => {
    if (!tracking || e.touches.length !== 1) return;
    const t = e.touches[0]!;
    const dx = t.clientX - startX;
    const dy = t.clientY - startY;
    if (Math.abs(dx) > 12 || Math.abs(dy) > 12) moved = true;
    if (moved && dx > 24 && Math.abs(dy) < Math.abs(dx) * MAX_VERTICAL_RATIO) {
      if (e.cancelable) e.preventDefault();
    }
  };

  const onEnd = (e: TouchEvent) => {
    if (!tracking) return;
    tracking = false;
    const t = e.changedTouches[0];
    if (!t || !moved) return;
    const dx = t.clientX - startX;
    const dy = t.clientY - startY;
    if (dx >= THRESHOLD_PX && Math.abs(dy) <= Math.abs(dx) * MAX_VERTICAL_RATIO) {
      goBack();
    }
  };

  const onCancel = () => {
    tracking = false;
  };

  const opts: AddEventListenerOptions = { capture: true, passive: false };
  root.addEventListener("touchstart", onStart as EventListener, opts);
  root.addEventListener("touchmove", onMove as EventListener, opts);
  root.addEventListener("touchend", onEnd as EventListener, opts);
  root.addEventListener("touchcancel", onCancel as EventListener, opts);

  return () => {
    root.removeEventListener("touchstart", onStart as EventListener, opts);
    root.removeEventListener("touchmove", onMove as EventListener, opts);
    root.removeEventListener("touchend", onEnd as EventListener, opts);
    root.removeEventListener("touchcancel", onCancel as EventListener, opts);
  };
}
