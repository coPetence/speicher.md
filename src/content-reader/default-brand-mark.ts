import { readFileSync } from 'node:fs';
import { join } from 'node:path';

export const DEFAULT_BRAND_MARK_URL = '/favicon.png';

// Resolves to the repository root from both src/content-reader and dist/content-reader
const DEFAULT_BRAND_MARK_PATH = join(__dirname, '..', '..', '.github', 'assets', 'favicon.png');

let defaultBrandMarkBytes: Buffer | undefined;

export function readDefaultBrandMarkBytes(): Buffer {
  defaultBrandMarkBytes ??= readFileSync(DEFAULT_BRAND_MARK_PATH);
  return defaultBrandMarkBytes;
}

export function renderDefaultBrandMarkImage(className: string): string {
  return `<img class="${className}" src="${DEFAULT_BRAND_MARK_URL}" alt="" />`;
}
