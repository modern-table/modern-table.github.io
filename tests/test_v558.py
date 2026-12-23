"""v5.58: an Amulet Titan list. Vesuva and Echoing Deeps put onto the battlefield by an effect (one Amulet trigger, both asked in turn, no copying a land that
enters with it, a copied Saga's lore counter, a copied Forest), Urza's Saga's Construct ability from chapter II, Genesis Device's Planet cards, Boil and Choke,
and Practice's side of Choke, Skyline Cascade and Relic of Progenitus. Practice game, baked card data (the list is in src/extra.txt)."""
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

        # ---- one Amulet trigger, whoever puts the land in
        r = J("PM('amulet of vigor'); PM('gruul turf'); LIB('vesuva','forest'); " + TITAN + "await SEL('Vesuva'); const before=UNT(), q=MODAL(); PICK('Turf'); await W(400); return [before, /Vesuva: choose/.test(q), STK(), G.me.bf.filter(x=>x.tap).length];")
        check('Primeval Titan finds Vesuva: no Amulet trigger before the choice, then the bounce trigger and one untap', r == [[], True, ["When this land enters, return a land you control to its owner's hand.", 'Untap Gruul Turf.'], 1], str(r))
        r = J("PM('amulet of vigor'); PM('amulet of vigor'); PM('gruul turf'); LIB('vesuva'); " + TITAN + "await SEL('Vesuva'); PICK('Turf'); await W(400); return UNT();")
        check('…two Amulets: two untaps', r == ['Untap Gruul Turf.'] * 2, str(r))
        r = J("PM('amulet of vigor'); PM('gruul turf'); LIB('vesuva'); " + TITAN + "await SEL('Vesuva'); BTN('copy nothing'); await W(400); return [UNT(), NM('bf')];")
        check('…copying nothing: a tapped Vesuva, one untap', r == [['Untap Vesuva.'], ['Amulet of Vigor', 'Gruul Turf', 'Primeval Titan', 'Vesuva']], str(r))
        r = J("PM('amulet of vigor'); LIB('vesuva','forest'); " + TITAN + "await SEL('Vesuva'); return [UNT(), MODAL()];")
        check('…no land to copy: no window, one untap', r == [['Untap Vesuva.'], ''], str(r))
        r = J("PM('amulet of vigor'); G.me.gy.push(mk(keyOf('gruul turf'))); LIB('echoing deeps'); " + TITAN + "await SEL('Deeps'); PICK('Turf'); await W(400); return [UNT(), cdata(G.me.bf[2]).t];")
        check('Echoing Deeps the same (and a Cave)', r[0] == ['Untap Gruul Turf.'] and 'Cave' in r[1], str(r))
        r = J("PM('amulet of vigor'); PM('gruul turf'); PM('forest'); LIB('vesuva'); await CAST('scapeshift'); await SEL('Forest'); await SEL('Vesuva'); PICK('Turf'); await W(400); return UNT();")
        check('Scapeshift: one untap', r == ['Untap Gruul Turf.'], str(r))
        r = J("PM('amulet of vigor'); PM('gruul turf'); HD('vesuva'); await CAST('arboreal grazer'); TOP(); await W(300); PICK('Vesuva'); await W(400); PICK('Turf'); await W(400); return UNT();")
        check('Arboreal Grazer: one untap', r == ['Untap Gruul Turf.'], str(r))
        r = J("PM('amulet of vigor'); PM('gruul turf'); await PLAY('vesuva'); PICK('Turf'); await W(400); return UNT();")
        check('played from the hand: one untap, as before', r == ['Untap Gruul Turf.'], str(r))
        r = J("PM('amulet of vigor'); PM('spelunking'); PM('gruul turf'); LIB('vesuva'); " + TITAN + "await SEL('Vesuva'); PICK('Turf'); await W(400); BTN('Enter untapped'); await W(300); return [UNT(), G.me.bf.some(x=>x.tap)];")
        check('with Spelunking, choosing untapped (v5.61): no untap', r == [[], False], str(r))
        r = J("""PM('amulet of vigor'); PM('gruul turf'); HD('vesuva'); G.me.lib=[mk(keyOf('lightning bolt')), mk(keyOf('forest'))]; await CAST('cultivator colossus'); TOP(); await W(500); [...document.querySelectorAll('#coPanel .coland, #coLands .card')].find(e=>/vesuva/i.test(e.outerHTML)).click(); await W(500); PICK('Turf'); await W(900);
            const held=heldTrigs().map(x=>x.cu.o); const cl=rx=>{ const b=[...document.querySelectorAll('#coPanel button')].find(b=>rx.test(b.textContent)); if(b) b.click(); }; cl(/Done|Don't/); await W(500); cl(/Add triggers/); await W(500); return [held, STK().length];""")
        check('Cultivator Colossus: its panel holds the bounce trigger and one untap', sorted(r[0]) == ['Untap Gruul Turf.', "When this land enters, return a land you control to its owner's hand."] and r[1] == 2, str(r))

        # ---- both at once
        r = J("PM('amulet of vigor'); PM('forest'); G.me.gy.push(mk(keyOf('simic growth chamber'))); LIB('echoing deeps','vesuva'); " + TITAN + "await SEL('Deeps','Vesuva'); const w1=MODAL(); PICK(/Vesuva: choose/.test(w1)?'Forest':'Growth'); await W(400); const w2=MODAL(); PICK(/Vesuva: choose/.test(w2)?'Forest':'Growth'); await W(400); return [[w1,w2].map(w=>w.split(':')[0]).sort(), w1+w2, NM('bf'), UNT().sort(), MODAL()];")
        check('Titan finds Vesuva and Echoing Deeps: each asks in turn', r[0] == ['Echoing Deeps', 'Vesuva'] and sorted(r[2]) == ['Amulet of Vigor', 'Forest', 'Forest', 'Primeval Titan', 'Simic Growth Chamber'] and r[3] == ['Untap Forest.', 'Untap Simic Growth Chamber.'] and r[4] == '', str(r))
        r = J("PM('forest'); LIB('gruul turf','vesuva'); " + TITAN + "await SEL('Turf','Vesuva'); const w=MODAL(); BTN('copy nothing'); await W(300); return w;")
        check('Vesuva can\'t copy the land that enters with it', 'Forest' in r and 'Gruul Turf' not in r, r)
        r = J("LIB('gruul turf','vesuva'); " + TITAN + "await SEL('Turf','Vesuva'); const a=[MODAL(), NM('bf')]; G.me.st=[]; G.me.arrows=[]; await PLAY('vesuva'); return [...a, MODAL()];")
        check('…nothing else to copy: it stays Vesuva; a later Vesuva may copy that land', r[0] == '' and 'Vesuva' in r[1] and 'Gruul Turf' in r[2], str(r))
        r = J("PM('gruul turf'); await PLAY('vesuva'); PICK('Turf'); await W(400); G.me.bf.splice(0,1); G.me.st=[]; G.me.lp=null; await PLAY('vesuva'); PICK('Turf'); await W(400); return NM('bf');")
        check('copying a Vesuva that is a Gruul Turf gives a Gruul Turf', r == ['Gruul Turf', 'Gruul Turf'], str(r))

        # ---- copied Sagas and Forests
        r = J("""const s=PM("urza's saga"); s.c=2; const c=await PLAY('vesuva'); PICK('Saga'); await W(400); const x=find(c.id).c, a=[x.c, STK()]; sagaTick(4); await W(200); return [...a, x.c, s.c];""")
        check('Vesuva copying Urza\'s Saga: one lore counter and chapter I, then II next turn', r[0] == 1 and len(r[1]) == 1 and '{C}' in r[1][0] and r[2:] == [2, 3], str(r))
        r = J("""G.me.gy.push(mk(keyOf("urza's saga"))); const c=await PLAY('echoing deeps'); PICK('Saga'); await W(400); return [find(c.id).c.c, STK().length];""")
        check('Echoing Deeps copying it: the same', r == [1, 1], str(r))
        r = J("for(let i=0;i<5;i++) PM('forest'); PM('roiling canopy'); PM('primeval titan'); await PLAY('vesuva'); PICK('Forest'); await W(400); return STK();")
        check('Vesuva copying a Forest triggers Roiling Canopy once', r == ['Target creature you control gets +3/+3 until end of turn.'], str(r))
        r = J("for(let i=0;i<5;i++) PM('forest'); PM('roiling canopy'); PM('yavimaya, cradle of growth'); PM('primeval titan'); await PLAY('vesuva'); PICK('Forest'); await W(400); return STK().length;")
        check('…also once when Yavimaya already made it a Forest', r == 1, str(r))

        # ---- Urza's Saga
        r = J("""const c=await PLAY("urza's saga"); const x=find(c.id).c, a=()=>abilitiesOf(x).length, one=a(); TOP(); await W(200); const one2=a(), mana=manaAbilities(x).length; sagaTick(4); await W(100); const wait=a(); TOP(); await W(200); const two=a(); activate(x.id, abilitiesOf(x)[0]); await W(200); TOP(); await W(300); return [one, one2, mana, wait, two, NM('bf').length];""")
        check('Urza\'s Saga: Constructs only after chapter II has resolved; {C} from chapter I', r == [0, 0, 1, 0, 1, 2], str(r))

        # ---- Genesis Device
        r = J("DB[keyOf('Testworld')]=toDB({name:'Testworld', mana_cost:'', type_line:'Land — Planet', oracle_text:'{T}: Add {G}.', colors:[], layout:'normal', id:'tw'}); LIB('testworld','forest','gruul turf'); await CAST('genesis device'); TOP(); await W(400); const w=MODAL(); await SEL('Testworld'); return [w, G.me.bf.map(x=>[cdata(x).n, !!x.tap])];")
        check('Genesis Device finds a basic or a Planet, tapped', 'Forest' in r[0] and 'Testworld' in r[0] and 'Gruul Turf' not in r[0] and r[1] == [['Genesis Device', False], ['Testworld', True]], str(r))

        # ---- Boil, Choke
        r = J("PM('simic growth chamber'); PM('island'); PM('steam vents',{o:oppId()}); PM('mountain',{o:oppId()}); await CAST('boil'); await W(200); return [NM('bf'), ONM('bf'), learnedK('boil'), learnedK('choke'), !!BAKED.boil, !!BAKED.choke];")
        check('Boil destroys every Island on both sides, and both cards are built in', r == [['Simic Growth Chamber'], ['Mountain'], True, True, True, True], str(r))
        for on in ('true', 'false'):
            r = J("PM('choke'); const cs=['island','steam vents','forest'].map(k=>{ const c=PM(k,{o:oppId()}); c.tap=true; return c; }); G.opp.turns=" + on + "; if(G.opp.turns) dummyTurnStart(4); else dummyRefresh(); await W(200); G.opp.turns=false; return cs.map(c=>!!c.tap);")
            check(f'Choke keeps Practice\'s Islands tapped (Practice takes turns: {on})', r == [True, True, False], str(r))
        r = J("const t=PM('primeval titan',{o:oppId()}); t.tap=true; await PLAY('skyline cascade'); finishMode(t.id); await W(200); TOP(); await W(300); G.opp.turns=true; dummyTurnStart(4); const a=!!t.tap; dummyTurnStart(6); await W(100); G.opp.turns=false; return [a, !!t.tap];")
        check('Skyline Cascade: Practice\'s creature misses one untap step, then untaps', r == [True, False], str(r))

        # ---- Relic of Progenitus against Practice
        r = J("const c=PM('relic of progenitus'); G.opp.gy.push(mk(keyOf('lightning bolt'),{o:oppId()}), mk(keyOf('fatal push'),{o:oppId()})); render(); activate(c.id, abilitiesOf(c)[0]); await W(300); if(G.mode) finishMode(oppId()); await W(200); TOP(); await W(1200); const w=MODAL(); PICK('Bolt'); await W(1200); return [w, ONM('gy'), ONM('ex'), NM('bf'), G.myId, DSW];")
        check('Relic of Progenitus: a card is chosen from Practice\'s graveyard and exiled', 'graveyard' in r[0] and 'your graveyard' not in r[0] and r[1:4] == [['Fatal Push'], ['Lightning Bolt'], ['Relic of Progenitus']] and r[5] == 0, str(r))

        r = p.evaluate("() => NEWS.some(n=>n[0]==='v5.58')")
        check('v5.58 has its What\'s new line', r)
        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
fails = [n for n, ok in results if not ok]
print(f"\n{'ALL PASS' if not fails else 'SOME FAILED'} ({len(results)-len(fails)}/{len(results)})")
sys.exit(1 if fails else 0)
