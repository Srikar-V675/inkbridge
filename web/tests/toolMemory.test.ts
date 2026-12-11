import assert from "node:assert/strict";
import { describe, it } from "node:test";
import { loadTool, saveTool } from "../src/lib/toolMemory.ts";

function store(initial: Record<string, string> = {}) {
  const data = { ...initial };
  return {
    data,
    getItem: (k: string) => data[k] ?? null,
    setItem: (k: string, v: string) => void (data[k] = v),
  };
}

describe("per-device tool memory", () => {
  it("returns null when nothing is saved", () => {
    assert.equal(loadTool(store()), null);
  });

  it("round-trips the tool, ink colour and stroke width", () => {
    const s = store();
    saveTool(s, { tool: "rectangle", strokeColor: "#2e2d2b", strokeWidth: 4, opacity: 100 });
    assert.deepEqual(loadTool(s), { tool: "rectangle", strokeColor: "#2e2d2b", strokeWidth: 4, opacity: 100 });
  });

  it("keeps the opacity, so a highlighter comes back as one", () => {
    const s = store();
    saveTool(s, { tool: "freedraw", strokeColor: "#e6c384", strokeWidth: 4, opacity: 40 });
    assert.equal(loadTool(s)?.opacity, 40);
  });

  it("does not remember the eraser, lasso or hand: the last drawing tool stays", () => {
    const s = store();
    saveTool(s, { tool: "arrow", strokeColor: "#000", strokeWidth: 2, opacity: 100 });
    for (const tool of ["eraser", "lasso", "hand"]) saveTool(s, { tool, strokeColor: "#000", strokeWidth: 2, opacity: 100 });
    assert.equal(loadTool(s)?.tool, "arrow");
  });

  it("ignores corrupt or unknown saved values", () => {
    assert.equal(loadTool(store({ "inkbridge-tool": "{nope" })), null);
    const badTool = JSON.stringify({ tool: "bogus", strokeColor: "#000", strokeWidth: 2, opacity: 100 });
    assert.equal(loadTool(store({ "inkbridge-tool": badTool })), null);
    const badWidth = JSON.stringify({ tool: "freedraw", strokeColor: "#000", strokeWidth: "x", opacity: 100 });
    assert.equal(loadTool(store({ "inkbridge-tool": badWidth })), null);
    const noOpacity = JSON.stringify({ tool: "freedraw", strokeColor: "#000", strokeWidth: 2 });
    assert.equal(loadTool(store({ "inkbridge-tool": noOpacity })), null);
  });

  it("does not throw when the store is blocked", () => {
    const blocked = { getItem: () => { throw new Error("blocked"); }, setItem: () => { throw new Error("blocked"); } };
    assert.equal(loadTool(blocked), null);
    assert.doesNotThrow(() => saveTool(blocked, { tool: "freedraw", strokeColor: "#000", strokeWidth: 1, opacity: 100 }));
  });
});
