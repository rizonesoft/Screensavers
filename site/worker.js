/* One engine and one saver, away from the page. The page asks for a picture; the answer is the picture, or that it is not yet time. */
let engine, cost = 0;
onmessage = async ({data: ask}) => {
  try {
    if (ask.engine) {
      const answer = await fetch(ask.engine);
      if (!answer.ok) throw Error(`the engine answers ${answer.status}`);
      engine = (await WebAssembly.instantiate(await answer.arrayBuffer())).instance.exports;
      postMessage({ready: true});
    }
    const start = performance.now(), {width, height} = ask;
    engine.set(width, height, ask.colour, ask.hours);
    engine.wall(...ask.wall);
    if (ask.open && !engine.open(ask.saver, ask.seed, 30)) throw Error('memory');
    if (cost) engine.cost((cost + ask.shown) * 1000);     // what the last picture took: drawn here, shown there
    cost = 0;
    const said = engine.tick(ask.now * 1000);
    if (said === 2) throw Error('memory');
    if (!said) return postMessage({turn: ask.turn, wait: true});
    const pixels = new Uint8ClampedArray(engine.memory.buffer, engine.pixels(), width * height * 4).slice();
    postMessage({turn: ask.turn, width, height, pixels, level: engine.level(), elapsed: engine.elapsed()}, [pixels.buffer]);
    cost = performance.now() - start;
  } catch (error) {
    postMessage({turn: ask.turn, error: String(error?.message ?? error)});
  }
};
