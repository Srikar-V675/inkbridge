import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { createStatusStore, statusView, RISK_LABEL, MIN_SAVING_MS } from "../src/lib/status.ts";

describe("statusView", () => {
  it("saved is quiet", () => {
    assert.deepEqual(statusView({ state: "saved", detail: "12 ms" }), { tone: "quiet", label: "Saved", title: "12 ms" });
  });
  it("dirty and saving say Saving… whether or not the journal holds the ink (INK-190)", () => {
    for (const state of ["dirty", "saving"] as const) {
      assert.deepEqual(statusView({ state }), { tone: "sending", label: "Saving…" });
      assert.deepEqual(statusView({ state }, true), { tone: "sending", label: "Saving…" });
    }
  });
  it("a save shows Saving… for a minimum time before Saved", () => {
    let t = 0;
    const timers: [() => void, number][] = [];
    const store = createStatusStore(() => t, (cb, ms) => void timers.push([cb, ms]));
    store.set("saving");
    t = 100;
    store.set("saved");
    assert.equal(store.get().state, "saving"); // held
    assert.deepEqual(timers.map(([, ms]) => ms), [MIN_SAVING_MS - 100]);
    t = MIN_SAVING_MS;
    timers[0][0]();
    assert.equal(store.get().state, "saved");
  });
  it("a new save cancels a Saved that was waiting out the minimum", () => {
    let t = 0;
    let cancelled = false;
    const store = createStatusStore(() => t, () => () => void (cancelled = true));
    store.set("saving");
    t = 100;
    store.set("saved");
    store.set("saving");
    assert.equal(cancelled, true);
    assert.equal(store.get().state, "saving");
  });
  it("a save that already waited the minimum shows Saved at once", () => {
    let t = 0;
    const store = createStatusStore(() => t, () => assert.fail("no hold expected"));
    store.set("saving");
    t = MIN_SAVING_MS;
    store.set("saved");
    assert.equal(store.get().state, "saved");
  });
  it("a failed save is shown at once, not held as Saving…", () => {
    let t = 0;
    const store = createStatusStore(() => t, () => assert.fail("no hold expected"));
    store.set("saving");
    t = 10;
    store.set("retry", "Offline, retrying");
    assert.equal(store.get().state, "retry");
  });
  it("retry is the alarm while nothing is stored on the device", () => {
    const v = statusView({ state: "retry", detail: "Offline, retrying" });
    assert.equal(v.tone, "risk");
    assert.equal(v.label, "Ink only in memory: do not close this tab");
    assert.equal(RISK_LABEL, v.label);
  });
  it("retry is soft-ink once the ink is kept on the device", () => {
    const v = statusView({ state: "retry" }, true);
    assert.equal(v.tone, "sending");
    assert.equal(v.label, "Kept on this tablet, sending when the network is back");
  });
  it("error shows its own words in the alarm, or the risk line when it has none", () => {
    assert.deepEqual(statusView({ state: "error", detail: "Save rejected (422); changes are not saved yet" }), {
      tone: "risk", label: "Save rejected (422); changes are not saved yet",
    });
    assert.equal(statusView({ state: "error" }).label, RISK_LABEL);
  });
  it("loading has no dot", () => {
    assert.equal(statusView({ state: "loading" }).tone, "none");
  });
  it("the store keeps onDevice across state changes and notifies on setDevice", () => {
    const store = createStatusStore();
    let n = 0;
    store.subscribe(() => n++);
    store.setDevice(true);
    store.set("saved");
    assert.equal(store.get().onDevice, true);
    store.setDevice(true);
    assert.equal(n, 2);
  });
});
