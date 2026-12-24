/* The six panels. One saver runs at a time, in one worker, and only while it can be seen and may move. */
(() => {
  const PANEL = [640, 360], FULL = 1280 * 720, LONGEST = 1280, LOW = .2, BEAT = 3000, SILENT = 5, UNHEARD = 15, GAP = 29, BLUE = '#248cff';
  const main = document.getElementById('main'), files = JSON.parse(main.dataset.files), full = document.getElementById('full'), view = full.querySelector('.view'), big = view.querySelector('canvas');
  const cards = [...document.querySelectorAll('.saver')].map(box => ({
    box, id: +box.dataset.saver, stage: box.querySelector('.stage'), canvas: box.querySelector('.stage canvas'),
    play: box.querySelector('.play'), why: box.querySelector('.why'), title: box.querySelector('h2').textContent, seen: 0,
  }));
  const colour = document.getElementById('colour'), hours = document.getElementById('hours'), calm = matchMedia('(prefers-reduced-motion:reduce)');
  const systemHours = () => /^h2/.test(new Intl.DateTimeFormat(undefined, {hour: 'numeric'}).resolvedOptions().hourCycle ?? 'h23');

  // What was chosen is kept for the next visit. A browser that keeps nothing still works.
  const kept = (() => { try { return JSON.parse(localStorage.getItem('im-savers')) ?? {}; } catch { return {}; } })();
  const keep = () => { try { localStorage.setItem('im-savers', JSON.stringify({colour: colour.value, hours: hours.checked})); } catch {} };
  colour.value = /^#[0-9a-f]{6}$/i.test(kept.colour) ? kept.colour : BLUE;
  hours.checked = typeof kept.hours === 'boolean' ? kept.hours : systemHours();

  let card = null;          // the saver that has the engine
  let chosen = null;        // the one a reader asked for; without one, the panel that is most in view
  let asked = null;         // the one whose Play or full screen was pressed: a wish for less movement does not hold that one back
  let paused = false, low = false, broken = '';
  let worker = null, ready = false, heard = false, quiet = 0, turn = 0, waiting = 0, since = 0, shown = 0, loop = 0, fresh = true, redraw = false, owed = false, size = PANEL;
  const wide = () => full.open, hint = view.querySelector('p');

  const rest = () => broken ? broken
    : document.hidden ? 'It rests while this tab is hidden.'
    : !wide() && !(card?.seen > 0) ? 'It rests out of view.'
    : low ? 'It rests: your battery is low.'
    : paused ? 'Paused.'
    : calm.matches && asked !== card ? 'It rests, because you asked for less movement. Press Play to see it move.' : '';

  const end = why => {
    worker?.terminate();
    clearInterval(waiting);
    worker = null; ready = heard = false; waiting = 0; broken = why; fresh = true;
    if (wide()) leave();
    say();
  };
  const start = () => {
    worker = new Worker(files.worker);
    worker.onmessage = answered;
    worker.onerror = () => end('The savers stay still: this browser could not run the engine.');
    fresh = true;
  };

  function say() {
    const why = rest();
    for (const c of cards) {
      const runs = c === card && !why;
      c.play.textContent = runs ? 'Pause' : 'Play';
      c.play.setAttribute('aria-label', `${runs ? 'Pause' : 'Play'} ${c.title}`);
      c.play.disabled = !!broken;
      const text = c === card ? why || (ready ? '' : 'The engine is on its way.') : broken && c === cards[0] ? why : '';
      if (c.why.textContent !== text) c.why.textContent = text;
      if (c !== card || broken) c.box.classList.remove('moving');
    }
    hint.textContent = why || 'A key, a click or a touch brings you back';
    view.classList.toggle('still', !!why);
    next();
  }

  function pick(to) {
    if (to === card) return say();
    card = to; fresh = true;
    turn++;                 // an answer for the saver before this one is not shown
    say();
  }
  const most = () => {
    if (chosen && !(chosen.seen > 0) && !wide()) chosen = asked = null;
    if (wide()) return;
    pick(chosen ?? cards.reduce((a, b) => b.seen > a.seen + .01 ? b : a));
  };

  // The worker says every second that it is there while its engine is on its way, however long that takes. One that says nothing for 15 seconds
  // is gone, or for 45 when its own file may still be on its way. Beats are counted and not time, because a device that slept has let time pass and no beat.
  const listen = () => {
    clearInterval(waiting);
    quiet = 0;
    waiting = setInterval(() => { if (++quiet >= (heard ? SILENT : UNHEARD)) end('The savers stay still: the engine stopped answering.'); }, BEAT);
  };

  function answered({data}) {
    heard = true;
    if (data.coming) return listen();
    if (data.ready) { ready = true; listen(); return say(); }
    clearInterval(waiting);
    waiting = 0;
    redraw ||= owed && !!data.wait;     // it was too soon after the last picture: a new setting is asked for again, or it would never show at rest
    next();
    if (data.error) return end(data.error === 'memory' ? 'The savers stay still: this device has no memory left for them.' : 'The savers stay still: the engine could not be loaded.');
    if (data.wait || data.turn !== turn) return;
    const begin = performance.now(), canvas = wide() ? big : card.canvas;
    if (canvas.width !== data.width || canvas.height !== data.height) canvas.width = data.width, canvas.height = data.height;
    canvas.getContext('2d', {alpha: false}).putImageData(new ImageData(data.pixels, data.width, data.height), 0, 0);
    (wide() ? view : card.box).classList.add('moving');
    Object.assign(main.dataset, {frames: +(main.dataset.frames ?? 0) + 1, level: data.level, elapsed: Math.round(data.elapsed / 1000), size: `${data.width}x${data.height}`});
    shown = performance.now() - begin;
  }

  function ask(now) {
    const d = new Date(), open = fresh;
    if (!worker) start();
    const first = !worker.told;
    worker.told = true;
    owed = redraw; fresh = redraw = false; since = now;
    listen();
    worker.postMessage({turn, now, open, engine: first && files.engine, saver: card.id, seed: 1 + Math.floor(Math.random() * 0xfffffffe), width: size[0], height: size[1],
      colour: parseInt(colour.value.slice(1), 16), hours: +hours.checked, shown,
      wall: [d.getFullYear(), d.getMonth() + 1, d.getDate(), d.getHours(), d.getMinutes(), d.getSeconds(), d.getMilliseconds()]});
  }

  // The page asks thirty times a second at most, and nothing is awake while the saver rests or a picture is on its way.
  const due = () => card && !broken && !waiting && (!rest() || redraw && !document.hidden && (wide() || card.seen > 0));
  const next = () => { if (!loop && due()) loop = requestAnimationFrame(frame); };
  function frame(now) {
    loop = 0;
    if (!due()) return;
    if (now - since >= GAP || fresh || redraw) ask(now); else next();
  }

  function measure() {
    if (!wide()) return size = PANEL;
    const w = innerWidth * devicePixelRatio, h = innerHeight * devicePixelRatio, fit = Math.min(1, Math.sqrt(FULL / (w * h)), LONGEST / Math.max(w, h));
    return size = [Math.max(1, Math.floor(w * fit)), Math.max(1, Math.floor(h * fit))];
  }
  const changed = () => { measure(); say(); };     // a saver at rest keeps its last picture at any size

  async function fill(c) {
    if (broken) return;
    chosen = asked = c; paused = false;
    view.classList.remove('moving');           // the still picture, until there is one of this saver
    view.querySelector('img').src = c.box.querySelector('img').src;
    full.showModal();
    full.setAttribute('aria-label', `${c.title}, full screen`);
    pick(c); changed();
    full.classList.add('new');
    setTimeout(() => full.classList.remove('new'), 3500);
    try { await view.requestFullscreen({navigationUI: 'hide'}); } catch {}     // refused, as on an iPhone: it fills the window
  }
  let covers = false;       // the browser has given this full screen the whole screen
  function leave() {
    covers = false;
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    if (full.open) full.close();
  }
  full.addEventListener('close', () => { leave(); changed(); most(); });
  full.addEventListener('click', leave);     // the whole press: with half of it, the other half would fall on the panel behind
  document.addEventListener('keydown', event => { if (wide()) event.preventDefault(), leave(); });
  // The browser tells of it late. The end of a full screen that was left already is not the end of a new one, and one that comes after it was left goes again.
  document.addEventListener('fullscreenchange', () => {
    const now = !!document.fullscreenElement, ends = now ? !wide() : covers;
    covers = now && wide();
    if (ends) leave(); else changed();
  });

  for (const c of cards) {
    c.stage.addEventListener('click', () => fill(c));
    c.play.addEventListener('click', () => {
      if (c === card && !rest()) paused = true;
      else { chosen = asked = c; paused = false; pick(c); }
      say();
    });
  }
  const look = new IntersectionObserver(all => {
    for (const {target, intersectionRatio, isIntersecting} of all) cards.find(c => c.stage === target).seen = isIntersecting ? Math.max(intersectionRatio, .001) : 0;
    most();
  }, {threshold: [0, .25, .5, .75, 1]});
  cards.forEach(c => look.observe(c.stage));

  // A new setting shows at once, with one picture when the saver rests.
  const set = control => { keep(); chosen = cards.find(c => c.box.contains(control)); redraw = true; pick(chosen); };
  colour.addEventListener('input', () => set(colour));
  document.getElementById('reset').addEventListener('click', () => { colour.value = BLUE; set(colour); });
  hours.addEventListener('change', () => set(hours));
  addEventListener('resize', changed);
  document.addEventListener('visibilitychange', say);
  calm.addEventListener('change', () => { asked = null; say(); });
  navigator.getBattery?.().then(battery => {
    const read = () => { low = !battery.charging && battery.level <= LOW; say(); };
    battery.addEventListener('levelchange', read);
    battery.addEventListener('chargingchange', read);
    read();
  }).catch(() => {});
  if (typeof WebAssembly !== 'object' || typeof Worker !== 'function') end('The savers stay still: this browser cannot run the engine.');
})();
