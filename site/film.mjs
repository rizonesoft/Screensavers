/* The page's engine as a film: node site/film.mjs <engine.wasm> <saver> <seed> <width> <height> <frames> <rate> <colour> <24 hours> writes raw RGBA to standard output. */
import {readFileSync, writeSync} from 'node:fs';

const [file, ...rest] = process.argv.slice(2), [saver, seed, width, height, frames, rate, colour, hours] = rest.map(Number);
const {instance: {exports: engine}} = await WebAssembly.instantiate(readFileSync(file));
engine.set(width, height, colour, hours);
const wall = ms => engine.wall(2026, 12, 17, 10, 8 + Math.floor((36000 + ms) / 60000), Math.floor((36000 + ms) / 1000) % 60, Math.floor(ms) % 1000);
wall(0);
if (!engine.open(saver, seed, 60)) throw Error('the saver does not open');
for (let i = 0; i < frames; i++) {
  const ms = i * 1000 / rate;
  wall(ms);
  const said = engine.tick(Math.floor(ms * 1000));
  if (said === 2 || !said && !i) throw Error(`picture ${i} is refused`);
  const picture = new Uint8Array(engine.memory.buffer, engine.pixels(), width * height * 4);
  for (let at = 0; at < picture.length;) at += writeSync(1, picture, at);
}
