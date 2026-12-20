// Compile the approved page's static wave spectrum and species parameters.
// Run with node tools/scene_constants.mjs in scratch and compare with engine/scene_data.h.
import { readFileSync } from 'node:fs'
import { runInNewContext } from 'node:vm'
const page = readFileSync(new URL('../design/screensavers.html', import.meta.url), 'utf8')
function section(start, end) {
  const i = page.indexOf(start), j = page.indexOf(end, i)
  if (i < 0 || j < 0) throw Error('Missing design constants')
  return page.slice(i,j)
}
const {spectrum, KINDS} = runInNewContext(
  'const {pow,sin,cos,sqrt}=Math,TAU=Math.PI*2;\n' +
  section('const TILE=18,spectrum=', 'let sea,fishMesh') +
  section('const KINDS=[','function chooseCompany') +
  ';({spectrum,KINDS})', {}, {timeout:1000})
const q = x => Math.round(x*2**40)
if (spectrum.length !== 46 || KINDS.length !== 9) throw Error('Design counts changed')
const array = items => '{' + items.join(',') + '}'
console.log('/* Static design data from tools/scene_constants.mjs */')
console.log('#ifdef SEA_DATA')
console.log('static const real focus = '+q(spectrum.focus)+';')
console.log('static const wave spectrum[] = {')
for (const {kx,kz,k,a,w,p} of spectrum) console.log('    '+array([kx,kz,...[k,a,w,p].map(q)])+',')
console.log('};\n#else\nstatic const school schools[] = {')
for (const [kind,k] of KINDS.entries()) {
  for (const s of k.schools ?? [])
    console.log('    '+array([kind,s.n,...[s.lane,s.span,s.form,s.crowd].map(v=>array(v.map(q)))])+',')
}
console.log('};\nstatic const real pods[][5] = {')
for (const p of KINDS[4].pods) console.log('    '+array(p.map(q))+',')
console.log('};\n#endif')
