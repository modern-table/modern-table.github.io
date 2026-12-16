"""v5.55: the two Rakdos Lizards decks the maintainer asked for (2026-12-16): Iridescent Vinelasher, Hired Claw, Scorch Spitter, Flamecache Gecko,
Gev, Scaled Scorch, Master of Barbs (and Massacre Girl, Most Wanted, with the same trigger), Ingris Stingerquill, Mount Doom; Magebane Lizard and
Hidetsugu Consumes All confirmed. A trigger whose one target is "target opponent" targets them by itself. Both 75s load with no unknown card.
Practice game, baked card data (real Oracle text from src/cards.json; the cards are listed at the end of src/extra.txt)."""
import os, socket, subprocess, sys, time, json
from playwright.sync_api import sync_playwright
ROOT = os.environ.get('MT_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p
PORT = _free_port()
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8)
results = []
DECKS = {'Lizards with Kirk': """3 Arena of Glory
3 Arid Mesa
3 Blood Crypt
4 Bloodstained Mire
1 Castle Locthwain
3 Marsh Flats
1 Raucous Theater
3 Mountain
1 Swamp
4 Iridescent Vinelasher
4 Hired Claw
4 Lightning Bolt
2 Scorch Spitter
4 Orcish Bowmasters
3 Gev, Scaled Scorch
4 Flamecache Gecko
4 Master of Barbs
3 The Naked Time
3 Ingris Stingerquill
3 Captain James T. Kirk
Sideboard
2 Nihil Spellbomb
2 Fatal Push
4 Thoughtseize
1 Kolaghan's Command
2 Hidetsugu Consumes All
2 Blood Moon
2 Magebane Lizard""", 'Lizards with Seasoned Pyromancer': """3 Arena of Glory
3 Arid Mesa
3 Blood Crypt
4 Bloodstained Mire
1 Castle Locthwain
3 Marsh Flats
1 Mount Doom
2 Mountain
1 Swamp
1 Raucous Theater
4 Iridescent Vinelasher
2 Fatal Push
4 Lightning Bolt
2 Scorch Spitter
4 Hired Claw
4 Orcish Bowmasters
4 Flamecache Gecko
4 Master of Barbs
4 Gev, Scaled Scorch
2 Seasoned Pyromancer
4 Ingris Stingerquill
Sideboard
4 Thoughtseize
2 Glistening Deluge
2 Magebane Lizard
1 Brotherhood's End
3 Obsidian Charmaw
1 Kolaghan's Command
2 Nihil Spellbomb"""}
def check(name, cond, extra=''):
    results.append((name, bool(cond))); print(('PASS' if cond else 'FAIL'), name, extra if not cond else '')
HELP = r"""
window.W=ms=>new Promise(r=>setTimeout(r,ms||400));
window.RESET=()=>{ S.autoPay=false; G.me.hand=[]; G.me.bf=[]; G.me.st=[]; G.me.gy=[]; G.me.ex=[]; G.me.arrows=[]; G.me.gtg=[]; G.me.mana=noMana(); G.me.life=20; G.me.ctr.energy=0;
  G.opp.bf=[]; G.opp.st=[]; G.opp.ex=[]; G.opp.gy=[]; G.opp.arrows=[]; G.opp.life=20; G.turn={active:G.myId, phase:2, n:3}; G.mode=null; G.me.lp=null; G.me.lpx=null; delete G.me.pgRv; delete G.me.myDied; G.oppLost=null; G.oppLastLife=20; G.me.atkC=0; G.me.atkNT=0; G.atkSel=null; G.tqLast=null; G.me.ph=[]; G.me.cast=null;
  for(let i=0;i<20;i++) G.me.lib.push(mk(keyOf('forest'))); while(G.opp.hand.length<7) G.opp.hand.push(mk(keyOf('lightning bolt'),{o:oppId()})); closeModal(); render(); };
window.LOG=n=>(G.log||[]).slice(-(n||6)).map(x=>x.text||'').join(' | ');
window.MODAL=()=>document.querySelector('#modal').hidden ? '' : document.querySelector('#modal').innerText.replace(/\s+/g,' ');
window.BTN=rx=>{ const b=[...document.querySelectorAll('#modal button')].find(b=>new RegExp(rx,'i').test(b.textContent)); if(b) b.click(); return b ? b.textContent : null; };
window.PICK=rx=>{ const el=[...document.querySelectorAll('#modal .card')].find(e=>{ const f=e.dataset.id && (find(e.dataset.id)||findAny(e.dataset.id)); return f && new RegExp(rx,'i').test(cname(f.c)); }); if(el) el.click(); return !!el; };
window.TOP=()=>{ const s=G.me.st[G.me.st.length-1]; if(s) resolve(s.id); return !!s; };
window.NM=z=>G.me[z].map(x=>cdata(x).n);
window.STK=()=>G.me.st.map(x=>x.cu ? x.cu.o : cdata(x).n);
window.ATK=async(...ids)=>{ G.turn.phase=3; G.turn.cs=null; G.me.atkC=0; G.me.atkNT=0; G.atkSel=new Set(ids); atkCommit(); await W(350); };
window.PM=(k,o)=>{ const c=mk(keyOf(k),o||{}); c.sick=false; (o ? G.opp : G.me).bf.push(c); return c; };
window.HD=k=>{ const c=mk(keyOf(k)); G.me.hand.push(c); return c; };
window.DRAIN=async()=>{ let n=0; while(G.me.st.length && n<25){ TOP(); await W(220); n++; } return n; };
window.PING=async n=>{ render(); dealDamage(oppId(), n||1, 'Test'); await W(200); };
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
        J = lambda js: p.evaluate("async () => { RESET(); " + js + " }")


        # ---- Iridescent Vinelasher, and "target opponent" with one opponent
        r = J("""PM('iridescent vinelasher'); PM('iridescent vinelasher'); const l=HD('mountain'); render(); playFromHand(l.id); await W(600); const a=[G.me.st.length, G.mode, G.me.arrows.filter(a=>a.b===oppId()).length]; await DRAIN(); return [...a, G.opp.life, G.me.life];""")
        check('Iridescent Vinelasher: two landfall triggers target Practice by themselves, 1 damage each', r == [2, None, 2, 18, 20], str(r))
        r = J("""PM('leyline of sanctity',{o:oppId()}); PM('iridescent vinelasher'); const l=HD('mountain'); render(); playFromHand(l.id); await W(600); return [G.mode&&G.mode.type, G.me.arrows.length];""")
        check('…but not at an opponent with hexproof (Leyline of Sanctity): the table asks, as before', r == ['arrow', 0], str(r))
        r = J("""const c=HD('iridescent vinelasher'); render(); castSpellNow(c.id,{}); await W(300); BTN('^Pay offspring'); await W(300); TOP(); await W(300); await DRAIN(); const l=HD('mountain'); render(); playFromHand(l.id); await W(500); await DRAIN(); return [G.me.bf.filter(isCreature).map(x=>[powerOf(x), toughNow(x,G.myId), !!x.tok]), G.opp.life];""")
        check('…offspring: a 1/1 token copy, and both see the next land', r == [[[1, 2, False], [1, 1, True]], 18], str(r))

        # ---- Scorch Spitter
        r = J("""const c=PM('scorch spitter'); render(); await ATK(c.id); const n=G.me.st.length; await DRAIN(); return [n, G.opp.life];""")
        check('Scorch Spitter: 1 damage to the player it attacks', r == [1, 19], str(r))
        r = J("""const pw=PM('wrenn and six',{o:oppId()}); pw.c=3; const c=PM('scorch spitter'); render(); G.turn.phase=3; attack(c.id,false,{noPick:true}); G.me.arrows.push({a:c.id,b:pw.id,atk:1}); await W(200); await DRAIN(); return [G.opp.life, pw.c];""")
        check('…or the planeswalker it attacks', r == [20, 2], str(r))

        # ---- Hired Claw
        r = J("""const c=PM('hired claw'); PM('hired claw'); render(); await ATK(c.id); const n=G.me.st.length, md=G.mode; await DRAIN(); return [n, md, G.opp.life];""")
        check('Hired Claw: one Lizard attacking triggers both Claws (the one at home too)', r == [2, None, 18], str(r))
        r = J("""PM('hired claw'); const c=PM('ragavan, nimble pilferer'); render(); await ATK(c.id); return [G.me.st.filter(x=>/Hired Claw/.test(x.cu.n)).length];""")
        check('…a Monkey attacking alone does not', r == [0], str(r))
        r = J("""const cl=PM('hired claw'), a=PM('scorch spitter'), b=PM('flamecache gecko'); render(); await ATK(a.id,b.id,cl.id); return [G.me.st.filter(x=>/Hired Claw/.test(x.cu.n)).length];""")
        check('…three Lizards attacking trigger it once', r == [1], str(r))
        r = J("""const c=PM('hired claw'); render(); const a=abilitiesOf(c)[0]; activate(c.id,a); await W(250); const m1=MODAL(), s1=G.me.st.length; closeModal(); await PING(); activate(c.id,a); await W(250); const m2=MODAL(); await DRAIN(); const c1=c.c; activate(c.id,a); await W(250); const m3=MODAL(), s3=G.me.st.length; closeModal();
            G.turn.n=5; activate(c.id,a); await W(250); const m4=MODAL(); closeModal(); await PING(); activate(c.id,a); await W(250); const m5=MODAL(); await DRAIN(); return [/No opponent has lost life/.test(m1), s1, m2, c1, /only once each turn/.test(m3), s3, /No opponent has lost life/.test(m4), m5, c.c];""")
        check("Hired Claw's ability: only after an opponent lost life, once each turn, and again next turn", r == [True, 0, '', 1, True, 0, True, '', 2], str(r))
        r = J("""const c=PM('hired claw'); render(); activate(c.id,abilitiesOf(c)[0]); await W(250); BTN('anyway'); await W(250); await DRAIN(); return [c.c, /anyway/.test(LOG(4))];""")
        check('…Activate anyway still works, and is logged', r == [1, True], str(r))

        # ---- Flamecache Gecko
        r = J("""const c=HD('flamecache gecko'); render(); castSpellNow(c.id,{}); TOP(); await W(300); return [G.me.st.length, G.me.mana.B, G.me.mana.R];""")
        check('Flamecache Gecko: no trigger when no opponent has lost life', r == [0, 0, 0], str(r))
        r = J("""const c=HD('flamecache gecko'); await PING(); castSpellNow(c.id,{}); TOP(); await W(300); const n=G.me.st.length; await DRAIN(); return [n, G.me.mana.B, G.me.mana.R];""")
        check('…adds {B}{R} when one has', r == [1, 1, 1], str(r))
        r = J("""const c=PM('flamecache gecko'); HD('forest'); render(); activate(c.id,abilitiesOf(c)[0]); await W(250); PICK('forest'); await W(250); await DRAIN(); return [NM('gy'), G.me.hand.length];""")
        check('…discards a card, draws a card', r == [['Forest'], 1], str(r))

        # ---- Gev, Scaled Scorch
        r = J("""PM('gev, scaled scorch'); const c=HD('hired claw'); render(); castSpellNow(c.id,{}); await W(500); const n=G.me.st.length, md=G.mode; TOP(); await W(300); const l=G.opp.life; TOP(); await W(300); return [n, md, l, c.c||0, powerOf(c)];""")
        check('Gev: a Lizard spell pings, so that Lizard enters with a +1/+1 counter', r == [2, None, 19, 1, 2], str(r))
        r = J("""PM('gev, scaled scorch'); const c=HD('ragavan, nimble pilferer'); render(); castSpellNow(c.id,{}); await W(400); const n=G.me.st.length; TOP(); await W(300); return [n, c.c||0];""")
        check('…a Monkey spell does not, and without life lost there is no counter', r == [1, 0], str(r))
        r = J("""PM('gev, scaled scorch'); const c=HD('ragavan, nimble pilferer'), g=HD('mox opal'); await PING(); castSpellNow(c.id,{}); TOP(); await W(300); castSpellNow(g.id,{}); TOP(); await W(300); return [c.c||0, g.c||0];""")
        check('…any creature gets the counter once an opponent has lost life; an artifact does not', r == [1, 0], str(r))
        r = J("""const c=HD('gev, scaled scorch'); await PING(); castSpellNow(c.id,{}); TOP(); await W(300); return [c.c||0, wardOf(c)];""")
        check('…not on Gev himself; ward is read', r == [0, 'Pay 2 life'], str(r))
        r = J("""PM('gev, scaled scorch'); const g=PM('ingris stingerquill'); await PING(); activate(g.id,abilitiesOf(g)[0]); await W(250); await DRAIN(); const t=G.me.bf.find(x=>x.tok); return [cdata(t).n, powerOf(t), toughNow(t,G.myId), hasKw(t,G.myId,'haste')];""")
        check('…tokens too: Cadet is a 3/3 with haste', r == ['Cadet', 3, 3, True], str(r))

        # ---- Master of Barbs
        r = J("""const a=PM('master of barbs'), c=PM('hired claw'); await PING(); const n=G.me.st.length; await DRAIN(); return [n, powerOf(a), powerOf(c), toughNow(c,G.myId)];""")
        check('Master of Barbs: noncombat damage gives your creatures +1/+0', r == [1, 3, 2, 2], str(r))
        r = J("""PM('master of barbs'); const b=HD('lightning bolt'); render(); castSpellNow(b.id,{}); G.mode=null; G.me.arrows.push({a:b.id,b:'p2'}); resolve(b.id); await W(400); return [G.opp.life, G.me.st.length];""")
        check('…Lightning Bolt to the face: one trigger, not three', r == [17, 1], str(r))
        r = J("""PM('master of barbs'); render(); send({t:'adj', life:-2}); await W(300); const a=G.me.st.length; dealDamage(G.myId,2,'Test'); await W(200); return [a, G.me.st.length];""")
        check('…not for life loss, nor for damage to you', r == [0, 0], str(r))
        r = J("""PM('master of barbs'); const c=PM('ragavan, nimble pilferer'); render(); await ATK(c.id); await DRAIN(); await combatStep(); await W(600); return [G.opp.life, G.me.st.filter(x=>/Barbs/.test(x.cu.n)).length];""")
        check('…nor for combat damage', r == [18, 0], str(r))
        r = J("""PM('master of barbs'); render(); onMsg({t:'ncd'}); await W(200); return [G.me.st.length];""")
        check("…and it sees damage the opponent's own cards deal them (message ncd)", r == [1], str(r))
        r = J("""window.SENT.length=0; const l=PM('shivan reef'); render(); const a=manaAbilities(l).find(x=>x.dmg); if(a) useAbility(l, a); dealDamage(G.myId,1,'Test'); await W(200); return [!!a, window.SENT.filter(x=>x.t==='ncd').length, G.me.life];""")
        check('…a painland and an effect that damage you tell the other table', r == [True, 2, 18], str(r))
        mg = json.load(open(os.path.join(ROOT, 'draft/cards/fra.json')))['cards']['massacre girl, most wanted']
        p.evaluate("d => { DB[keyOf(d.name)]=toDB(d); }", mg)
        r = J("""const c=PM('massacre girl, most wanted'); await PING(); await DRAIN(); return [c.c||0];""")
        check('Massacre Girl, Most Wanted: a +1/+1 counter from the same trigger', r == [1], str(r))

        # ---- Ingris Stingerquill, and everything at once
        r = J("""const g=PM('ingris stingerquill'), c=PM('hired claw'); render(); await ATK(g.id,c.id); const n=G.me.st.length; await DRAIN(); return [n, G.opp.life];""")
        check('Ingris: 1 damage per attacker, plus Hired Claw', r == [3, 17], str(r))
        r = J("""const g=PM('ingris stingerquill'), c=PM('hired claw'), s=PM('scorch spitter'), b=PM('master of barbs'); render(); await ATK(g.id,c.id,s.id,b.id); const k=await DRAIN(); return [G.opp.life, powerOf(g), powerOf(c), powerOf(s), powerOf(b), k, G.mode];""")
        check('Ingris, Claw, Spitter and Barbs attack: 6 pings, each +1/+0 for the team', r == [14, 7, 7, 7, 8, 12, None], str(r))

        # ---- Mount Doom
        r = J("""const g=PM('mount doom'); render(); const a=manaAbilities(g); useAbility(g,a[0]); g.tap=false; activate(g.id,abilitiesOf(g)[0]); await W(250); await DRAIN(); return [a.map(x=>[x.out,x.life]), G.me.life, G.opp.life];""")
        check('Mount Doom: {B} or {R} for 1 life; 1 damage', r == [[['B', 1], ['R', 1]], 19, 19], str(r))
        r = J("""const g=PM('mount doom'); render(); activate(g.id,abilitiesOf(g)[1]); await W(250); return [g.tap, G.me.st.length, NM('bf')];""")
        check('…its last ability needs a legendary artifact', r == [False, 0, ['Mount Doom']], str(r))
        r = J("""const g=PM('mount doom'), mx=PM('mox opal'), a=PM('hired claw'), b=PM('scorch spitter'), o1=PM('orcish bowmasters',{o:oppId()}), o2=PM('ragavan, nimble pilferer',{o:oppId()}); render(); activate(g.id,abilitiesOf(g)[1]); await W(250); PICK('mox'); await W(300); const z=[NM('gy').sort(), G.me.st.length]; TOP(); await W(300); PICK('hired'); await W(80); BTN('Keep these'); await W(500); return [...z, NM('bf'), G.opp.bf.length];""")
        check('…with one: Mount Doom and Mox Opal go, Hired Claw is kept, the rest are destroyed', r == [['Mount Doom', 'Mox Opal'], 1, ['Hired Claw'], 0], str(r))
        r = J("""const g=PM('mount doom'); PM('mox opal'); PM('hired claw'); PM('scorch spitter'); PM('flamecache gecko'); render(); activate(g.id,abilitiesOf(g)[1]); await W(250); PICK('mox'); await W(300); TOP(); await W(300); PICK('hired'); PICK('spitter'); PICK('gecko'); BTN('Keep these'); await W(400); const again=/choose up to two/i.test(MODAL()); PICK('hired'); PICK('gecko'); BTN('Keep these'); await W(400); return [again, NM('bf')];""")
        check('…three chosen is refused, two kept', r == [True, ['Hired Claw', 'Flamecache Gecko']], str(r))

        # ---- confirmed: Magebane Lizard, Hidetsugu Consumes All
        r = J("""PM('magebane lizard'); oppCast({t:'ocast', id:'zz1', nc:1, nnc:2, n:2, mv:1, smv:1, cols:['R']}); await W(300); await DRAIN(); return [G.opp.life, G.me.life];""")
        check('Magebane Lizard: the second noncreature spell costs its caster 2 life', r == [18, 20], str(r))
        r = J("""PM('hired claw'); PM('flamecache gecko'); PM('mountain'); PM('hired claw',{o:oppId()}); const c=HD('hidetsugu consumes all'); render(); castSpellNow(c.id,{}); TOP(); await W(300); await DRAIN(); return [NM('bf').map(x=>x.split(' //')[0]), G.opp.bf.length];""")
        check('Hidetsugu Consumes All: chapter I destroys mana value 1 or less on both sides', r == [['Flamecache Gecko', 'Mountain', 'Hidetsugu Consumes All'], 0], str(r))

        # ---- both decks load with every card known
        for nm, txt in DECKS.items():
            r = p.evaluate("""t => { const d=parseDeck(t), names=[...new Set([...d.main, ...d.side].map(e=>e[0]))]; return [names.length, names.filter(x=>!BAKED[x.toLowerCase()]), deckIssues(d).length, deckCount(d.main), deckCount(d.side)]; }""", txt)
            check(f'{nm}: every card built in and known, 60 and 15', r[0] >= 25 and r[1:] == [[], 0, 60, 15], str(r))

        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
fails = [n for n, ok in results if not ok]
print(f"\n{'ALL PASS' if not fails else 'SOME FAILED'} ({len(results)-len(fails)}/{len(results)})")
sys.exit(1 if fails else 0)
