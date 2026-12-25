/* What only this website does: six savers of the program's own engine, one at a time, at rest when they should be, and a still picture when they cannot run. */
import {join} from 'node:path';
import {readFileSync} from 'node:fs';

const NAMES = ['silk', 'aurora', 'drift', 'starfield', 'glyphfall', 'clock'];

/* Whatever breaks off in a context names it, as each fault does, so that check.mjs keeps the trace of the one it was found in: several are open at a time below. */
export const within = async (context, act) => { try { return await act(); } catch (error) { error.context ??= context; throw error; } };

export default async function ({browser, engine, address, say, folder, shots}) {
  const visit = async (options = {}, before = null) => {
    const context = await browser.newContext({viewport: {width: 1280, height: 900}, ...options});
    return within(context, async () => {
      const page = await context.newPage();
      page.on('pageerror', e => say(`${engine}: ${e.message}`, context));
      if (before) await before(page, context);
      await page.goto(address, {waitUntil: 'load'});
      return {context, page};
    });
  };
  const frames = page => page.evaluate(() => +(document.getElementById('main').dataset.frames ?? 0));
  const more = (page, what, from, limit = 20000) => page.waitForFunction(n => +(document.getElementById('main').dataset.frames ?? 0) > n, from, {timeout: limit}).then(() => true, async () => { say(`${engine}: ${what}: no new picture. ${await page.evaluate(() => [...document.querySelectorAll('.why')].map(w => w.textContent).join(' '))}`, page.context()); return false; });
  const still = async (page, what) => {
    await page.waitForTimeout(400);           // a picture that was on its way
    const from = await frames(page);
    await page.waitForTimeout(700);
    if (await frames(page) !== from) say(`${engine}: ${what}: it still draws`, page.context());
  };
  const card = (page, name) => page.locator(`.saver[data-name=${name}]`);
  // A panel that comes into view may start by itself just before the button is pressed, which would then pause it.
  const run = async box => {
    await box.scrollIntoViewIfNeeded();
    for (let turn = 0; turn < 3; turn++) {
      await box.page().waitForTimeout(300);
      if (await box.locator('.play').textContent() === 'Pause') return;
      await box.locator('.play').click();
    }
  };
  // The light of the picture that is shown, as one number for each of 64 fields.
  const look = (page, where) => page.evaluate(selector => {
    const from = document.querySelector(selector), to = document.createElement('canvas'), pen = to.getContext('2d');
    to.width = to.height = 8; pen.drawImage(from, 0, 0, 8, 8);
    return [...pen.getImageData(0, 0, 8, 8).data];
  }, where);
  const apart = (a, b) => a.reduce((most, v, i) => Math.max(most, Math.abs(v - b[i])), 0);
  const says = (page, text, what, limit = 25000) => page.waitForFunction(t => [...document.querySelectorAll('.why')].some(w => w.textContent.includes(t)), text, {timeout: limit}).catch(() => say(`${engine}: ${what}: the page does not say "${text}"`, page.context()));
  const filled = async (page, what) => {
    await page.waitForFunction(() => document.getElementById('full').open && document.querySelector('.view').classList.contains('moving') && document.getElementById('main').dataset.size !== '640x360', null, {timeout: 20000}).catch(() => say(`${engine}: ${what}: does not fill the screen`, page.context()));
    const [w, h] = (await page.evaluate(() => document.getElementById('main').dataset.size)).split('x').map(Number);
    if (w * h > 1280 * 720 || Math.max(w, h) > 1280) say(`${engine}: ${what}: a full screen of ${w} x ${h}`, page.context());
    return [w, h];
  };
  const left = (page, what) => page.waitForFunction(() => !document.getElementById('full').open && !document.fullscreenElement, null, {timeout: 5000}).catch(() => say(`${engine}: ${what}: is not left`, page.context()));
  const stands = async (page, what) => {
    if (!await page.evaluate(() => [...document.querySelectorAll('.stage img')].every(i => i.naturalWidth) && !document.querySelector('.saver.moving'))) say(`${engine}: ${what}: a still picture is gone`, page.context());
  };

  // The browser's own box for a colour is no part of the page, so what is asked is that each way opens it, and that the colour it gives is drawn.
  const settings = async (page, way, press) => {
    const canvas = name => `.saver[data-name=${name}] canvas`, warm = async () => { const all = await look(page, canvas('glyphfall')); let r = 0, b = 0; for (let k = 0; k < all.length; k += 4) r += all[k], b += all[k + 2]; return r > b; };
    const after = async (what, act) => { await act(); await more(page, what, await frames(page) + 1); };      // one picture may be on its way still
    await card(page, 'clock').scrollIntoViewIfNeeded();
    const was = await page.isChecked('#hours');
    await after(`the clock's switch by ${way}`, () => press(page.locator('#hours'), 'Space'));
    if (await page.isChecked('#hours') === was || await page.evaluate(() => JSON.parse(localStorage.getItem('im-savers')).hours) === was) say(`${engine}: the clock's switch does nothing by ${way}`);
    await card(page, 'glyphfall').scrollIntoViewIfNeeded();
    await page.evaluate(() => { window.opened = 0; document.getElementById('colour').addEventListener('click', event => { window.opened++; event.preventDefault(); }, {once: true}); });
    await press(page.locator('#colour'), 'Space');
    if (await page.evaluate(() => window.opened) !== 1) say(`${engine}: the colour does not open by ${way}`);
    await after(`a colour by ${way}`, () => page.fill('#colour', '#ff2010'));
    if (!await warm()) say(`${engine}: a colour by ${way} does not show`);
    await after(`Reset by ${way}`, () => press(page.locator('#reset'), 'Enter'));
    if (await page.inputValue('#colour') !== '#248cff' || await warm()) say(`${engine}: Reset by ${way} does not bring the blue back`);
  };

  // Each starts by a pointer on Play, moves, fills the screen and is left again: by mouse and by keyboard.
  const {context, page} = await visit();
  await more(page, 'the first panel by itself', 3);
  for (const name of NAMES) {
    const box = card(page, name), panel = `.saver[data-name=${name}] canvas`;
    await run(box);
    await page.waitForFunction(n => document.querySelector(`.saver[data-name=${n}]`).classList.contains('moving'), name, {timeout: 20000}).catch(() => say(`${engine}: ${name} does not start`));
    const first = await look(page, panel);
    await more(page, name, await frames(page) + 25);
    if (!apart(first, await look(page, panel))) say(`${engine}: ${name} does not move`);
    if (await page.evaluate(() => document.querySelectorAll('.saver.moving').length) !== 1 || page.workers().length !== 1) say(`${engine}: ${name}: more than one saver is alive`);
    if (await page.evaluate(() => document.getElementById('main').dataset.size) !== '640x360') say(`${engine}: ${name}: a panel is not 640 x 360`);
    for (const way of ['mouse', 'keyboard']) {
      if (way === 'keyboard') { await box.locator('.stage').focus(); await page.keyboard.press('Enter'); } else await box.locator('.stage').click();
      await filled(page, `${name} by ${way}`);
      if (engine !== 'webkit' && !await page.waitForFunction(() => document.fullscreenElement, null, {timeout: 5000}).catch(() => 0)) say(`${engine}: ${name} by ${way}: only the window is filled`);
      if (!Math.max(...await look(page, '#full canvas').then(all => all.filter((_, k) => k % 4 < 3)))) say(`${engine}: ${name}: the full screen is black`);
      if (shots && engine === 'chromium' && name === 'drift') await page.screenshot({path: join(shots, 'full.png')});
      if (way === 'keyboard') await page.keyboard.press('a'); else await page.mouse.click(300, 300);
      await left(page, `${name} by ${way}`);
    }
  }

  // The settings are those of the program, show at once and are kept.
  const rain = '.saver[data-name=glyphfall] canvas', other = NAMES.filter(n => n !== 'glyphfall' && n !== 'clock');
  for (const name of other) if (!(await card(page, name).textContent()).includes('No settings')) say(`${engine}: ${name} does not say that it has no settings`);
  await card(page, 'glyphfall').scrollIntoViewIfNeeded();
  const red = async () => { const all = await look(page, rain); let r = 0, b = 0; for (let k = 0; k < all.length; k += 4) r += all[k], b += all[k + 2]; return r > b; };
  await page.fill('#colour', '#ff2010');
  await page.waitForTimeout(100);
  await more(page, 'a new colour', await frames(page));
  if (!await red()) say(`${engine}: Glyphfall does not take its colour`);
  await page.focus('#hours'); const was = await page.isChecked('#hours'); await page.keyboard.press('Space');
  await page.reload({waitUntil: 'load'});
  if (await page.inputValue('#colour') !== '#ff2010' || await page.isChecked('#hours') === was) say(`${engine}: a setting is not kept`);
  await page.focus('#reset'); await page.keyboard.press('Enter');
  await more(page, 'Reset', await frames(page) + 1);
  if (await page.inputValue('#colour') !== '#248cff' || await red()) say(`${engine}: Reset does not bring the blue back`);
  await settings(page, 'mouse', control => control.click());
  await settings(page, 'keyboard', async (control, key) => { await control.focus(); await page.keyboard.press(key); });

  // Pause, out of view, a hidden tab, and back.
  await card(page, 'glyphfall').locator('.play').click();
  if (await card(page, 'glyphfall').locator('.play').textContent() !== 'Play') say(`${engine}: Pause does not say Play`);
  await still(page, 'paused');
  await card(page, 'glyphfall').locator('.play').click();
  await more(page, 'Play after Pause', await frames(page) + 1);
  await page.evaluate(() => { document.body.style.paddingTop = '4000px'; scrollTo(0, 0); });
  await still(page, 'out of view');
  await page.evaluate(() => { document.body.style.paddingTop = ''; });
  await more(page, 'back in view', await frames(page) + 1);
  const hide = state => page.evaluate(s => { Object.defineProperty(document, 'hidden', {configurable: true, get: () => s}); document.dispatchEvent(new Event('visibilitychange')); }, state);
  await hide(true); await still(page, 'a hidden tab');
  await hide(false); await more(page, 'the tab again', await frames(page) + 1);
  await context.close();

  // A phone: by touch, upright, each of the six.
  const phone = await visit({viewport: {width: 390, height: 844}, hasTouch: true, deviceScaleFactor: 3, ...(engine === 'firefox' ? {} : {isMobile: true})});
  await more(phone.page, 'on a phone', 2);
  for (const name of NAMES) {
    await card(phone.page, name).locator('.stage').tap();
    const [w, h] = await filled(phone.page, `${name} by touch`);
    if (h <= w && await phone.page.evaluate(() => innerHeight > innerWidth)) say(`${engine}: a phone held upright gets ${w} x ${h}`);
    await phone.page.touchscreen.tap(200, 400);
    await left(phone.page, `${name} by touch`);
    await phone.page.waitForTimeout(400);
    if (await phone.page.evaluate(() => document.getElementById('full').open)) say(`${engine}: the touch that leaves ${name} opens it again`);
  }
  await settings(phone.page, 'touch', control => control.tap());
  await phone.context.close();

  // The first visit tells the hour as the reader's system does.
  for (const [locale, day] of [['en-US', false], ['de-DE', true]]) {
    const first = await visit({locale});
    if (await first.page.isChecked('#hours') !== day) say(`${engine}: a first visit in ${locale} does not have ${day ? 24 : 12} hours`);
    await first.context.close();
  }

  // Less movement: nothing moves until Play, and Play is for that saver alone. A setting still shows, once.
  const calm = await visit({reducedMotion: 'reduce'}, page => page.addInitScript(() => {
    window.woken = 0;
    const real = requestAnimationFrame;
    window.requestAnimationFrame = run => { window.woken++; return real(run); };
    Date.prototype.getHours = () => 21;      // from ten to one both ways of telling the hour look the same
  }));
  await still(calm.page, 'less movement');
  if (await frames(calm.page) || await calm.page.evaluate(() => window.woken)) say(`${engine}: less movement: it is awake`);
  await says(calm.page, 'less movement', 'less movement');
  await card(calm.page, 'glyphfall').locator('.play').click();
  await more(calm.page, 'Play with less movement', 2);
  await calm.page.check('#hours');
  await calm.page.waitForFunction(() => document.querySelector('.saver[data-name=clock]').classList.contains('moving'), null, {timeout: 10000}).catch(() => say(`${engine}: a setting does not show at rest`));
  await still(calm.page, 'the saver that was not asked to move');
  const day = await look(calm.page, '.saver[data-name=clock] canvas'), last = await frames(calm.page);
  await calm.page.uncheck('#hours');
  if (await more(calm.page, '12 hours', last) && !apart(day, await look(calm.page, '.saver[data-name=clock] canvas'))) say(`${engine}: 24 hours look like 12`);
  await calm.page.setViewportSize({width: 1000, height: 700});
  await still(calm.page, 'another size at rest');
  await calm.page.emulateMedia({reducedMotion: 'no-preference'});
  await more(calm.page, 'movement that is wished for again', await frames(calm.page) + 5);
  await calm.page.emulateMedia({reducedMotion: 'reduce'});
  await still(calm.page, 'less movement while it runs');
  await calm.context.close();

  // A setting that comes sooner after the last picture than the engine draws the next one is shown all the same.
  const worker = readFileSync(join(folder, 'worker.js'), 'utf8'), soon = worker.replace('if (!said)', 'if (!said || ask.hours !== engine.told && (engine = {...engine, told: ask.hours}))');
  if (soon === worker) say(`${engine}: the worker has no answer for a picture that comes too soon`);
  const quick = await visit({reducedMotion: 'reduce'}, page => page.route('**/worker.js*', route => route.fulfill({contentType: 'text/javascript', body: soon})));
  await quick.page.setChecked('#hours', !await quick.page.isChecked('#hours'));
  await more(quick.page, 'a setting that came too soon', 0);
  await quick.context.close();

  // A battery at a fifth rests it, a plug starts it, and Play does not go over it.
  const power = await visit({}, page => page.addInitScript(() => {
    window.battery = Object.assign(new EventTarget(), {charging: false, level: .2});
    navigator.getBattery = async () => window.battery;
  }));
  await says(power.page, 'battery is low', 'a low battery');
  await still(power.page, 'a low battery');
  await card(power.page, 'aurora').locator('.play').click();
  await still(power.page, 'Play on a low battery');
  await card(power.page, 'drift').locator('.stage').click();
  if (!await power.page.evaluate(() => { const i = document.querySelector('.view img'); return i.src.endsWith('/stills/drift.jpg') && getComputedStyle(document.querySelector('.view canvas')).opacity === '0' && document.querySelector('.view p').textContent.includes('battery'); })) say(`${engine}: a low battery fills the screen with nothing`);
  await still(power.page, 'a full screen on a low battery');
  await power.page.keyboard.press('Escape');
  await left(power.page, 'a full screen on a low battery');
  const before = await frames(power.page);
  await power.page.evaluate(() => { window.battery.charging = true; window.battery.dispatchEvent(new Event('chargingchange')); });
  await more(power.page, 'a battery that charges', before + 1);
  await power.context.close();

  // A slow device: the loop draws smaller, no smaller than half, and its time goes on. Then it is fast again, and the picture is whole again.
  // The first cost is this computer's own with 60 ms on it. That of the fast device is given, because a browser without a graphics card is none.
  const slow = await visit({}, page => page.route('**/worker.js*', route => route.fulfill({contentType: 'text/javascript', body: `let quick = false; new BroadcastChannel('device').onmessage = () => { quick = true; };
${worker.replace('const said =', 'const until = performance.now() + (quick ? 0 : 60); while (performance.now() < until);\n    const said =').replace('(cost + ask.shown) * 1000', '(quick ? 5 : cost + ask.shown) * 1000')}`})));
  const at = (level, limit) => slow.page.waitForFunction(n => document.getElementById('main').dataset.level === n, level, {timeout: limit}).then(() => true, () => false);
  // A picture drawn at half size is laid out between its own points. Two neighbours on each side of a point then give the same point, and in one that was drawn whole they do not.
  // Both ways are asked, across and down: the larger share of the two when it should be half, the smaller when it should be whole.
  const halves = () => slow.page.evaluate(() => [false, true].map(down => {
    const canvas = document.querySelector('.saver[data-name=starfield] canvas'), {width, height} = canvas, all = canvas.getContext('2d').getImageData(0, 0, width, height).data;
    const [along, across] = down ? [height, width] : [width, height], small = along / 2, step = (small - 1) / (along - 1);
    let off = 0, seen = 0;
    for (let line = 0; line < across; line++) for (let i = 1; i < small - 1; i++) {
      const x = Math.floor(i / step), near = [x - 1, x, x + 1, x + 2].map(at => [at * step - i, all[4 * (down ? at * width + line : line * width + at) + 1]]);
      const [a, b, c, d] = near, left = b[1] - (b[1] - a[1]) / (b[0] - a[0]) * b[0], right = c[1] - (d[1] - c[1]) / (d[0] - c[0]) * c[0];
      if (Math.max(...near.map(n => n[1])) - Math.min(...near.map(n => n[1])) > 24) { seen++; if (Math.abs(left - right) > 4) off++; }
    }
    return seen ? off / seen : -1;
  }));
  await run(card(slow.page, 'starfield'));
  await slow.page.waitForFunction(() => document.querySelector('.saver[data-name=starfield]').classList.contains('moving'), null, {timeout: 20000}).catch(() => say(`${engine}: Starfield does not start on a slow device`));
  if (!await at('4', 40000)) say(`${engine}: a slow device does not come to half`);
  const time = () => slow.page.evaluate(() => +document.getElementById('main').dataset.elapsed), then = await time(), half = await halves();
  if (!half.every(share => share >= 0 && share < .02)) say(`${engine}: a slow device does not draw at half size: ${half}`);
  await slow.page.waitForFunction(n => +document.getElementById('main').dataset.elapsed > n + 1500, then, {timeout: 60000}).catch(() => say(`${engine}: time stands still on a slow device`));
  await slow.page.evaluate(() => { new BroadcastChannel('device').postMessage('quick'); });
  if (!await at('0', 90000)) say(`${engine}: a device that is fast again does not draw whole pictures`);
  const whole = await halves();
  if (!whole.every(share => share > .2)) say(`${engine}: a device that is fast again still draws at half size: ${whole}`);
  await slow.context.close();

  // A slow connection: the engine is longer on its way than a silent one is waited for, and still it comes.
  // And WebAssembly.instantiate never answers, as it does now and then in a worker of WebKit.
  const far = await visit({}, async page => {
    await page.route('**/engine.wasm*', async route => { await new Promise(done => setTimeout(done, 17000)); await route.continue(); });
    await page.route('**/worker.js*', async route => {
      const answer = await route.fetch();
      await route.fulfill({response: answer, body: 'WebAssembly.instantiate = () => new Promise(() => {});\n' + await answer.text()});
    });
  });
  await says(far.page, 'on its way', 'an engine on its way');
  await stands(far.page, 'an engine on its way');
  await more(far.page, 'an engine that comes late', 5, 60000);
  await far.context.close();

  // What can go wrong: the still pictures stay and the page says why.
  const wrong = {
    'no engine': [page => page.route('**/engine.wasm*', route => route.abort()), 'could not be loaded'],
    'no WebAssembly': [page => page.addInitScript(() => { delete window.WebAssembly; }), 'cannot run the engine'],
    'a broken engine': [page => page.route('**/engine.wasm*', route => route.fulfill({body: 'no engine'})), 'could not be loaded'],
    'no memory': [page => page.route('**/worker.js*', route => route.fulfill({contentType: 'text/javascript', body: worker.replace('!engine.open(', '!!engine.open(')})), 'no memory'],
    'a worker that ends before its first word': [page => page.route('**/worker.js*', route => route.fulfill({contentType: 'text/javascript', body: 'close();'})), 'stopped answering', 60000],
    'a worker that ends while its engine is on its way': [async page => {
      await page.route('**/engine.wasm*', () => {});
      await page.route('**/worker.js*', route => route.fulfill({contentType: 'text/javascript', body: worker.replace('const answer =', 'setTimeout(close, 2500);\n      const answer =')}));
    }, 'stopped answering', 40000],
    'a worker that ends': [page => page.route('**/worker.js*', route => route.fulfill({contentType: 'text/javascript', body: worker.replace('const start =', 'if (engine.elapsed() > 5e5) return close();\n    const start =')})), 'stopped answering'],
  };
  await Promise.all(Object.entries(wrong).map(async ([what, [plant, text, limit]]) => {
    const at = await visit({}, plant);
    await within(at.context, async () => {
      await says(at.page, text, what, limit);
      await stands(at.page, what);
    });
    await at.context.close();
  }));
  const refused = await visit({}, page => page.addInitScript(() => { Element.prototype.requestFullscreen = () => Promise.reject(new Error('refused')); }));
  await more(refused.page, 'before a refused full screen', 1);
  await card(refused.page, 'silk').locator('.stage').click();
  await refused.page.waitForFunction(() => { const b = document.getElementById('full').getBoundingClientRect(); return b.width === innerWidth && b.height === innerHeight; }, null, {timeout: 8000}).catch(() => say(`${engine}: a refused full screen does not fill the window`));
  await refused.page.keyboard.press('Escape');
  await refused.page.waitForFunction(() => !document.getElementById('full').open, null, {timeout: 5000}).catch(() => say(`${engine}: a refused full screen is not left`));
  await refused.context.close();
  // The browser tells of a full screen late: the end of the one before does not close a new one, and one that was left before it came does not stay.
  const late = await visit({}, page => page.addInitScript(() => { Element.prototype.requestFullscreen = () => new Promise(() => {}); }));
  await card(late.page, 'silk').locator('.stage').click();
  await late.page.evaluate(() => document.dispatchEvent(new Event('fullscreenchange')));
  await late.page.waitForTimeout(300);
  if (!await late.page.evaluate(() => document.getElementById('full').open)) say(`${engine}: the end of one full screen closes the next`);
  await late.context.close();
  const early = await visit({}, page => page.addInitScript(() => {
    const real = Element.prototype.requestFullscreen;
    Element.prototype.requestFullscreen = function (...all) { return new Promise((yes, no) => setTimeout(() => real.apply(this, all).then(yes, no).finally(() => { window.asked = true; }), 500)); };
  }));
  await card(early.page, 'silk').locator('.stage').click();
  await early.page.keyboard.press('Escape');
  await early.page.waitForFunction(() => window.asked, null, {timeout: 10000}).catch(() => say(`${engine}: no full screen was asked for`));
  await early.page.waitForFunction(() => !document.fullscreenElement && !document.getElementById('full').open, null, {timeout: 5000}).catch(() => say(`${engine}: a full screen that was left before it came stays`));
  await early.page.waitForTimeout(500);
  if (await early.page.evaluate(() => !!document.fullscreenElement)) say(`${engine}: a full screen that was left before it came comes after all`);
  await early.context.close();
  const bare = await visit({javaScriptEnabled: false});
  const pictures = await Promise.all(NAMES.map(async name => (await bare.context.request.get(`${address}/stills/${name}.jpg`)).headers()['content-type'] === 'image/jpeg' && await bare.page.locator(`.stage img[src="/stills/${name}.jpg"]`).isVisible()));
  if (!await bare.page.locator('.off').isVisible() || pictures.includes(false)) say(`${engine}: without scripts the six are not there`);
  await bare.context.close();
}
