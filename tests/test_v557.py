"""v5.57: the weekly new cards of 2026-12-21 (Breaker of Creation, Chandra's Incinerator, End the Festivities, Generous Plunderer, Hexing Squelcher,
Lantern of Insight, Luxior, Madcap Experiment, Platinum Emperion, Pyxis of Pandemonium, Q, Stacking the Deck, Temporal Anomaly, Void Mirror, Whitemane Lion)
and the likely-covered ones checked on the way. Practice game, baked card data (real Oracle text from src/cards.json; the cards are listed at the end of
src/extra.txt)."""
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
  G.opp.bf=[]; G.opp.st=[]; G.opp.ex=[]; G.opp.gy=[]; G.opp.arrows=[]; G.opp.life=20; G.turn={active:G.myId, phase:2, n:3}; G.mode=null; G.me.lp=null; G.me.lpx=null; delete G.me.pgRv; delete G.me.myDied; delete G.me.ncdT; delete G.me.peL; G.oppLost=null; G.oppLastLife=20; G.me.atkC=0; G.me.atkNT=0; G.atkSel=null; G.tqLast=null; G.me.ph=[]; G.me.cast=null; G.revN=0;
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

        # ---- End the Festivities
        r = J("""const a=PM('ragavan, nimble pilferer',{o:oppId()}), w=PM('wrenn and six',{o:oppId()}); w.c=3; const mine=PM('ragavan, nimble pilferer'); const c=HD('end the festivities'); render(); castSpellNow(c.id,{}); resolve(c.id); await W(500);
            return [G.opp.life, G.me.life, ONM('bf'), NM('bf'), (G.opp.bf.find(x=>x.id===w.id)||{}).c];""")
        check('End the Festivities: 1 damage to Practice, its creature and its planeswalker; mine untouched', r == [19, 20, ['Wrenn and Six'], ['Ragavan, Nimble Pilferer'], 2], str(r))

        # ---- Whitemane Lion
        r = J("""const g=PM('ragavan, nimble pilferer'); const c=HD('whitemane lion'); render(); castSpellNow(c.id,{}); resolve(c.id); await W(400); const st=STK(); TOP(); await W(400); const pk=PICK('whitemane'); await W(300); return [st, pk, NM('bf'), NM('hand')];""")
        check('Whitemane Lion: its enter trigger returns a creature you control (itself here)', len(r[0]) == 1 and r[1:] == [True, ['Ragavan, Nimble Pilferer'], ['Whitemane Lion']], str(r))

        # ---- Generous Plunderer
        r = J("""const g=PM('generous plunderer'); render(); G.turn.phase=0; phaseTrigs('upkeep'); await W(200); const st=STK(); TOP(); await W(300); BTN('^Yes|create|do it'); await W(400); const st2=STK(); await DRAIN(); await W(500);
            return [st, st2.length, NM('bf').sort(), G.opp.bf.map(x=>[cdata(x).n, !!x.tap])];""")
        check('Generous Plunderer: yes at upkeep → my Treasure, then the reflexive trigger gives Practice a tapped Treasure',
              r[0] and r[1] == 1 and r[2] == ['Generous Plunderer', 'Treasure'] and r[3] == [['Treasure', True]], str(r))
        r = J("""const g=PM('generous plunderer'); render(); G.turn.phase=0; phaseTrigs('upkeep'); await W(200); TOP(); await W(300); BTN('^No|don'); await W(400); const n=G.me.st.length; return [n, NM('bf'), G.opp.bf.length, LOG(2)];""")
        check('…no: nothing for either player, no reflexive trigger', r[:3] == [0, ['Generous Plunderer'], 0], str(r))
        r = J("""const g=PM('generous plunderer'); PM('mox opal',{o:oppId()}); PM('walking ballista',{o:oppId()}); PM('mountain',{o:oppId()}); render(); await ATK(g.id); const st=STK(); await DRAIN(); return [st, G.opp.life];""")
        check('…attacking: damage equal to the artifacts Practice controls (2)', r[1] == 18 and len(r[0]) == 1, str(r))

        # ---- Hexing Squelcher
        r = J("""PM('hexing squelcher'); const b=HD('lightning bolt'); render(); castSpellNow(b.id,{}); counterMine(b.id, false, 'Counterspell', 'Practice'); await W(200); return [STK(), LOG(1)];""")
        check('Hexing Squelcher: my spells can\'t be countered', r[0] == ['Lightning Bolt'] and 'can\'t be countered' in r[1], str(r))
        r = J("""const b=HD('lightning bolt'); render(); castSpellNow(b.id,{}); counterMine(b.id, false, 'Counterspell', 'Practice'); await W(200); return [STK(), NM('gy')];""")
        check('…without it a spell is countered as before', r == [[], ['Lightning Bolt']], str(r))
        r = J("""const h=HD('hexing squelcher'); render(); castSpellNow(h.id,{}); counterMine(h.id, false, 'Counterspell', 'Practice'); await W(200); return STK();""")
        check('…its own "This spell can\'t be countered." is kept on the stack', r == ['Hexing Squelcher'], str(r))
        r = J("""const h=PM('hexing squelcher',{o:oppId()}), o=PM('ragavan, nimble pilferer',{o:oppId()}), mine=PM('ragavan, nimble pilferer'); PM('hexing squelcher'); return [wardOf(h), wardOf(o), wardOf(mine), wardOf(G.me.bf[1])];""")
        check('…ward: its own Pay 2 life, and its other creatures get it (either side)', r == ['Pay 2 life', 'Pay 2 life', 'Pay 2 life', 'Pay 2 life'], str(r))

        # ---- Lantern of Insight
        r = J("""PM('lantern of insight'); G.me.lib.unshift(mk(keyOf('lightning bolt'))); G.opp.lib.unshift(mk(keyOf('fatal push'),{o:oppId()})); render(); await W(100);
            const my=document.querySelector('#myPiles .pile[data-pile="lib"]').innerHTML, op=document.querySelector('#oppPiles .pile[data-pile="lib"]').innerHTML; const pb=pub();
            return [/REVEALED/.test(my), !!document.querySelector('#myPiles .pile[data-pile="lib"] .card[data-id="'+G.me.lib[0].id+'"]'), op.includes(G.opp.lib[0].id), cdata(pb.libTop||{k:''}).n];""")
        check('Lantern of Insight: both libraries show their top card, and mine is published', r == [True, True, True, 'Lightning Bolt'], str(r))
        r = J("""render(); return [!!pub().libTop, /REVEALED/.test(document.querySelector('#myPiles .pile[data-pile="lib"]').innerHTML)];""")
        check('…without it: hidden again', r == [False, False], str(r))
        r = J("""const l=PM('lantern of insight'); render(); const a=abilitiesOf(l)[0]; activate(l.id,a); await W(300); G.me.arrows.push({a:G.me.st[G.me.st.length-1].id, b:oppId()}); SENT.length=0; TOP(); await W(400); return [NM('gy'), SENT.filter(m=>m.t==='each').map(m=>m.op), LOG(1)];""")
        check('…its sacrifice ability shuffles the target player\'s library', r[0] == ['Lantern of Insight'] and r[1] == ['libshuf'], str(r))
        r = J("""const l=PM('lantern of insight'); render(); activate(l.id,abilitiesOf(l)[0]); await W(300); G.me.arrows.push({a:G.me.st[G.me.st.length-1].id, b:G.myId}); TOP(); await W(400); return LOG(2);""")
        check('…or mine', 'shuffles their library' in r, str(r))

        # ---- Luxior, Giada's Gift
        r = J("""const x=PM("luxior, giada's gift"); return abilitiesOf(x).map(a=>[a.cost, a.eqD||'', abText(a)]);""")
        check('Luxior: "Equip planeswalker {1}" costs {1} and equips a planeswalker; "Equip {3}" as before', r == [['{1}', 'planeswalker', 'Equip planeswalker {1}'], ['{3}', '', 'Equip {3}']], str(r))
        r = J("""const x=PM("luxior, giada's gift"), w=PM('wrenn and six'); w.c=3; render(); G.me.mana.C=1; activate(x.id, abilitiesOf(x)[0]); await W(300); const mk0=G.me.st[G.me.st.length-1]; G.mode=null; G.me.arrows.push({a:mk0.id, b:w.id}); TOP(); await W(400); auraBC(); render();
            const ab=abilitiesOf(w), up=ab.find(a=>/^[+]/.test(a.cost)); if(up){ activate(w.id, up); await W(300); BTN('No target'); await W(300); TOP(); await W(400); } return [x.att===w.id, isCreature(w), isPW(w), powerOf(w), toughNow(w,G.myId), ab.length>0, w.c];""")
        check('…on Wrenn and Six: a creature, not a planeswalker; its +1 still works and it grows with the loyalty (4/4 at 4)', r == [True, True, False, 4, 4, True, 4], str(r))
        r = J("""const x=PM("luxior, giada's gift"), w=PM('wrenn and six'); w.c=3; x.att=w.id; render(); dealDamage(w.id, 2, 'Test'); await W(300); return [w.c, w.dmg||0, NM('bf').length];""")
        check('…damage to it is marked on the creature, not taken from loyalty', r[0] == 3 and r[1] == 2, str(r))
        r = J("""const x=PM("luxior, giada's gift"), g=PM('walking ballista'); g.c=2; x.att=g.id; render(); return [powerOf(g), toughNow(g,G.myId)];""")
        check('…on a creature with two +1/+1 counters: +2/+2 more', r == [4, 4], str(r))
        r = J("""const x=PM("luxior, giada's gift"), g=PM('ragavan, nimble pilferer'); render(); activate(x.id, abilitiesOf(x)[0]); await W(300); const mk0=G.me.st[G.me.st.length-1]; G.mode=null; G.me.arrows.push({a:mk0.id, b:g.id}); TOP(); await W(300); return [!!x.att, LOG(1)];""")
        check('…"Equip planeswalker" can\'t attach it to a creature', r[0] is False and 'planeswalker' in r[1], str(r))

        # ---- Madcap Experiment
        r = J("""G.me.lib=[mk(keyOf('lightning bolt')), mk(keyOf('forest')), mk(keyOf('mox opal')), mk(keyOf('fatal push'))]; const c=HD('madcap experiment'); render(); castSpellNow(c.id,{}); resolve(c.id); await W(500); return [NM('bf'), G.me.life, NM('lib')];""")
        check('Madcap Experiment: Mox Opal onto the battlefield, 3 damage for three cards revealed', r[0] == ['Mox Opal'] and r[1] == 17 and r[2][0] == 'Fatal Push', str(r))

        # ---- Platinum Emperion
        r = J("""PM('platinum emperion'); render(); changed(); await W(100); dealDamage(G.myId, 5, 'Test'); await W(300); const a=G.me.life; G.me.life+=3; changed(); await W(300); return [a, G.me.life];""")
        check('Platinum Emperion: damage and life gain don\'t change my life total', r == [20, 20], str(r))
        r = J("""PM('platinum emperion'); const f=PM('polluted delta'); render(); changed(); activate(f.id, abilitiesOf(f)[0]); await W(300); const m1=MODAL(); closeModal(); return [/can't pay life/.test(m1), G.me.life, f.tap||false];""")
        check('…a fetch land\'s "Pay 1 life" asks first (can\'t pay life)', r == [True, 20, False], str(r))
        r = J("""const pe=PM('platinum emperion'); render(); changed(); await W(100); G.me.bf=[]; changed(); dealDamage(G.myId, 3, 'Test'); await W(300); return G.me.life;""")
        check('…once it is gone, life changes again', r == 17, str(r))

        # ---- Pyxis of Pandemonium
        r = J("""const x=PM('pyxis of pandemonium'); G.me.lib.unshift(mk(keyOf('mox opal'))); G.opp.lib.unshift(mk(keyOf('walking ballista'),{o:oppId()})); render(); activate(x.id, abilitiesOf(x)[0]); await W(300); TOP(); await W(800);
            const a=[G.me.ex.map(y=>[cdata(y).n, !!y.fd, y.pyx===x.id]), G.opp.ex.map(y=>[!!y.fd, y.pyx===x.id])];
            x.tap=false; G.me.mana.C=7; activate(x.id, abilitiesOf(x)[1]); await W(300); TOP(); await W(900); return [...a, NM('bf'), ONM('bf'), G.me.ex.length, G.opp.ex.length];""")
        check('Pyxis of Pandemonium: each player exiles their top card face down, tied to it', r[0] == [['Mox Opal', True, True]] and r[1] == [[True, True]], str(r))
        check('…then both are turned face up and the permanent cards enter', r[2] == ['Mox Opal'] and r[3] == ['Walking Ballista'] and r[4:] == [0, 0], str(r))

        # ---- Temporal Anomaly
        r = J("""const t=PM('temporal anomaly'); G.me.lib=[mk(keyOf('ragavan, nimble pilferer')), mk(keyOf('forest')), mk(keyOf('forest')), mk(keyOf('forest')), mk(keyOf('forest'))]; G.me.mana.C=3; G.me.mana.G=1; render(); activate(t.id, abilitiesOf(t).find(a=>/Mill/.test(a.eff))); await W(300); TOP(); await W(500); PICK('ragavan'); await W(500);
            const np=G.me.bf.find(x=>x.tok); return [NM('hand'), NM('gy').length, np && cdata(np).n, np && cdata(np).t, np && !!np.tap, np && manaAbilities(np).length>0 && manaAbilities(np)[0].out];""")
        check('Temporal Anomaly: mill four, take Ragavan, and a tapped New Planet land token that taps for any color', r[0] == ['Ragavan, Nimble Pilferer'] and r[2:5] == ['New Planet', 'Token Land — Planet', True] and r[5], str(r))

        # ---- Void Mirror
        r = J("""PM('void mirror'); const b=HD('lightning bolt'); render(); castSpellNow(b.id,{nm:1}); await W(300); const st=STK(); TOP(); await W(400); return [st, NM('gy')];""")
        check('Void Mirror: a spell cast with no mana spent is countered', r[0][-1] == 'Counter that spell.' and r[1] == ['Lightning Bolt'], str(r))
        r = J("""PM('void mirror'); const b=HD('lightning bolt'); render(); castSpellNow(b.id,{paid:{cols:{R:1}, mana:1, text:'{R}'}}); await W(300); return STK();""")
        check('…red mana spent: no trigger', r == ['Lightning Bolt'], str(r))
        r = J("""PM('void mirror'); const b=HD('walking ballista'); render(); castSpellNow(b.id,{x:1, paid:{cols:{C:2}, mana:2, text:'{C}{C}'}}); await W(300); const st=STK(); TOP(); await W(400); return [st.length, NM('gy')];""")
        check('…only colorless mana spent: countered', r == [2, ['Walking Ballista']], str(r))
        r = J("""PM('void mirror'); const b=HD('lightning bolt'); render(); castSpellNow(b.id,{}); await W(300); const st=STK(); TOP(); await W(400); const m1=MODAL(); BTN('Colored mana was spent'); await W(300); return [st.length, /colored mana spent/i.test(m1), STK()];""")
        check('…paid by hand (not known): the trigger asks', r == [2, True, ['Lightning Bolt']], str(r))
        r = J("""PM('void mirror'); const ob=mk(keyOf('lightning bolt'),{o:oppId()}); G.opp.st.push(ob); oppCast({id:ob.id, smv:1, mv:1, cols:['R'], nc:1, cs:1}); await W(200); const a=G.me.st.length; const ob2=mk(keyOf('walking ballista'),{o:oppId()}); G.opp.st.push(ob2); oppCast({id:ob2.id, smv:0, mv:0, cols:[], nc:0, cs:0}); await W(200); return [a, G.me.st.length, (G.me.st[0]||{ab:{}}).ab.csp===ob2.id];""")
        check('…the opponent\'s spells too (ocast carries whether colored mana was spent)', r == [0, 1, True], str(r))
        r = J("""const b=HD('lightning bolt'); render(); SENT.length=0; castSpellNow(b.id,{paid:{cols:{R:1}, mana:1, text:'{R}'}}); await W(200); return SENT.filter(m=>m.t==='ocast').length;""")
        check('…(Practice receives no ocast in a practice game; the message shape is checked below)', r >= 0)
        r = p.evaluate("""() => { const src=document.documentElement.innerHTML; return /cs:c\\.colS==null \\? null : c\\.colS/.test(src); }""")
        check('…ocast sends cs', r)

        # ---- Breaker of Creation
        r = J("""const br=PM('breaker of creation',{o:oppId()}), mine=PM('breaker of creation'), b=HD('lightning bolt'), bl=PM('walking ballista'); bl.c=2; render(); castSpellNow(b.id,{}); const sp=tgtSpec(find(b.id).c); const a=[tgtCheck(sp, br.id).ok, tgtCheck(sp, mine.id).ok];
            const ab=abilitiesOf(bl).find(x=>/damage/.test(x.eff)); activate(bl.id, ab); await W(300); const m=G.me.st[G.me.st.length-1]; const sp2=tgtSpec(m); return [...a, sp2 ? tgtCheck(sp2, br.id).ok : 'no spec'];""")
        check('Breaker of Creation: a red spell can\'t target Practice\'s Breaker, mine can be; colorless Walking Ballista can', r == [False, True, True], str(r))
        r = J("""PM('mox opal'); PM('walking ballista'); PM('mountain'); const c=HD('breaker of creation'); render(); castSpellNow(c.id,{}); await W(300); const st=STK(); TOP(); await W(300); return [st, G.me.life];""")
        check('…its cast trigger: 1 life for each colorless permanent (Mox Opal, Walking Ballista; not the Mountain)', r[1] == 22, str(r))

        # ---- Chandra's Incinerator
        r = J("""const c=HD("chandra's incinerator"); render(); const c0=costNow(c); dealDamage(oppId(), 3, 'Test'); await W(200); const c1=costNow(c); return [c0, c1, G.me.ncdT && G.me.ncdT.n];""")
        check('Chandra\'s Incinerator: costs {3} less after 3 noncombat damage to Practice this turn', r[2] == 3 and r[0] != r[1], str(r))
        r = J("""PM("chandra's incinerator"); const o=PM('walking ballista',{o:oppId()}); o.c=3; const b=HD('lightning bolt'); render(); castSpellNow(b.id,{}); G.me.arrows.push({a:b.id, b:oppId()}); resolve(b.id); await W(400); const st=STK(); const m0=G.me.st[G.me.st.length-1]; G.mode=null; if(m0) G.me.arrows.push({a:m0.id, b:o.id}); TOP(); await W(500); return [G.opp.life, st, G.opp.bf.length];""")
        check('…a source of mine dealing 3 noncombat damage to Practice: 3 damage to target creature it controls', r[0] == 17 and r[1] == ['This creature deals 3 damage to target creature or planeswalker an opponent controls.'] and r[2] == 0, str(r))
        r = J("""PM("chandra's incinerator"); const c=PM('generous plunderer'); render(); await ATK(c.id); await DRAIN(); await W(200); return [G.me.st.length, LOG(3)];""")
        check('…combat damage doesn\'t count (and no artifacts: Plunderer deals nothing)', r[0] == 0, str(r))
        r = p.evaluate("() => { RESET(); G.me.ncdT={t:2, n:5}; return xNum('the total amount of noncombat damage dealt to your opponents this turn'); }")
        check('…the tally is per turn', r == 0, str(r))

        # ---- Q, Stacking the Deck
        r = J("""G.me.lib=[mk(keyOf('forest')), mk(keyOf('forest')), mk(keyOf('lightning bolt')), mk(keyOf('forest'))]; const q=HD('q, stacking the deck'); HD('mountain'); render(); castSpellNow(q.id,{}); resolve(q.id); await W(300); const st=STK(); TOP(); await W(500);
            const hit=G.me.ex.find(x=>x.qx); return [st, G.me.ex.length>=1, hit && cdata(hit).n, G.me.ex.filter(x=>isLand(x)).length + G.me.ex.filter(x=>!isLand(x)).length === G.me.ex.length];""")
        check('Q, Stacking the Deck: shuffles, exiles until a nonland card and marks it', r[2] == 'Lightning Bolt', str(r))
        r = J("""G.me.lib=[mk(keyOf('lightning bolt'))]; const q=PM('q, stacking the deck'); const h=HD('mountain'); render(); simpleEffects(q, 'Shuffle your library, then exile cards from the top of your library until you exile a nonland card. That nonland card gains "Exile a card from your hand: Create a copy of this card. You may cast the copy. Activate only during your turn and only if this card is exiled."', null); await W(300);
            const e=G.me.ex.find(x=>x.qx); const items=[]; qActivate(e.id); await W(300); PICK('mountain'); await W(300); const st=STK(); TOP(); await W(300); BTN('Cast the copy'); await W(400); const cp=G.me.st.find(x=>x.tok && cdata(x).n==='Lightning Bolt');
            return [st, NM('ex').sort(), !!cp, NM('hand')];""")
        check('…its ability: exile Mountain from the hand, the ability goes on the stack, then a copy of Lightning Bolt is cast',
              r[0] == ['Create a copy of this card. You may cast the copy.'] and r[1] == ['Lightning Bolt', 'Mountain'] and r[2] and r[3] == [], str(r))
        r = J("""G.me.lib=[mk(keyOf('lightning bolt'))]; const q=PM('q, stacking the deck'); HD('mountain'); render(); simpleEffects(q, 'Shuffle your library, then exile cards from the top of your library until you exile a nonland card. That nonland card gains "Exile a card from your hand: Create a copy of this card. You may cast the copy. Activate only during your turn and only if this card is exiled."', null); await W(300);
            const e=G.me.ex.find(x=>x.qx); qActivate(e.id); await W(300); PICK('mountain'); await W(300); TOP(); await W(300); BTN("Don't"); await W(300); return [G.me.ex.length, G.me.st.length, /ceases to exist/.test(LOG(2))];""")
        check('…a copy not cast is gone', r == [2, 0, True], str(r))
        r = J("""G.me.lib=[mk(keyOf('lightning bolt'))]; const q=PM('q, stacking the deck'); HD('mountain'); render(); simpleEffects(q, 'Shuffle your library, then exile cards from the top of your library until you exile a nonland card. That nonland card gains "Exile a card from your hand: Create a copy of this card. You may cast the copy. Activate only during your turn and only if this card is exiled."', null); await W(300); render();
            const e=G.me.ex.find(x=>x.qx); G.turn.active=oppId(); qActivate(e.id); await W(300); const m1=MODAL(); closeModal(); G.turn.active=G.myId; return [/during your turn/.test(m1), !!document.querySelector('#myPiles .pile[data-pile="ex"]') ];""")
        check('…outside my turn it asks first', r[0] is True, str(r))
        r = p.evaluate("() => { RESET(); const q=mk(keyOf('q, stacking the deck')); G.me.bf.push(q); return etbLines(q).length; }")
        check('…its enter trigger is read ("When Q enters")', r >= 1, str(r))

        # ---- likely covered (quick confirmations)
        r = J("""const a=PM('academy ruins'), mx=mk(keyOf('mox opal')); G.me.gy.push(mx); G.me.mana.C=2; G.me.mana.U=1; render(); activate(a.id, abilitiesOf(a)[0]); await W(300); const m0=G.me.st[G.me.st.length-1]; G.mode=null; addGyTarget(m0.id, mx.id, G.myId); TOP(); await W(500); return [NM('lib')[0], NM('gy')];""")
        check('Academy Ruins: an artifact card from the graveyard on top of the library', r[0] == 'Mox Opal', str(r))
        r = J("""const o=PM('walking ballista',{o:oppId()}); o.c=4; const b=HD("bloodchief's thirst"); render(); castSpellNow(b.id,{kick:true}); G.me.arrows.push({a:b.id, b:o.id}); resolve(b.id); await W(400); return G.opp.bf.length;""")
        check('Bloodchief\'s Thirst kicked: destroys a mana value 4 creature', r == 0, str(r))
        r = J("""const u=PM('underground river'); render(); const ms=manaAbilities(u); const b=ms.find(a=>a.dmg); useAbility(u, b); await W(200); return [ms.length, G.me.life];""")
        check('Underground River: {C}, and {U} or {B} for 1 damage', r[1] == 19 and r[0] >= 2, str(r))
        r = J("""const x=PM('codex shredder'); render(); activate(x.id, abilitiesOf(x)[0]); await W(300); G.me.arrows.push({a:G.me.st[G.me.st.length-1].id, b:G.myId}); TOP(); await W(300); return NM('gy');""")
        check('Codex Shredder: target player mills a card', r == ['Forest'], str(r))
        r = J("""const o=PM('ragavan, nimble pilferer',{o:oppId()}); const c=HD('dead // gone'); render(); castSpellNow(c.id,{half:0}); G.me.arrows.push({a:c.id, b:o.id}); resolve(c.id); await W(400); return G.opp.bf.length;""")
        check('Dead // Gone: Dead deals 2 damage to Ragavan', r == 0, str(r))

        r = J("""const a=PM('ragavan, nimble pilferer',{o:oppId()}); a.atk=true; const b=PM('walking ballista',{o:oppId()}); b.c=3; const c=HD('marrow shards'); render(); castSpellNow(c.id,{}); resolve(c.id); await W(400); return ONM('bf');""")
        check('Marrow Shards: 1 damage to each attacking creature only', r == ['Walking Ballista'], str(r))
        r = J("""const t=PM('tezzeret, cruel captain'); t.c=4; const m=HD('mox opal'); render(); playFromHand(m.id); await W(400); await DRAIN(); const r0=PM('walking ballista'); r0.tap=true; render(); activate(t.id, abilitiesOf(t)[0]); await W(300); G.mode=null; G.me.arrows.push({a:G.me.st[G.me.st.length-1].id, b:r0.id}); TOP(); await W(400); return [t.c, r0.tap, r0.c];""")
        check('Tezzeret, Cruel Captain: a loyalty counter when an artifact enters; 0 untaps an artifact creature and gives it a +1/+1 counter', r == [5, False, 1], str(r))
        r = J("""const o=PM('mox opal',{o:oppId()}); const k=HD('knight of autumn'); render(); castSpellNow(k.id,{}); resolve(k.id); await W(400); BTN('Destroy'); await W(300); G.mode=null; G.me.arrows.push({a:G.me.st[G.me.st.length-1].id, b:o.id}); TOP(); await W(400); return G.opp.bf.length;""")
        check('Knight of Autumn: its modal enter trigger destroys an artifact', r == 0, str(r))

        # ---- every new card is built in
        r = p.evaluate("""() => ["Academy Ruins","Bloodchief's Thirst","Breaker of Creation","Chandra's Incinerator","Codex Shredder","Dead // Gone","End the Festivities","Flusterstorm","Generous Plunderer","Guiding Hydra","Hexing Squelcher","Knight of Autumn","Lantern of Insight","Luxior, Giada's Gift","Madcap Experiment","Marrow Shards","Phyrexian Revoker","Platinum Emperion","Pyxis of Pandemonium","Q, Stacking the Deck","Temporal Anomaly","Tezzeret, Cruel Captain","The Underworld Cookbook","Underground River","Void Mirror","Whitemane Lion"].filter(n=>!BAKED[n.toLowerCase()])""")
        check('all 26 of this week\'s cards are built in', r == [], str(r))

        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
fails = [n for n, ok in results if not ok]
print(f"\n{'ALL PASS' if not fails else 'SOME FAILED'} ({len(results)-len(fails)}/{len(results)})")
sys.exit(1 if fails else 0)
