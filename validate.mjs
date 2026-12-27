import {readFileSync} from 'node:fs';
import assert from 'node:assert/strict';
import {Script} from 'node:vm';
const html=readFileSync('dist/index.html','utf8');
assert(!/libfile_|chatgpt\.com\/library|file:\/\/|sandbox:\/|localhost:\d+/.test(html));
const d=JSON.parse(html.match(/id="knowledge-data">([\s\S]*?)<\/script>/)[1]);
const all=new Set();
for (const c of d.chapters) c.nodes.forEach((n,i)=>{
  assert(n.name&&n.description&&n.refs.length&&n.refs.every(k=>d.sources[k])&&n.figs.every(k=>d.figures[k]));
  all.add(c.id+'-'+(i+1));
});
for(const s of Object.values(d.sources))assert(/^https?:\/\//.test(s.url));
for(const row of d.monitor.metrics)assert(row.length===8&&d.sources[row[0]]);
for (const row of [...d.monitor.reading,...d.monitor.project,...d.monitor.gaps])assert(all.has(row[3]));
for(const row of d.monitor.changes)assert(all.has(row[4])&&row[5].every(k=>d.sources[k]));
new Script(html.match(/<script>([\s\S]*?)<\/script>/)[1]);
console.log('Validated',all.size,Object.keys(d.sources).length,d.monitor.edition);
