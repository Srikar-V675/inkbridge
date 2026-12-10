import type { ToolMemory } from "./toolMemory.ts";
import type { View } from "./view.ts";

type Flags = { EXCALIDRAW_THROTTLE_RENDER?: boolean; EXCALIDRAW_ASSET_PATH?: string };

/** Set the globals Excalidraw reads (INK-101). `base` is Vite's BASE_URL, ending in "/". */
export function configureExcalidraw(win: object, base: string): void {
  const w = win as Flags;
  w.EXCALIDRAW_THROTTLE_RENDER = true; // as excalidraw.com runs it
  w.EXCALIDRAW_ASSET_PATH = `${base}excalidraw-assets/`; // fonts come from our own server, not esm.sh
}

/**
 * Initial appState: pen mode on (the pen draws, fingers pan), a see-through canvas so the paper dots
 * behind it show (INK-117), plus the remembered view and tool if any.
 */
export function initialAppState(view: View | null, tool: ToolMemory | null = null) {
  return {
    penMode: true,
    viewBackgroundColor: "transparent",
    ...(view && { scrollX: view.scrollX, scrollY: view.scrollY, zoom: { value: view.zoom as never } }),
    ...(tool && {
      activeTool: { type: tool.tool, customType: null, locked: false, lastActiveTool: null },
      currentItemStrokeColor: tool.strokeColor,
      currentItemStrokeWidth: tool.strokeWidth,
      currentItemOpacity: tool.opacity,
    }),
  };
}
