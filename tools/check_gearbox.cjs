/* Check all control states of our offline page with a minimal DOM adapter. */
const fs=require('node:fs'), vm=require('node:vm'), assert=require('node:assert/strict');
const page=fs.readFileSync('gearbox.html','utf8');
const nodes=Object.fromEntries([...page.matchAll(/\bid="(\w+)"/g)].map(m=>[m[1],{}]));
nodes.cold.selectedIndex=nodes.hours.selectedIndex=1;
nodes.gear.value=13;nodes.weight.value=1;nodes.loss.value=0;
vm.runInNewContext(page.split('<script>')[1].split('</script>')[0],
                   {document:{getElementById:id=>nodes[id]}});
assert.match(nodes.readout.innerHTML,/121.8 J/);
nodes.double.onclick();assert.match(nodes.readout.innerHTML,/27.8 J/);
nodes.stuck.onclick();assert.match(nodes.explain.textContent,/Too short/);
nodes.hours.selectedIndex=2;nodes.hours.oninput();assert.match(nodes.readout.innerHTML,/126.1 J/);
nodes.maxload.onclick();assert.match(nodes.explain.textContent,/Stalled/);
nodes.hours.selectedIndex=1;nodes.hours.oninput();nodes.sweet.onclick();assert.equal(nodes.gear.value,13);
assert.match(nodes.ram.innerHTML,/159.3 mm/);
nodes.weight.value=10;nodes.weight.oninput();assert.match(nodes.ram.innerHTML,/15.9 mm/);
nodes.loss.value=6;nodes.loss.oninput();assert.match(nodes.ram.innerHTML,/0.0 mm/);
for(let a=0;a<7;a++)for(let h=0;h<3;h++)for(let p=1;p<=40;p++){
  nodes.cold.selectedIndex=a;nodes.hours.selectedIndex=h;nodes.gear.value=p;nodes.gear.oninput();
  assert.doesNotMatch(nodes.readout.innerHTML+nodes.plot.innerHTML+nodes.explain.textContent,/NaN|undefined|Infinity/);
  assert.equal(nodes.plot.innerHTML.match(/<rect /g).length,40);
}
console.log('840 settings, shortcuts and lift arithmetic passed.');
