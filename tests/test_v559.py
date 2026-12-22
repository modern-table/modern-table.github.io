"""v5.59: summoning sickness for a creature's own {T} abilities, as a warning with "anyway"; improvise, convoke, crew, station and other cards' "tap an
untapped creature you control" costs may still use a summoning-sick creature. Practice game, baked and draft card data."""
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

        p.evaluate(r"""() => { window.SEL=async(...rx)=>{ for(const r of rx) PICK(r); await W(150); const b=document.querySelector('#modal footer button.go'); if(b) b.click(); await W(450); };
            window.CAST=async(k,o)=>{ const c=HD(k); render(); castSpellNow(c.id,o||{}); await W(200); resolve(c.id); await W(350); return c; };
            window.PLAY=async k=>{ const c=HD(k); render(); playFromHand(c.id); await W(450); return c; };
            window.LIB=(...ks)=>{ G.me.lib=ks.map(k=>mk(keyOf(k))); };
            window.UNT=()=>STK().filter(x=>/^Untap /.test(x)); }""")
        TITAN = "await CAST('primeval titan'); TOP(); await W(400);"

        import json, glob
        extra = {}
        for f in glob.glob(os.path.join(ROOT, 'draft/cards/*.json')) or glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'draft/cards/*.json')):
            d = json.load(open(f)); d = d.get('cards', d)
            for k in ('springleaf drum', 'farmstead gleaner', 'relic of legends'):
                if k in d: extra[k] = d[k]
        p.evaluate("cs => { for(const c of cs) if(!DB[keyOf(c.name)]) DB[keyOf(c.name)]=toDB(c); }", list(extra.values()))
        p.evaluate(r"""() => { let q=0; const mkc=(n,t,o,pt,mc)=>{ DB[keyOf(n)]=toDB({name:n, mana_cost:mc||'{1}', type_line:t, oracle_text:o, colors:[], layout:'normal', id:'t'+(q++), power:pt?pt[0]:undefined, toughness:pt?pt[1]:undefined}); };
            mkc('Test Elf','Creature — Elf','{T}: Add {G}.','11'); mkc('Test Bird','Creature — Bird','Haste\n{T}: Add {G}.','11'); mkc('Test Prism','Artifact Creature — Construct','{T}: Add one mana of any color.','11');
            mkc('Test Golem','Artifact Creature — Golem','','22'); mkc('Test Spawner','Creature — Goblin','Sacrifice this creature: Add {R}.','11'); mkc('Test Elixir','Artifact','You may activate abilities of creatures you control as though those creatures had haste.');
            mkc('Test Improviser','Sorcery','Improvise\nDraw a card.',null,'{2}'); mkc('Test Convoker','Sorcery','Convoke\nDraw a card.',null,'{2}'); mkc('Test Car','Artifact — Vehicle','Crew 1','33');
            window.SICK=(k,z)=>{ const c=PM(k); c.sick=true; return c; }; window.WARN=()=>/^Summoning sick/.test(MODAL()); window.MANA0=()=>Object.values(G.me.mana).reduce((a,b)=>a+b,0); }""")

        # ---- its own {T} abilities ask
        r = J("const c=SICK('dryad arbor'); render(); toggleTap(c.id, 1); await W(150); const a=[WARN(), !!c.tap, MANA0()]; BTN('^Don'); await W(100); const b=[!!c.tap, MANA0()]; toggleTap(c.id, 1); await W(150); BTN('anyway'); await W(200); return [a, b, !!c.tap, G.me.mana.G, LOG(2), MODAL()];")
        check('Dryad Arbor: asked before mana; Don\'t leaves it untapped; anyway taps it once and logs it', r[:4] == [[True, False, 0], [False, 0], True, 1] and 'summoning sick' in r[4] and r[5] == '', str(r))
        r = J("const c=PM('dryad arbor'); render(); toggleTap(c.id, 1); await W(150); return [WARN(), G.me.mana.G];")
        check('…not sick: no question', r == [False, 1], str(r))
        r = J("const c=SICK('test elf'); render(); manaItems(c)[0][1](); await W(150); const a=WARN(); BTN('anyway'); await W(200); return [a, !!c.tap, G.me.mana.G];")
        check('a mana creature\'s menu item asks', r == [True, True, 1], str(r))
        r = J("const c=SICK('test prism'); render(); manaItems(c)[2][1](); await W(150); const a=WARN(); BTN('anyway'); await W(200); return [a, WARN(), MANA0()];")
        check('…any-color mana: asked once', r == [True, False, 1], str(r))
        r = J("const c=SICK('sakura-tribe scout'); HD('forest'); render(); activate(c.id, abilitiesOf(c)[0]); await W(150); const a=[WARN(), !!c.tap, STK().length]; BTN('anyway'); await W(250); return [a, !!c.tap, STK().length, WARN()];")
        check('Sakura-Tribe Scout: asked, then the ability goes on the stack', r == [[True, False, 0], True, 1, False], str(r))
        r = J("S.autoPay=true; G.me.mana.C=2; const c=SICK('farmstead gleaner'); c.tap=true; render(); activate(c.id, abilitiesOf(c)[0]); await W(200); const a=WARN(); BTN('^Don'); S.autoPay=false; return a;")
        check('an untap-symbol cost asks too', r is True, str(r))
        r = J("S.autoPay=true; const c=SICK('hanweir battlements'); c.bc={add:'Creature', pt:'2/2', till:1e9}; const t=PM('primeval titan'); render(); activate(c.id, abilitiesOf(c)[0]); await W(150); const a=WARN(); BTN('anyway'); await W(200); G.me.mana.R=1; render(); if(PAY) paintPay(); await W(100); const pb=[...document.querySelectorAll('#payPanel button')].find(b=>/^Pay /.test(b.textContent)); if(pb) pb.click(); await W(300); S.autoPay=false; return [a, WARN(), STK().length, !!c.tap];")
        check('an animated land that came this turn: asked once, also through the payment window', r == [True, False, 1, True], str(r))

        # ---- no question
        r = J("const a=SICK('test bird'), b=SICK('test spawner'), l=SICK('forest'); render(); manaItems(a)[0][1](); await W(120); const w1=WARN(); const it=manaAbilities(b)[0]; useAbility(b, it); await W(120); const w2=WARN(); toggleTap(l.id, 1); await W(120); return [w1, w2, WARN(), G.me.mana.G];")
        check('haste, a cost without {T} and an ordinary land: no question', r == [False, False, False, 2], str(r))
        r = J("PM('test elixir'); const c=SICK('test elf'); render(); manaItems(c)[0][1](); await W(120); return [WARN(), G.me.mana.G];")
        check('"as though those creatures had haste" (Thousand-Year Elixir, Tyvar): no question', r == [False, 1], str(r))
        r = J("const t=SICK('primeval titan'); PM('hanweir battlements'); const c=SICK('sakura-tribe scout'); c.hst=G.turn.n; HD('forest'); render(); activate(c.id, abilitiesOf(c)[0]); await W(150); return [WARN(), STK().length];")
        check('haste given this turn (Hanweir Battlements): no question', r == [False, 1], str(r))

        # ---- a sick creature tapped for something else
        for card, helper, what in (('test improviser', 'test golem', 'improvise'), ('test convoker', 'test elf', 'convoke')):
            r = J("S.autoPay=true; const h=SICK('" + helper + "'); const c=HD('" + card + "'); render(); castSpellNow(c.id, {}); await W(250); const open=!!PAY; toggleTap(h.id, 1); await W(150); const o=[open, WARN(), !!h.tap, MANA0()]; const x=[...document.querySelectorAll('#payPanel button')].find(b=>/^Cancel/.test(b.textContent)); if(x) x.click(); await W(100); S.autoPay=false; return o;")
            check(f'{what} with a summoning-sick creature: no question', r == [True, False, True, 1], str(r))
        r = J("const v=PM('test car'), h=SICK('test golem'); render(); crewIt(v.id, 1); await W(250); const w=WARN(); PICK('Golem'); await W(150); BTN('Crew'); await W(250); return [w, WARN(), !!h.tap];")
        check('crewing with one: no question', r == [False, False, True], str(r))
        r = J("const d=PM('springleaf drum'), h=SICK('test golem'); render(); manaItems(d)[0][1](); await W(250); const w=WARN(); BTN('Green'); await W(250); return [w, WARN(), !!h.tap, !!d.tap, MANA0()];")
        check('Springleaf Drum tapping one: no question', r == [False, False, True, True, 1], str(r))

        # ---- the turn and Practice
        r = J("const c=SICK('test elf'); render(); G.turn.active=oppId(); startMyTurn(); await W(400); G.turn.phase=2; manaItems(c)[0][1](); await W(150); return [WARN(), G.me.mana.G];")
        check('from your next turn on: no question', r == [False, 1], str(r))
        r = J("const c=HD('test elf'); render(); castSpellNow(c.id, {}); resolve(c.id); await W(300); manaItems(find(c.id).c)[0][1](); await W(150); const w=WARN(); BTN('^Don'); return w;")
        check('a creature really cast this turn asks', r is True, str(r))

        r = p.evaluate("() => NEWS.some(n=>n[0]==='v5.59')")
        check('v5.59 has its What\'s new line', r)
        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
fails = [n for n, ok in results if not ok]
print(f"\n{'ALL PASS' if not fails else 'SOME FAILED'} ({len(results)-len(fails)}/{len(results)})")
sys.exit(1 if fails else 0)
