"""v5.53: Equipment combat damage triggers. "Whenever equipped creature deals combat damage to a player, …" (the Swords, Buster Sword) and
Umezawa's Jitte's "Whenever equipped creature deals combat damage, …" never triggered: nothing read an Equipment's line (their +2/+2 and
protection worked). Found by the v5.52 text audit. Every check is a real combat in a practice game (attackers declared, Next, damage);
the cards' data comes from draft/cards/*.json (DF07 cube, MH1, MH2)."""
import json, os, socket, subprocess, sys, time
from playwright.sync_api import sync_playwright
ROOT = os.environ.get('MT_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p
PORT = _free_port()
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8)
results = []
def check(name, cond, extra=''):
    results.append((name, bool(cond))); print(('PASS' if cond else 'FAIL'), name, extra)
DATA = {}
for setc, names in [('df07', ['sword of fire and ice', 'sword of feast and famine', 'sword of body and mind', "umezawa's jitte", 'buster sword']), ('mh1', ['sword of truth and justice', 'sword of sinew and steel']), ('mh2', ['sword of hearth and home'])]:
    j = json.load(open(os.path.join(ROOT, 'draft', 'cards', setc + '.json'))); j = j.get('cards', j)
    for n in names: DATA[n] = j[n]
LIB = r"""() => { window.W = ms => new Promise(r=>setTimeout(r, ms||400)); window.K = n => mk(keyOf(n)); window.KO = n => mk(keyOf(n), {o:oppId()});
 window.RESET = () => { closeModal(); S.autoPay=false; G.me.hand=[]; G.me.bf=[]; G.me.st=[]; G.me.gy=[]; G.me.ex=[]; G.me.arrows=[]; G.me.mana=noMana(); G.me.life=20; G.me.ctr={};
   G.opp.bf=[]; G.opp.st=[]; G.opp.ex=[]; G.opp.gy=[]; G.opp.arrows=[]; G.opp.life=20; G.turn.n=3; G.turn.active=G.myId; G.turn.phase=2; G.turn.cs=undefined; G.mode=null; G.me.lp=null; render(); };
 window.ST = () => G.me.st.map(x=>x.cu ? x.cu.o : cdata(x).n);
 window.TOP = () => G.me.st[G.me.st.length-1];
 window.LOGT = n => (G.log||[]).slice(-(n||8)).map(x=>(x.text||'').replace(/\[\[([^|\]]+)\|[^\]]*\]\]/g,'$1')).join(' | ');
 window.EQ = (eq, cr) => { const c=K(cr||'monastery swiftspear'), e=K(eq); e.att=c.id; c.sick=false; G.me.bf.push(c, e); render(); return [c, e]; };
 window.ATTACK = async (ids, block) => { G.turn.phase=3; G.turn.cs=undefined; G.atkSel=new Set(ids); atkCommit(); await W(400); document.querySelector('#next').click(); await W(500);
   if(block){ G.opp.arrows.push({a:block[0], b:block[1], blk:1}); pblockBtn('done'); await W(400); }
   for(let i=0;i<5;i++){ if(G.me.st.length || G.turn.cs==='dmg') break; document.querySelector('#next').click(); await W(500); } await W(300); return ST(); };
 window.CLICKCARD = async pred => { await W(300); const el=[...document.querySelectorAll('#modal .card')].find(pred); if(el) el.click(); await W(300); return !!el; };
 window.CLICKBTN = async re => { const b=[...document.querySelectorAll('#modal button')].find(b=>re.test(b.textContent.trim()) && !b.disabled); if(b) b.click(); await W(500); return !!b; };
 return 0; }"""
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={'width': 1500, 'height': 900})
        for h in ['**/cards.scryfall.io/**','**/svgs.scryfall.io/**','**/backs.scryfall.io/**','**/fonts.googleapis.com/**','**/fonts.gstatic.com/**','**/gc.zgo.at/**','**/*.metered.live/**','**/*.workers.dev/**']:
            ctx.route(h, lambda r: r.abort())
        ctx.route('**/api.scryfall.com/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"data":[]}'))
        p = ctx.new_page(); errs = []
        p.on('pageerror', lambda e: errs.append(str(e)))
        p.goto(f'http://127.0.0.1:{PORT}/'); p.wait_for_timeout(600)
        p.click('#soloBtn'); p.wait_for_timeout(600)
        p.locator('.drow').first.click(); p.wait_for_timeout(400)
        p.get_by_role('button', name='Play this deck').click(); p.wait_for_timeout(1500)
        for name in ['Random deck', 'Keep']:
            bt = p.get_by_role('button', name=name)
            if bt.count():
                try: bt.first.click(timeout=800)
                except Exception: pass
        p.wait_for_function('typeof G!=="undefined" && G.me && Array.isArray(G.me.bf)', timeout=10000)
        p.evaluate("() => { G.me.kept=G.me.dealt=true; }")
        p.evaluate("(d) => { for(const v of Object.values(d)){ const k=keyOf(v.name); if(!DB[k]) DB[k]=toDB(v); } }", DATA)
        p.evaluate(LIB)
        class D(dict):
            def __missing__(self, k): return None
        def scene(js):
            p.evaluate("() => RESET()"); p.wait_for_timeout(150)
            try: return D(p.evaluate("async () => { " + js + " }"))
            except Exception as e: return D(st=[], err=str(e)[:160])

        r = scene("""const [c]=EQ('sword of fire and ice'); const st=await ATTACK([c.id]); const life=G.opp.life, h=G.me.hand.length; G.me.arrows.push({a:TOP().id, b:oppId()}); G.mode=null; resolve(TOP().id); await W(600);
          return {st, life:[life, G.opp.life], drew:G.me.hand.length-h, log:LOGT(4)};""")
        check('Sword of Fire and Ice: an unblocked hit puts its trigger on the stack', r['st'] and len(r['st']) == 1 and 'deals 2 damage to any target' in r['st'][0], str(r['st']))
        check('…2 damage to the target (the opponent) and a card drawn', r['life'] and r['life'][0] - r['life'][1] == 2 and r['drew'] == 1, str(r))
        r = scene("""const [c]=EQ('sword of feast and famine'); const l=K('mountain'); l.tap=true; G.me.bf.push(l); render(); const st=await ATTACK([c.id]); const oh=G.opp.hand.length;
          resolve(TOP().id); await W(900); await CLICKCARD(()=>true); await CLICKBTN(/^Discard/); await W(800); return {st, hand:[oh, G.opp.hand.length], gy:G.opp.gy.length, tapped:l.tap};""")
        check('Sword of Feast and Famine: the opponent discards a card and my lands untap', r['hand'] and r['hand'][0] - r['hand'][1] == 1 and r['gy'] == 1 and r['tapped'] is False, str(r))
        r = scene("""const [c]=EQ('sword of body and mind'); const st=await ATTACK([c.id]); const ol=G.opp.lib.length; resolve(TOP().id); await W(700);
          return {st, wolves:G.me.bf.filter(x=>/Wolf/.test(cdata(x).n)).length, milled:ol-G.opp.lib.length};""")
        check('Sword of Body and Mind: a 2/2 Wolf for me, the opponent mills ten', r['wolves'] == 1 and r['milled'] == 10, str(r))
        r = scene("""const [c]=EQ('sword of truth and justice'); const st=await ATTACK([c.id]); resolve(TOP().id); await W(800); const m=document.querySelector('#modal').hidden ? '' : document.querySelector('#modal').innerText;
          await CLICKBTN(/^Done/); return {st, ctr:c.c||0, prolif:/proliferate/i.test(m)};""")
        check('Sword of Truth and Justice: a +1/+1 counter on my creature, then the proliferate window', r['ctr'] == 1 and r['prolif'], str(r))
        r = scene("""const a=KO('mox opal'); G.opp.bf.push(a); const [c]=EQ('sword of sinew and steel'); const st=await ATTACK([c.id]); G.me.arrows.push({a:TOP().id, b:a.id, s:1}); G.mode=null; resolve(TOP().id); await W(700);
          return {st, gy:G.opp.gy.map(x=>cdata(x).n)};""")
        check('Sword of Sinew and Steel: two target phrases, the artifact is destroyed', r['st'] == ['Destroy up to one target planeswalker. Destroy up to one target artifact.'] and r['gy'] == ['Mox Opal'], str(r))
        r = scene("""const [c,e]=EQ('sword of hearth and home'); const st=await ATTACK([c.id]); G.me.lib.unshift(K('forest')); G.me.arrows.push({a:TOP().id, b:c.id}); G.mode=null; resolve(TOP().id); await W(900);
          await CLICKCARD(el=>true); await W(800); return {st, zone:find(c.id).z, forests:G.me.bf.filter(x=>cdata(x).n==='Forest').length, att:e.att, log:LOGT(3)};""")
        check('Sword of Hearth and Home: my creature is exiled and returns, a basic land comes in, the Sword falls off', r['zone'] == 'bf' and r['forests'] == 1 and r['att'] is None, str(r))
        r = scene("""const [c,e]=EQ("umezawa's jitte"); const st=await ATTACK([c.id]); resolve(TOP().id); await W(500); const ch=e.c||0; const a=abilitiesOf(e).find(x=>/Remove a charge counter/i.test(x.cost)); const l0=G.me.life;
          activate(e.id, a); await W(600); await CLICKBTN(/gain 2 life/i); await W(300); if(G.me.st.length){ resolve(TOP().id); await W(500); } return {st, ch, left:e.c||0, life:[l0, G.me.life]};""")
        check("Umezawa's Jitte: two charge counters, then removing one gains 2 life", r['ch'] == 2 and r['left'] == 1 and r['life'] and r['life'][1] - r['life'][0] == 2, str(r))
        r = scene("""const [c]=EQ('buster sword'); G.me.hand=[K('lightning bolt'), K('emrakul, the promised end')]; const st=await ATTACK([c.id]); resolve(TOP().id); await W(900);
          const names=[...document.querySelectorAll('#modal .card')].map(e=>{ const f=find(e.dataset.id); return f ? cdata(f.c).n : ''; }); const bolt=G.me.hand.find(x=>cdata(x).n==='Lightning Bolt');
          await CLICKCARD(el=>el.dataset.id===bolt.id); await W(600); return {st, names, cast:find(bolt.id).z};""")
        check('Buster Sword: draws, then offers a free spell of mana value up to the damage (4): Bolt, not Emrakul, and casts it', r['names'] and 'Lightning Bolt' in r['names'] and not any('Emrakul' in n for n in r['names']) and r['cast'] == 'st', str(r))
        r = scene("""const b0=KO('dryad of the ilysian grove'); G.opp.bf=[b0]; const [c]=EQ('sword of fire and ice', 'thought-knot seer'); const st=await ATTACK([c.id], [b0.id, c.id]); return {st};""")
        check("a Sword on a blocked attacker doesn't trigger (it hits a creature, not a player)", r['st'] == [], str(r))
        r = scene("""const b0=KO('dryad of the ilysian grove'); G.opp.bf=[b0]; const [c]=EQ("umezawa's jitte", 'thought-knot seer'); const st=await ATTACK([c.id], [b0.id, c.id]); return {st};""")
        check("Umezawa's Jitte on a blocked attacker triggers (any combat damage)", r['st'] == ['Put two charge counters on this artifact.'], str(r))
        r = scene("""const [c]=EQ("umezawa's jitte", 'thought-knot seer'); G.turn.active=oppId(); takeCombat({items:[{to:c.id, n:1, src:'Goblin Guide'}], dlt:[c.id], by:'Friend'}); await W(300); return {st:ST()};""")
        check("…and on my blocker, when the attacking friend's page says it dealt damage (cdmg's dlt)", r['st'] == ['Put two charge counters on this artifact.'], str(r))
        r = scene("""const c=K('monastery swiftspear'); c.sick=false; G.me.bf.push(c); render(); const st=await ATTACK([c.id]); return {st};""")
        check('no Equipment, no trigger', r['st'] == [], str(r))
        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
n = len(results); k = sum(1 for _, ok in results if ok)
print(f'ALL PASS ({k}/{n})' if k == n else f'SOME FAILED ({n-k}/{n})')
