/* Offline control tests with Node's standard library. Run from the study folder. */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
require('./check_gearbox.cjs');

function start(file, defaults) {
  const html = fs.readFileSync(file, 'utf8');
  const nodes = Object.fromEntries([...html.matchAll(/\bid="(\w+)"/g)].map(([,id]) =>
    [id, {style:{}, setAttribute(k,v) { this[k] = v; }}]));
  for (const [k,v] of Object.entries(defaults)) {
    Object.assign(nodes[k], typeof v === 'object' ? v : {value: v});
  }
  const form = {};
  const context = {document:{getElementById:id=>nodes[id],querySelector:()=>form},
    cancelAnimationFrame:()=>{}, clearInterval:()=>{}};
  vm.runInNewContext(html.split('<script>')[1].split('</script>')[0], context);
  return {nodes,form,context};
}

const {nodes:r,context} = start('ratchet.html',{city:'Cold example',engine:'film',pitch:'1 mm'});
assert.equal(r.held.textContent, '63.0 mm');
r.next.onclick();
assert.equal(r.wh.textContent, '1.015 Wh');
let checked=0;
for (const key of vm.runInNewContext('Object.keys(samples)', context)) {
  const [city,engine,pitch] = key.split('/');
  r.city.value=city; r.engine.value=engine; r.pitch.value=pitch;
  r.city.onchange();
  if (key==='Lulea/film/1') assert.match(r.summary.textContent,/5 drops.*5.08 Wh.*push 21/);
  if (key==='Lulea/film/0.1') assert.match(r.summary.textContent,/6 drops.*6.09 Wh/);
  for(let i=0;i<=r.seek.max;i++){
    r.seek.value=i; r.seek.oninput();
    assert.doesNotMatch(r.weight.transform + r.wh.textContent, /NaN|Infinity|undefined/);
    checked++;
  }
}
console.log(checked,'ratchet positions checked.');

const {nodes:e,form} = start('explorer.html',{
  site:{selectedIndex:0},kind:{selectedIndex:2},p:9,l:0,z:3,fin:{selectedIndex:1},
  idle:2,drag:10,delay:0,sun:4,act:{selectedIndex:1}});
const value=()=>e.net.innerHTML.replace(/<[^>]*>/g,'');
assert.equal(value(),'3.94');
assert.match(e.compare.textContent,/Change 0.087 Wh/);
e.drag.value=30; e.drag.oninput();
assert.match(e.pulse.innerHTML,/>0.0 W/);
for(const want of ['3.94','1.58','5.75','49.59','−79.36']){
  e.best.onclick();
  assert.equal(value(),want);
  e.next.onclick();
}
e.best.onclick(); e.idle.value=20; form.oninput();
assert.match(value(),/^−/);
assert.equal(e.plot.innerHTML.match(/<circle /g).length,12);
console.log('Explorer sites, limits, standby loss, flywheel and solar control passed.');
