#!/usr/bin/env node
/* Text audit (v5.52). Lists the regular-expression literals in src/app.src.html (4+ literal words) that match NO real Oracle text the table
   has: src/cards.json plus draft/cards/*.json (March of the Machine left out: on hold), after the trimming the table itself does (reminder text,
   costs before a colon, bullets, spree and ability-word labels, trigger openings, "Then", "for each opponent,", "until end of turn,", the
   phrases after if / unless / where X is …). Each comes with the closest card sentence (share of the pattern's words found in it).
   A pattern for a card we have, scored near 1, that matches nothing is the v5.51 Snarling Gorehound bug: a reader written against mocked or
   Forge text. Most entries are leftovers or readers for cards not in the data (looked up live): play the card before calling it a bug.
   Usage:  npm i --prefix /tmp/acorn acorn   (once)
           NODE_PATH=/tmp/acorn/node_modules node tools/pattern_audit.js [--min 0.9] [--json out.json]
   Takes about 15 s. */
const fs=require('fs'), path=require('path'), acorn=require('acorn');
const R=path.join(__dirname,'..')+'/'; const argv=process.argv.slice(2);
const MIN=argv.includes('--min') ? +argv[argv.indexOf('--min')+1] : 0.9, OUT=argv.includes('--json') ? argv[argv.indexOf('--json')+1] : null;
const src=fs.readFileSync(R+'src/app.src.html','utf8'); const regs=[]; { const re=/<script(?:\s[^>]*)?>([\s\S]*?)<\/script>/g; let m;
  while((m=re.exec(src))){ const body=m[1]; if(body.length<2000) continue; const base=src.slice(0,m.index+m[0].indexOf('>')+1).split('\n').length-1;
    for(const t of acorn.tokenizer(body,{ecmaVersion:'latest',locations:true,allowHashBang:true})) if(t.type.label==='regexp') regs.push({p:t.value.pattern,f:t.value.flags,line:base+t.loc.start.line}); } }
console.error(regs.length,'patterns');

const cards=[]; const add=(c,src)=>{ const faces=c.card_faces&&c.card_faces.length?c.card_faces:[c]; for(const f of faces){ if(f.oracle_text) cards.push({n:f.name||c.name, t:f.oracle_text, src}); } };
const baked=JSON.parse(fs.readFileSync(R+'src/cards.json')); for(const [k,v] of Object.entries(baked)) if(!k.startsWith('id:')) add(v,'baked');
for(const f of fs.readdirSync(R+'draft/cards').filter(x=>x.endsWith('.json') && x!=='mom.json')){ const j=JSON.parse(fs.readFileSync(R+'draft/cards/'+f)); const c=j.cards||j; for(const v of Object.values(c)) if(v&&typeof v==='object') add(v,f.replace('.json','')); }
// dedupe by name
const seen=new Set(), C=cards.filter(c=>{ const k=c.n+'|'+c.t; if(seen.has(k)) return false; seen.add(k); return true; });
const strip=s=>s.replace(/\s*\([^)]*\)/g,'');
const pieces=[];
const T=[ x=>x.replace(/^•\s*/,''), x=>x.replace(/^\+\s*(?:\{[^}]+\})+\s*[—–-]\s*/,''), x=>x.replace(/^[^—"]{1,40}\s—\s(?:(?:\{[^}]+\})+\s—\s)?/,''),
  x=>x.replace(/^[^:"]{1,90}?:\s+/,''), x=>x.replace(/^Then,?\s+/i,''), x=>x.replace(/^for each opponent,\s*/i,''), x=>x.replace(/^(?:When|Whenever|At)\b[^,]*,\s*/,''), x=>{ const m=x.match(/^until end of turn,\s*(.+?)\.?$/i); return m ? m[1]+' until end of turn.' : x; },
  x=>x.replace(/^if [^,]+,\s*/i,''), x=>x.replace(/^until end of turn,\s*/i,''), x=>x.replace(/\.$/,''), x=>x.length?x[0].toUpperCase()+x.slice(1):x, x=>x.length?x[0].toLowerCase()+x.slice(1):x ];
const expand=seed=>{ const v=new Set([seed]); let frontier=[seed];
  for(let d=0; d<4; d++){ const nx=[]; for(const x of frontier) for(const f of T){ const y=f(x).trim(); if(y && !v.has(y)){ v.add(y); nx.push(y); } } frontier=nx; if(v.size>400) break; }
  return v; };
for(const c of C){ const t=strip(c.t); const v=new Set([c.t,t]);
  for(const ln of t.split('\n')){ v.add(ln);
    const segs=[ln, ...ln.split(/(?<=\.)\s+/)]; const qm=ln.match(/"([^"]+)"/g); if(qm) for(const q of qm){ segs.push(q.slice(1,-1)); segs.push(...q.slice(1,-1).split(/(?<=\.)\s+/)); }
    for(const sg of segs){ for(const y of expand(sg)){ v.add(y);
        for(const mm of y.matchAll(/\b(?:if|unless|as long as|only if|where X is|equal to|for each|instead if)\s+([^,.;]+)/gi)){ v.add(mm[1]); v.add(mm[1].replace(/^the /,'')); }
        for(const mm of y.matchAll(/[^,.;]+/g)) v.add(mm[0].trim()); } }
    // two-sentence windows
    const ss=ln.split(/(?<=\.)\s+/); for(let i=0;i+1<ss.length;i++) for(const y of expand(ss[i]+' '+ss[i+1])) v.add(y); }
  for(const x of v) if(x) pieces.push({c, s:x}); }
console.error(C.length,'card faces,',pieces.length,'pieces');
const STOP=new Set('the and you your that this with for from are its can any each one two three may into onto then them they their has have was not all other card cards target creature creatures'.split(' '));
const words=p=>{ // literal words in a regex pattern, outside classes / escapes
  let s=p.replace(/\\[pPu]\{[^}]*\}/g,' ').replace(/\[(?:\\.|[^\]])*\]/g,' ').replace(/\\[a-zA-Z]/g,' ').replace(/\(\?(?:[:=!]|<[=!]|<\w+>)/g,' ');
  return (s.match(/[A-Za-z']{3,}/g)||[]).map(w=>w.toLowerCase()); };
const res=[];
for(const r of regs){ const w=words(r.p); const content=w.filter(x=>!STOP.has(x)); if(w.length<4 || content.length<2) continue;
  let rx; try{ rx=new RegExp(r.p, r.f.replace(/[gy]/g,'')); }catch(e){ continue; }
  let hit=0; for(const p of pieces){ if(rx.test(p.s)){ hit++; break; } }
  if(hit) continue;
  // nearest piece by word overlap
  const ws=new Set(w); let best=null, bs=0;
  for(const p of pieces){ const pw=(p.s.toLowerCase().match(/[a-z']{3,}/g)||[]); if(!pw.length) continue; const ps=new Set(pw); let k=0; for(const x of ws) if(ps.has(x)) k++; const sc=k/ws.size; if(sc>bs || (sc===bs && best && p.s.length<best.s.length)){ bs=sc; best=p; } }
  res.push({line:r.line, p:r.p, f:r.f, score:+bs.toFixed(2), card:best&&best.c.n, src:best&&best.c.src, near:best&&best.s}); }
res.sort((a,b)=>b.score-a.score);
if(OUT) fs.writeFileSync(OUT, JSON.stringify(res,null,1));
for(const x of res.filter(x=>x.score>=MIN)) console.log(`L${x.line}\t${x.score}\t${x.card} (${x.src})\n  pattern: ${x.p.slice(0,160)}\n  closest: ${String(x.near||'').replace(/\n/g,' / ').slice(0,160)}`);
console.error('patterns that match no card text (4+ words):', res.length, ' score>=0.9:', res.filter(x=>x.score>=0.9).length, ' >=0.75:', res.filter(x=>x.score>=0.75).length);
