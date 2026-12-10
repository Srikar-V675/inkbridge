// Per-device memory of the drawing tool, ink colour, stroke width and opacity (INK-189). Opacity is how the
// rail tells a highlighter from a pen. Like view.ts it lives in localStorage, never the server, and every access
// tolerates a missing or blocked store.
export interface ToolMemory {
  tool: string;
  strokeColor: string;
  strokeWidth: number;
  opacity: number;
}
type Store = Pick<Storage, "getItem" | "setItem">;
const KEY = "inkbridge-tool";
// Only drawing tools are remembered. Excalidraw drops the eraser, lasso and hand on load, so they would come back as selection.
const TOOLS = new Set(["selection", "rectangle", "diamond", "ellipse", "arrow", "line", "freedraw", "text"]);
export const isDrawingTool = (tool: string) => TOOLS.has(tool);

export function loadTool(storage: Store): ToolMemory | null {
  try {
    const raw = storage.getItem(KEY);
    if (!raw) return null;
    const v = JSON.parse(raw) as Partial<ToolMemory>;
    if (typeof v.tool !== "string" || !TOOLS.has(v.tool)) return null;
    if (typeof v.strokeColor !== "string" || !v.strokeColor) return null;
    if (typeof v.strokeWidth !== "number" || !Number.isFinite(v.strokeWidth) || v.strokeWidth <= 0) return null;
    if (typeof v.opacity !== "number" || !Number.isFinite(v.opacity) || v.opacity < 0 || v.opacity > 100) return null;
    return { tool: v.tool, strokeColor: v.strokeColor, strokeWidth: v.strokeWidth, opacity: v.opacity };
  } catch {
    return null;
  }
}

export function saveTool(storage: Store, memory: ToolMemory) {
  try {
    // A non-drawing tool (eraser, lasso, hand) keeps the last drawing tool instead.
    const tool = isDrawingTool(memory.tool) ? memory.tool : (loadTool(storage)?.tool ?? "freedraw");
    storage.setItem(KEY, JSON.stringify({ ...memory, tool }));
  } catch {
    // blocked storage: the tool is simply not remembered
  }
}
