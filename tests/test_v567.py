"""v5.67: creatures with defender are left out of Attack with all and asked about, unless a card lets them attack; Auras that say "can't attack or block" count too.
Practice game, draft card data."""
import os, socket, subprocess, sys, time
from playwright.sync_api import sync_playwright
ROOT = os.environ.get('MT_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p
PORT = _free_port()
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8)
results = []
def check(name, cond, extra=''):
    results.append((name, bool(cond))); print(('PASS' if cond else 'FAIL'), name, extra if not cond else '')
HELP = r"""
window.W=ms=>new Promise(r=>setTimeout(r,ms||400));
window.RESET=()=>{ S.autoPay=false; G.me.hand=[]; G.me.bf=[]; G.me.st=[]; G.me.gy=[]; G.me.ex=[]; G.me.arrows=[]; G.me.gtg=[]; G.me.mana=noMana(); G.me.life=20; G.me.ctr.energy=0; G.me.lib=[];
  G.opp.bf=[]; G.opp.st=[]; G.opp.ex=[]; G.opp.gy=[]; G.opp.arrows=[]; G.opp.life=20; G.turn={active:G.myId, phase:2, n:3}; G.mode=null; G.trigHold=null; G.ordHold=null; G.me.lp=null; G.me.lpx=null; delete G.me.pgRv; delete G.me.myDied; delete G.me.ncdT; delete G.me.peL; G.oppLost=null; G.oppLastLife=20; G.me.atkC=0; G.me.atkNT=0; G.atkSel=null; G.tqLast=null; G.me.ph=[]; G.me.cast=null; G.revN=0;
  for(let i=0;i<20;i++) G.me.lib.push(mk(keyOf('forest'))); G.opp.lib=[]; for(let i=0;i<10;i++) G.opp.lib.push(mk(keyOf('mountain'),{o:oppId()})); while(G.opp.hand.length<7) G.opp.hand.push(mk(keyOf('lightning bolt'),{o:oppId()})); closeModal(); render(); };
window.LOG=n=>(G.log||[]).slice(-(n||6)).map(x=>x.text||'').join(' | ');
window.MODAL=()=>document.querySelector('#modal').hidden ? '' : document.querySelector('#modal').innerText.replace(/\s+/g,' ');
window.BTN=rx=>{ const b=[...document.querySelectorAll('#modal button')].find(b=>new RegExp(rx,'i').test(b.textContent)); if(b) b.click(); return b ? b.textContent : null; };
window.PICK=rx=>{ const el=[...document.querySelectorAll('#modal .card')].find(e=>{ const f=e.dataset.id && (find(e.dataset.id)||findAny(e.dataset.id)||PEEK.get(e.dataset.id)&&{c:PEEK.get(e.dataset.id)}); return f && new RegExp(rx,'i').test(cname(f.c)); }); if(el) el.click(); return !!el; };
window.TOP=()=>{ const s=G.me.st[G.me.st.length-1]; if(s) resolve(s.id); return !!s; };
window.NM=z=>G.me[z].map(x=>cdata(x).n);
window.ONM=z=>G.opp[z].map(x=>cdata(x).n);
window.STK=()=>G.me.st.map(x=>x.cu ? x.cu.o : cdata(x).n);
window.ATK=async(...ids)=>{ G.turn.phase=3; G.turn.cs=null; G.me.atkC=0; G.me.atkNT=0; G.atkSel=new Set(ids); atkCommit(); await W(350); };
window.PM=(k,o)=>{ const c=mk(keyOf(k),o||{}); c.sick=false; (o ? G.opp : G.me).bf.push(c); return c; };
window.HD=k=>{ const c=mk(keyOf(k)); G.me.hand.push(c); return c; };
window.DRAIN=async()=>{ let n=0; while(G.me.st.length && n<25){ TOP(); await W(250); n++; } return n; };
window.SENT=[]; { const s0=send; send=m=>{ window.SENT.push(m); return s0(m); }; }
;0
"""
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
        p.evaluate("() => { G.me.kept=G.me.dealt=true; }"); p.evaluate(HELP)
        check('Practice has a deck (needed for the "each player" checks)', p.evaluate("() => !!(G.opp && G.opp.deckSpec)"))
        J = lambda js: p.evaluate("async () => { RESET(); " + js + " }")
        p.evaluate(r"""() => { window.EX=(m,o)=>{ for(let i=0;i<m;i++) G.me.ex.push(mk(keyOf('forest'))); for(let i=0;i<(o||0);i++) G.opp.ex.push(mk(keyOf('forest'),{o:oppId()})); };
            window.CMB=()=>{ G.turn={active:G.myId, phase:3, n:3}; render(); }; window.AK=k=>{ const b=document.querySelector('#atkBar [data-ak="'+k+'"]'); if(b) b.click(); return !!b; };
            window.ASK=()=>/can't attack/.test(MODAL()); window.K='ketramose, the new dawn'; }""")

        import json, glob
        want = ['karsus depthguard','expedition lookout','stasis field',"realmbreaker's grasp",'captured by lagacs','demon wall','wall of omens','wall of one thousand cuts','ghalta the immovable','surveillance phantasm','dragon throne of tarkir','sylvan caryatid','monastery flock']
        extra = {}
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        for f in glob.glob(os.path.join(here, 'draft/cards/*.json')):
            d = json.load(open(f)); d = d.get('cards', d)
            for q in want:
                if q in d: extra[q] = d[q]
        check('the test cards are in the draft card files', len(extra) == len(want), str(set(want)-set(extra)))
        p.evaluate("cs => { for(const c of cs) DB[keyOf(c.name)]=toDB(c); }", list(extra.values()))
        p.evaluate(r"""() => { window.CAN=c=>{ render(); return canAttackNow(c); }; window.AT=(k,c,o)=>{ const x=PM(k,o); x.att=c.id; return x; }; }""")

        r = J("const w=PM('wall of omens'), s=PM('sylvan caryatid'), f=PM('monastery flock'), t=PM('primeval titan'); CMB(); AK('all'); await W(150); const a=[w,s,f,t].map(c=>G.atkSel.has(c.id)); AK('go'); await W(400); return [a, !!w.atk, !!t.atk];")
        check('Attack with all leaves defenders out', r == [[False, False, False, True], False, True], str(r))
        cid = J("const c=PM('wall of omens'); PM('primeval titan'); CMB(); return c.id;")
        p.click('#atkBar [data-ak="choose"]'); p.wait_for_timeout(700); p.click(f'#myFront [data-id="{cid}"]'); p.wait_for_timeout(300)
        r = p.evaluate("id => [ASK(), /has defender/.test(MODAL()), G.atkSel.has(id)]", cid)
        p.evaluate("() => { BTN('anyway'); }"); p.wait_for_timeout(300); r += [p.evaluate("id => G.atkSel.has(id)", cid)]
        check('a real click on a Wall asks; Attack anyway chooses it', r == [True, True, False, True], str(r))
        r = J("const w=PM('wall of omens'); CMB(); const a=CAN(w); const g=PM('ghalta the immovable'); const b=CAN(w); G.me.bf=G.me.bf.filter(x=>x!==g); const o=PM('ghalta the immovable',{o:oppId()}); return [a, b, CAN(w)];")
        check('Ghalta lets my defenders attack; the opponent\'s Ghalta doesn\'t', r == [False, True, False], str(r))
        r = J("PM('ghalta the immovable').tap=true; PM('wall of omens'); G.turn={active:G.myId, phase:2, n:3}; render(); return skipCombat();")
        check('with Ghalta and only a Wall, Main 1 no longer skips combat', r is False, str(r))
        r = J("const c=PM('demon wall'); CMB(); const a=CAN(c); c.c=2; return [a, CAN(c)];")
        check('Demon Wall: only with a counter on it', r == [False, True], str(r))
        r = J("const c=PM('karsus depthguard'); CMB(); const a=CAN(c); c.c=1; return [a, CAN(c)];")
        check('Karsus Depthguard: from power 5', r == [False, True], str(r))
        r = J("const c=PM('expedition lookout'); CMB(); for(let i=0;i<7;i++) G.opp.gy.push(mk(keyOf('forest'),{o:oppId()})); const a=CAN(c); G.opp.gy.push(mk(keyOf('forest'),{o:oppId()})); return [a, CAN(c)];")
        check('Expedition Lookout: from eight cards in the opponent\'s graveyard', r == [False, True], str(r))
        r = J("const c=PM('surveillance phantasm'); CMB(); const a=CAN(c); scryWin(1,'surveil','Test'); await W(150); BTN('^Done'); await W(200); const b=CAN(c); G.turn.n=5; return [a, b, CAN(c)];")
        check('Surveillance Phantasm: the turn I surveilled', r == [False, True, False], str(r))
        r = J("const c=PM('wall of one thousand cuts'); CMB(); const a=CAN(c); activate(c.id, abilitiesOf(c)[0]); await W(250); TOP(); await W(350); const b=CAN(c); G.turn.n=5; return [a, b, CAN(c)];")
        check('Wall of One Thousand Cuts: its ability, this turn only', r == [False, True, False], str(r))
        r = J("const out=[]; for(const k of ['stasis field','dragon throne of tarkir','captured by lagacs',\"realmbreaker's grasp\"]){ const t=PM('primeval titan'); CMB(); const a=CAN(t); AT(k,t); out.push([a, CAN(t)]); } return out;")
        check('Stasis Field, Dragon Throne, Captured by Lagacs, Realmbreaker\'s Grasp hold a creature back', r == [[True, False]]*4, str(r))
        r = J("const t=PM('primeval titan'); AT('captured by lagacs',t,{o:oppId()}); CMB(); return CAN(t);")
        check('…also when the opponent controls the Aura', r is False, str(r))
        r = J("const a=PM('primeval titan',{o:oppId()}), t=PM('primeval titan'), u=PM('wall of omens'); const b0=blockIssues(t,a).length; AT('captured by lagacs',t); render(); return [b0, blockIssues(t,a).some(x=>/can't block/.test(x)), blockIssues(u,a).length];")
        check('Captured by Lagacs stops blocking too; a defender still blocks', r == [0, True, 0], str(r))
        r = J("const w=PM('wall of omens',{o:oppId()}), t=PM('primeval titan',{o:oppId()}); G.turn={active:oppId(), phase:3, n:4}; render(); const a=pAttackers().map(c=>c.id===t.id); PM('ghalta the immovable',{o:oppId()}); return [a, pAttackers().includes(w)];")
        check('Practice\'s side: the same rules', r == [[True], True], str(r))
        r = p.evaluate("() => NEWS.some(n=>n[0]==='v5.67')")
        check('v5.67 has its What\'s new line', r)
        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
fails = [n for n, ok in results if not ok]
print(f"\n{'ALL PASS' if not fails else 'SOME FAILED'} ({len(results)-len(fails)}/{len(results)})")
sys.exit(1 if fails else 0)
