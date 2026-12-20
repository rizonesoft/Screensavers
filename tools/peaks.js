// Emit the approved four-channel procedural field for bake_fjord.c.
const fs = require('node:fs');
const page = fs.readFileSync('design/screensavers.html', 'utf8');
const body = page.slice(page.indexOf('function makePeaks()'), page.indexOf('const tex=gl.createTexture()', page.indexOf('function makePeaks()')));
const peaks = new Function('let peaksData;\n'+body+'return peaksData.fdata;} return makePeaks();')();
process.stdout.write(Buffer.from(Int32Array.from(peaks, v => half(v)).buffer));

// Match the RGBA16F upload before filtering.
function half(v) {
    const step = 2**Math.max(-24, Math.floor(Math.log2(v))-10);
    const q = v/step;
    const n = q-Math.floor(q)===0.5 ? 2*Math.round((q-0.5)/2) : Math.round(q);
    return Math.round(n*step*65536);
}
