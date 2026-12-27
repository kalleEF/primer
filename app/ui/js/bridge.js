// @ts-check
/**
 * The way from the interface to the program. This is the only script that knows Tauri. The web app has
 * a file with the same name in `web/ui/js`, which takes this place.
 */

/**
 * @type {{
 *   invoke: (command: string, args?: Record<string, unknown>) => Promise<any>,
 *   Channel: new () => { onmessage: (message: any) => void },
 * }}
 */
// @ts-ignore Tauri provides this object.
export const { invoke, Channel } = window.__TAURI__.core;
