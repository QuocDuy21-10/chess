// The civilizations a game can field. Both the browser and the game server import this file.
// A civilization joins CIV_IDS in the same pull request as its models, music and courtyard half,
// so every id listed here works.

export const CIV_IDS = ['medieval', 'egypt', 'daiviet', 'china'] as const;
export type CivId = (typeof CIV_IDS)[number];
export const DEFAULT_CIV: CivId = 'medieval';

/** True for the id of a civilization this build ships. */
export const isCivId = (value: unknown): value is CivId => (CIV_IDS as readonly unknown[]).includes(value);
