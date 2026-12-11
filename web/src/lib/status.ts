// Tiny external store for the save badge, so a status change re-renders only the badge and never
// the Excalidraw canvas (a canvas re-render in the middle of a stroke shows up as a hitch).
import type { SaveState } from "../sync/sceneSync";

export interface Status {
  state: SaveState;
  detail?: string;
  /** Ink is kept on this device (the journal works): sending is no risk (INK-113). */
  onDevice?: boolean;
}

/** "Saving…" stays up at least this long, so a fast save is still seen as a save (INK-190). */
export const MIN_SAVING_MS = 800;

export function createStatusStore(
  now: () => number = Date.now,
  later: (cb: () => void, ms: number) => (() => void) | void = (cb, ms) => {
    const id = setTimeout(cb, ms);
    return () => clearTimeout(id);
  },
) {
  let current: Status = { state: "loading" };
  let savingSince: number | null = null; // when the current save started, for the minimum
  let cancelHold: (() => void) | null = null; // a "saved" waiting for the minimum to pass
  const listeners = new Set<() => void>();
  const apply = (state: SaveState, detail?: string) => {
    current = { state, detail, onDevice: current.onDevice };
    listeners.forEach((l) => l());
  };
  const stopHold = () => {
    cancelHold?.();
    cancelHold = null;
  };
  return {
    get: () => current,
    set(state: SaveState, detail?: string) {
      if (current.state === state && current.detail === detail && !cancelHold) return;
      if (state === "saving" || state === "dirty") {
        savingSince ??= now();
        stopHold(); // a new save takes over the wait
        return apply(state, detail);
      }
      if (state === "saved" && savingSince !== null) {
        if (cancelHold) return; // already waiting out the minimum
        const wait = savingSince + MIN_SAVING_MS - now();
        if (wait > 0) {
          cancelHold = later(() => {
            cancelHold = null;
            savingSince = null;
            apply("saved", detail);
          }, wait) || (() => {});
          return;
        }
      }
      savingSince = null;
      stopHold();
      apply(state, detail);
    },
    setDevice(ok: boolean) {
      if (current.onDevice === ok) return;
      current = { ...current, onDevice: ok };
      listeners.forEach((l) => l());
    },
    subscribe(l: () => void) {
      listeners.add(l);
      return () => void listeners.delete(l);
    },
  };
}

export const RISK_LABEL = "Ink only in memory: do not close this tab";

export type StatusTone = "none" | "quiet" | "sending" | "risk";
export interface StatusView {
  tone: StatusTone;
  label: string;
  title?: string;
  /** Extra line shown as visible text (a tablet has no hover). */
  detail?: string;
}

/** What the top bar says for a save state. `onDevice`: the device journal works, so unsent ink is not at risk. */
export function statusView(s: Status, onDevice = false): StatusView {
  const title = s.detail ? { title: s.detail } : {};
  switch (s.state) {
    case "saved":
      return { tone: "quiet", label: "Saved", ...title };
    case "loading":
      return { tone: "none", label: "Loading…" };
    case "dirty":
    case "saving":
      return { tone: "sending", label: "Saving…" }; // in flight, even when the journal already holds the ink (INK-190)
    case "retry":
      return onDevice
        ? { tone: "sending", label: "Kept on this tablet, sending when the network is back" }
        : { tone: "risk", label: RISK_LABEL };
    case "error":
      return { tone: "risk", label: s.detail || RISK_LABEL };
  }
}
