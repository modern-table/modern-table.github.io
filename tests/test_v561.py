"""v5.61: Spelunking against a land's own "enters tapped" (the player picks, with an Amulet of Vigor out), and lands that enter together seeing
each other (Roiling Canopy with Yavimaya, Valakut with Mountains). Practice game, baked card data."""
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

        BOTH = "PM('amulet of vigor'); PM('amulet of vigor'); PM('spelunking'); "
        OUT = "return [MODAL(), UNT(), G.me.bf.filter(x=>isLand(x)).map(x=>cdata(x).n+(x.tap?' T':''))];"
        # ---- Spelunking and Amulet
        r = J(BOTH + "PM('forest'); await PLAY('gruul turf'); const q=MODAL(); BTN('Enter tapped'); await W(300); const a=[q, UNT(), G.me.bf.some(x=>x.tap)]; return a;")
        check('a played Gruul Turf: asks; tapped gives one untap per Amulet', 'Spelunking' in r[0] and 'Enter tapped (2 Amulet triggers)' in r[0] and r[1:] == [['Untap Gruul Turf.'] * 2, True], str(r))
        r = J(BOTH + "PM('forest'); await PLAY('gruul turf'); BTN('Enter untapped'); await W(300);" + OUT)
        check('...untapped: no Amulet triggers', r == ['', [], ['Forest', 'Gruul Turf']], str(r))
        r = J("PM('spelunking'); PM('forest'); await PLAY('gruul turf'); " + OUT)
        check('Spelunking without an Amulet: untapped, no question', r == ['', [], ['Forest', 'Gruul Turf']], str(r))
        r = J("PM('amulet of vigor'); PM('forest'); await PLAY('gruul turf'); " + OUT)
        check('Amulet without Spelunking: tapped, no question', r == ['', ['Untap Gruul Turf.'], ['Forest', 'Gruul Turf T']], str(r))
        r = J(BOTH + "LIB(\"urza's saga\",'forest'); " + TITAN + "await SEL('Saga','Forest'); " + OUT)
        check('Titan finds lands without the text: untapped, no question', r[0] == '' and r[1] == [] and sorted(r[2]) == ['Forest', "Urza's Saga"], str(r))
        r = J(BOTH + "LIB('gruul turf','simic growth chamber'); " + TITAN + "await SEL('Turf','Growth'); const w1=MODAL(); BTN('Enter tapped'); await W(400); const w2=MODAL(); BTN('Enter untapped'); await W(400); return [w1.split(' Close')[0], w2.split(' Close')[0], MODAL(), UNT().length, G.me.bf.filter(x=>x.tap).length];")
        check('Titan finds two bounce lands: each asks in turn', sorted(r[:2]) == ['Gruul Turf', 'Simic Growth Chamber'] and r[2:] == ['', 2, 1], str(r))
        r = J(BOTH + "HD('gruul turf'); await CAST('arboreal grazer'); TOP(); await W(300); PICK('Turf'); await W(400); const n=/Enter tapped/.test(MODAL()); BTN('Enter tapped'); await W(400); return [n, MODAL(), UNT().length];")
        check('Arboreal Grazer: asks once', r == [True, '', 2], str(r))
        r = J(BOTH + "PM('gruul turf'); await PLAY('vesuva'); PICK('Turf'); await W(400); const n=/Enter tapped/.test(MODAL()); BTN('Enter tapped'); await W(400); return [n, MODAL(), UNT()];")
        check('Vesuva copying Gruul Turf: the copied text gives the choice', r == [True, '', ['Untap Gruul Turf.'] * 2], str(r))
        r = J(BOTH + "PM('forest'); await PLAY('vesuva'); PICK('Forest'); await W(400); " + OUT)
        check('Vesuva copying a Forest: untapped, no question', r == ['', [], ['Forest', 'Forest']], str(r))
        r = J(BOTH + "PM('forest'); await PLAY('steam vents'); const q=MODAL(); BTN('Enter tapped'); await W(400); return [/Enter tapped/.test(q), /life/.test(q), UNT().length, G.me.life];")
        check('a shock land: the same choice, no life paid', r == [True, False, 2, 20], str(r))

        # ---- lands entering together
        PUMP = "return STK().filter(x=>/\\+3\\/\\+3/.test(x)).length;"
        for order in (['Canopy','Yavimaya'], ['Yavimaya','Canopy']):
            r = J("for(let i=0;i<4;i++) PM('gruul turf'); LIB('roiling canopy','yavimaya, cradle of growth'); " + TITAN + f"await SEL('{order[0]}','{order[1]}'); " + PUMP)
            check(f'Titan finds {order[0]} then {order[1]}, four other lands: two Canopy triggers', r == 2, str(r))
        r = J("for(let i=0;i<3;i++) PM('gruul turf'); LIB('roiling canopy','yavimaya, cradle of growth'); " + TITAN + "await SEL('Canopy','Yavimaya'); " + PUMP)
        check('...three other lands (four other Forests each): none', r == 0, str(r))
        r = J("PM('amulet of vigor'); for(let i=0;i<4;i++) PM('gruul turf'); LIB('roiling canopy','yavimaya, cradle of growth'); " + TITAN + "await SEL('Yavimaya','Canopy'); return [STK().filter(x=>/\\+3\\/\\+3/.test(x)).length, UNT().sort()];")
        check('...with an Amulet: two Canopy triggers and one untap each', r == [2, ['Untap Roiling Canopy.', 'Untap Yavimaya, Cradle of Growth.']], str(r))
        r = J("for(let i=0;i<4;i++) PM('gruul turf'); G.me.gy.push(mk(keyOf('yavimaya, cradle of growth'))); LIB('roiling canopy','echoing deeps'); " + TITAN + "await SEL('Canopy','Deeps'); const b=STK().length; PICK('Yavimaya'); await W(500); return [b, STK().filter(x=>/\\+3\\/\\+3/.test(x)).length, ENTW.size];")
        check('Canopy with Echoing Deeps copying a Yavimaya: two, once the copy is chosen', r == [0, 2, 0], str(r))
        r = J("PM('yavimaya, cradle of growth'); PM('roiling canopy'); for(let i=0;i<4;i++) PM('gruul turf'); LIB('forest','gruul turf'); " + TITAN + "await SEL('Forest','Turf'); " + PUMP)
        check('Canopy already out: one trigger per land, as before', r == 2, str(r))
        r = J("for(let i=0;i<6;i++) PM('forest'); LIB('mountain','mountain','mountain','mountain','mountain','valakut, the molten pinnacle'); await CAST('scapeshift'); const el=[...document.querySelectorAll('#modal .card')]; el.forEach(e=>e.click()); await W(150); document.querySelector('#modal footer button.go').click(); await W(500); [...document.querySelectorAll('#modal .card')].forEach(e=>e.click()); await W(150); document.querySelector('#modal footer button.go').click(); await W(600); return [NM('bf').length, STK().filter(x=>/deal 3 damage|deals 3 damage/.test(x)).length];")
        check('Scapeshift for Valakut and five Mountains: no trigger (four others each)', r == [6, 0], str(r))
        r = J("for(let i=0;i<7;i++) PM('forest'); LIB('mountain','mountain','mountain','mountain','mountain','mountain','valakut, the molten pinnacle'); await CAST('scapeshift'); const el=[...document.querySelectorAll('#modal .card')]; el.forEach(e=>e.click()); await W(150); document.querySelector('#modal footer button.go').click(); await W(500); [...document.querySelectorAll('#modal .card')].forEach(e=>e.click()); await W(150); document.querySelector('#modal footer button.go').click(); await W(600); return [NM('bf').length, STK().filter(x=>/deal 3 damage|deals 3 damage/.test(x)).length];")
        check('...and six Mountains: six triggers', r == [7, 6], str(r))
        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
fails = [n for n, ok in results if not ok]
print(f"\n{'ALL PASS' if not fails else 'SOME FAILED'} ({len(results)-len(fails)}/{len(results)})")
sys.exit(1 if fails else 0)
