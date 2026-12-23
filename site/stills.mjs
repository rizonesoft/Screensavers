/* One picture of each saver as raw pixels: node site/stills.mjs <folder with engine.wasm> <width> <height> <seed> <moment in ms> <colour> */
import {readFileSync, writeFileSync} from 'node:fs';
import {join} from 'node:path';

const folder = process.argv[2], [width, height, seed, moment, colour] = process.argv.slice(3).map(Number);
const {instance: {exports: engine}} = await WebAssembly.instantiate(readFileSync(join(folder, 'engine.wasm')));
engine.set(width, height, colour, 1);
engine.wall(2026, 12, 17, 10, 8, 36, 0);     // the moment of the clock in design/SPEC.md
for (let saver = 0; saver < 6; saver++) {
  const at = engine.still(saver, seed, moment);
  if (!at) throw Error(`saver ${saver} draws nothing`);
  writeFileSync(join(folder, `${saver}.rgba`), new Uint8Array(engine.memory.buffer, at, width * height * 4));
}
