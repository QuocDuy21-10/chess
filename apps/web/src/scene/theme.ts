export const PALETTE = {
  lightTile: '#E8DCC4', // ivory
  darkTile: '#6B4A2F', // walnut
  base: '#3A2617', // dark walnut frame
  red: '#B91C1C',
  blue: '#1D4ED8',
  steel: '#CBD5E1',
  gold: '#EAB308',
  wood: '#7C4A1E',
  cloth: '#F1F5F9',
  skin: '#E8B796',
  selected: '#D9B86A', // gold
  lastMove: '#4E8F72', // soft emerald
  check: '#D2483F',
  marker: '#2FA37B', // emerald
  background: '#1A2233', // navy dusk; the fog fades the earth beyond the wall into it
  stone: '#8C8279',
  stoneDark: '#5C554E',
  earth: '#3B3026',
  roof: '#4B4F5C',
  iron: '#3F3F46',
  flame: '#FFA040',
  sun: '#FFD9B0',
  skyFill: '#7F93B8',
  sandstone: '#B89562',
  sandstoneDark: '#8A6B40',
  lapis: '#1F4E9C',
  ochre: '#A4442A',
  nile: '#2E4A5A',
  palm: '#3E5A34',
  haze: '#4A4650', // a far pyramid, halfway into the dusk
  brick: '#8E4B32', // Lý–Trần fired brick
  lacquer: '#9E1C1C', // sơn son, red lacquer
  tile: '#3A3330', // roof tiles
  bronze: '#8C6A3A',
  limestone: '#4C5450', // a far karst peak, halfway into the dusk
  loess: '#A08458', // rammed earth (hangtu)
  blackLacquer: '#1E1714', // the Qin's colour
  farHill: '#3E463E', // a far hill, halfway into the dusk
  farWall: '#5C574F', // the Great Wall, halfway into the dusk
} as const;

export const TEAM = { w: PALETTE.red, b: PALETTE.blue } as const;

// Starting values, tuned by eye.
export const TIMING = {
  walkSquaresPerSec: 3,
  walkMinMs: 250,
  hopMs: 500,
  hopHeight: 0.6,
  attackMs: 700,
  impactAt: 0.6, // fraction of the attack clip at which the defender is struck
  hitMs: 300, // the defender's recoil, before it falls
  dieMs: 700,
  promoteMs: 300,
  turnMs: 150,
} as const;

export const walkMs = (distance: number) =>
  Math.max(TIMING.walkMinMs, (distance / TIMING.walkSquaresPerSec) * 1000);

export const STAND_OFF = 0.7; // squares between attacker and defender during a fight

// fitAspect: the narrowest width/height at which `fov` still shows the whole board
export const CAMERA = {
  position: [0, 6.88, 11.58] as [number, number, number],
  target: [0, 0.4, -0.6] as [number, number, number], // above and beyond the centre, so the far wall is in frame
  fov: 36,
  fitAspect: 1.45,
  maxDistance: 14,
  focusMs: 400,
  focusAmount: 0.45, // how far the camera travels from home toward a fight
  introMs: 1200,
  introScale: 1.6, // the opening descent starts this many times farther out than home
  checkmateMs: 1200,
  orbitSecondsPerTurn: 90, // the slow circle behind the lobby
};

export const COURTYARD = {
  floorY: -1.1, // the flagstones' top: the dais's two 0.3 steps rise from here to the walnut base's bottom at -0.5
  wallRadius: 12,
  wallHeight: 3,
  merlonHeight: 0.5,
} as const;
