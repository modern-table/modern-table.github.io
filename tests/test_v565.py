"""v5.65: the weekly new cards of 2026-12-28 (Emergency Eject, Endbringer, Graveyard Trespasser with day and night, Huskburster Swarm, Marwyn,
Sephiroth, The Meathook Massacre, The Wandering Minstrel, Winternight Stories) and Kroxa (likely covered). Practice game, baked card data
(real Oracle text from src/cards.json; the cards are listed at the end of src/extra.txt)."""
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
  G.opp.bf=[]; G.opp.st=[]; G.opp.ex=[]; G.opp.gy=[]; G.opp.arrows=[]; G.opp.life=20; G.turn={active:G.myId, phase:2, n:3}; G.mode=null; G.me.lp=null; G.me.lpx=null; delete G.me.pgRv; delete G.me.myDied; delete G.me.ncdT; delete G.me.peL; G.oppLost=null; G.oppLastLife=20; G.me.atkC=0; G.me.atkNT=0; G.atkSel=null; G.tqLast=null; G.me.ph=[]; G.me.cast={n:0,is:0}; delete G.me.dayn; delete G.opp.dayn; delete G.me.myT; delete G.me.emb; G.opp.turns=false; G.revN=0;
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
        p.evaluate("""() => { DB[keyOf('ornithopter')]=toDB({name:'Ornithopter', type_line:'Artifact Creature — Thopter', oracle_text:'Flying', mana_cost:'{0}', power:'0', toughness:'2', colors:[], layout:'normal', id:'orn-test', image_uris:{normal:''}}); }""")   # not in the baked data
        check('Practice has a deck (needed for the "each player" checks)', p.evaluate("() => !!(G.opp && G.opp.deckSpec)"))
        J = lambda js: p.evaluate("async () => { RESET(); " + js + " }")

        # ---- Emergency Eject and the Lander token
        r = J("""const o=PM('ornithopter',{o:oppId()}); const s=HD('emergency eject'); render(); castSpellNow(s.id,{}); G.mode=null; G.me.arrows=[{a:s.id,b:o.id}]; resolve(s.id); await W(500); return [G.opp.gy.length, ONM('bf'), NM('bf')];""")
        check('Emergency Eject destroys their permanent and they get the Lander', r == [1, ['Lander'], []], str(r))
        r = J("""const o=PM('ornithopter'); const s=HD('emergency eject'); render(); castSpellNow(s.id,{}); G.mode=null; G.me.arrows=[{a:s.id,b:o.id}]; resolve(s.id); await W(500); const l=G.me.bf[0]; if(!l) return ['none']; G.me.mana.R=2; render(); const ab=abilitiesOf(l); activate(l.id, ab[0]); await W(400); const st=STK(); if(!st.length) return ['no ability', ab, MODAL(), LOG()]; await DRAIN(); await W(300); PICK('forest'); await W(200); BTN('^Put onto'); await W(500); return [NM('bf'), G.me.bf[0]&&G.me.bf[0].tap, G.me.mana.R];""")
        check('my own permanent: I get the Lander, and it fetches a basic tapped for {2}', r == [['Forest'], True, 0], str(r))

        # ---- Endbringer
        r = J("""const c=PM('endbringer'); c.tap=true; const o=PM('ornithopter'); o.tap=true; G.opp.turns=true; dummyTurnStart(4); await W(300); return [c.tap, o.tap];""")
        check("Endbringer untaps in the opponent's untap step, others don't", r == [False, True], str(r))
        r = J("""const c=PM('endbringer'); c.tap=true; c.stun=1; G.opp.turns=true; dummyTurnStart(4); await W(300); return [c.tap, c.stun];""")
        check('a stun counter comes off instead', r == [True, 0], str(r))
        r = J("""const c=PM('endbringer'); const o=PM('ornithopter',{o:oppId()}); render(); const a=abilitiesOf(c); activate(c.id, a[0]); await W(300); G.mode=null; G.me.arrows=[{a:G.me.st[0].id,b:oppId()}]; await DRAIN(); const L=G.opp.life; c.tap=false; S.autoPay=true; G.me.mana=noMana(); G.me.mana.R=2; render(); activate(c.id, a[2]); await W(300); const red=!!PAY || G.me.st.length===0; closeModal(); if(PAY) document.querySelector('#payPanel [data-pay="cancel"], #payPanel .ghost')?.click(); await W(200); G.me.st=[]; c.tap=false; G.me.mana=noMana(); G.me.mana.C=2; const h=G.me.hand.length; render(); activate(c.id, a[2]); await W(400); await DRAIN(); return [a.length, L, red, G.me.hand.length-h, G.me.mana.C];""")
        check('Endbringer: 1 damage; {C}{C} refuses red mana and draws with colorless', r == [3, 19, True, 1, 0], str(r))

        # ---- Graveyard Trespasser
        r = J("""const g=mk(keyOf('ornithopter'),{o:oppId()}); G.opp.gy.push(g); const c=mk(keyOf('graveyard trespasser')); G.me.st.push(c); render(); resolve(c.id); await W(400); const t=G.me.st[0]; if(!t) return ['no trigger',LOG()]; G.mode=null; addGyTarget(t.id, g.id, oppId()); TOP(); await W(500); return [G.opp.gy.length, G.opp.ex.length, G.opp.life, G.me.life, dayNow()];""")
        check("Trespasser: exiles a creature card from their graveyard, drains 1; it becomes day", r == [0, 1, 19, 21, 'day'], str(r))
        r = J("""const g=mk(keyOf('lightning bolt'),{o:oppId()}); G.opp.gy.push(g); const c=PM('graveyard trespasser'); render(); await ATK(c.id); const t=G.me.st[0]; if(!t) return ['no trigger',LOG()]; G.mode=null; addGyTarget(t.id, g.id, oppId()); TOP(); await W(500); return [G.opp.ex.length, G.opp.life, G.me.life];""")
        check('attacking and exiling a noncreature card drains nothing', r == [1, 20, 20], str(r))
        r = J("""const c=PM('graveyard trespasser'); changed(); await W(100); G.me.cast={n:0,is:0}; G.turn={active:G.myId, phase:0, n:4}; startMyTurn(); await W(300); const a=[dayNow(), cname(c).includes('Glutton'), powerOf(c), document.querySelector('.tld').textContent]; G.me.cast={n:1,is:0}; G.turn={active:G.myId, phase:0, n:5}; startMyTurn(); await W(200); a.push(dayNow()); G.me.cast={n:2,is:0}; G.turn={active:G.myId, phase:0, n:6}; startMyTurn(); await W(200); a.push(dayNow(), powerOf(c)); G.me.cast={n:1,is:0}; G.turn={active:G.myId, phase:0, n:7}; startMyTurn(); await W(200); a.push(dayNow()); return a;""")
        check('no spells: night (Glutton 4/4); one spell keeps it; two make it day; one spell keeps it day', r == ['night', True, 4, '☾ Night', 'night', 'day', 3, 'day'], str(r))
        r = J("""const c=PM('graveyard trespasser'); changed(); G.me.cast={n:1,is:0}; G.opp.turns=true; dummyTurnStart(4); await W(200); const a=[dayNow()]; G.turn={active:G.myId, phase:0, n:5}; startMyTurn(); await W(200); a.push(dayNow()); return a;""")
        check("with Practice's turns: my turn with a spell keeps the day, its own empty turn makes it night", r == ['day', 'night'], str(r))
        r = J("""G.me.dayn={v:'night',s:3}; const g=[mk(keyOf('ornithopter'),{o:oppId()}), mk(keyOf('ornithopter'),{o:oppId()})]; G.opp.gy.push(...g); const c=mk(keyOf('graveyard trespasser')); G.me.st.push(c); render(); resolve(c.id); await W(400); const t=G.me.st[0], fl=!!c.flip; if(!t) return ['no trigger',LOG()];
          const more=[gyMore(t.id)]; G.mode=null; openTargetGy(t.id, oppId()); await W(150); PICK('Ornithopter'); await W(200); more.push(gyMore(t.id), !!G.mode); openTargetGy(t.id, oppId()); await W(150); const k=[...document.querySelectorAll('#modal .card[data-id]')].find(e=>e.dataset.id===g[1].id); if(k) k.click(); await W(200); more.push(gyMore(t.id), !!G.mode); TOP(); await W(500); return [fl, more, G.opp.ex.length, G.opp.life, G.me.life];""")
        check('entering at night it is Glutton: two targets, one after another, and drains 2', r == [True, [2, 1, True, 0, False], 2, 18, 22], str(r))
        r = J("""const c=PM('graveyard trespasser'); changed(); await W(100); handFlip(c); changed(); await W(100); const a=[dayNow(), !!c.flip]; turnMenu(); await W(100); const it=[...document.querySelectorAll('#ctx button')].find(b=>/Make it day/.test(b.textContent)); if(it) it.click(); await W(200); a.push(!!it, dayNow(), !!c.flip); newGame(true); a.push(dayNow()); return a;""")
        check('by hand: turning it over makes it night, the turn menu makes it day; a new game has neither', r == ['night', True, True, 'day', False, None], str(r))
        p.evaluate("() => { G.me.kept=G.me.dealt=true; }")
        r = J("""const o=PM('graveyard trespasser',{o:oppId()}); const b=HD('lightning bolt'), x=HD('forest'); render(); castSpellNow(b.id,{}); G.mode=null; G.me.arrows=[{a:b.id,b:o.id}]; render(); await W(500); const t=MODAL(); BTN('^Discard a card'); await W(300); PICK('forest'); await W(100); BTN('^Discard'); await W(400); return [/discard a card/i.test(t), NM('hand'), NM('gy'), G.me.st.length];""")
        check('ward: discarding a card saves my spell', r == [True, [], ['Forest'], 1], str(r))
        r = J("""const o=PM('graveyard trespasser',{o:oppId()}); const b=HD('lightning bolt'); render(); castSpellNow(b.id,{}); G.mode=null; G.me.arrows=[{a:b.id,b:o.id}]; render(); await W(500); return [MODAL(), NM('gy'), G.me.st.length];""")
        check('ward: with an empty hand the spell is countered', r == ['', ['Lightning Bolt'], 0], str(r))

        # ---- Huskburster Swarm
        r = J("""const s=HD('huskburster swarm'); G.me.gy.push(mk(keyOf('ornithopter')), mk(keyOf('lightning bolt'))); G.me.ex.push(mk(keyOf('ornithopter')), mk(keyOf('ornithopter')), mk(keyOf('forest'))); render(); return countPhrase('creature card you own in exile and in your graveyard', G.myId, s.id);""")
        check('Huskburster Swarm counts creature cards in exile and graveyard', r == 3, str(r))

        # ---- Marwyn
        r = J("""const w=PM('marwyn, the preserver',{o:oppId()}), l=PM('forest',{o:oppId()}), k=PM('ornithopter',{o:oppId()}), mine=PM('forest'); const s=HD('molten rain'); render(); castSpellNow(s.id,{}); const sp=tgtSpec(find(s.id).c,0); const a=[tgtCheck(sp,l.id).ok, tgtCheck(sp,mine.id).ok]; G.opp.bf=G.opp.bf.filter(x=>x!==w); a.push(tgtCheck(sp,l.id).ok); return a;""")
        check("Marwyn: I can't target their lands, mine are fine, and it ends when she leaves", r == [False, True, True], str(r))
        r = J("""const c=PM('marwyn, the preserver'); const f=mk(keyOf('forest')); G.me.gy.push(f); G.me.mana.G=2; render(); activate(c.id, abilitiesOf(c)[0]); await W(400); if(MODAL()){ PICK('forest'); await W(150); BTN('Target|Forest'); await W(200); } const t=G.me.st[0]; if(t && !(G.me.gtg||[]).length) addGyTarget(t.id, f.id, G.myId); G.mode=null; await DRAIN(); return [NM('hand'), G.me.gy.length];""")
        check('Marwyn: {2} returns a land card to my hand', r == [['Forest'], 0], str(r))

        # ---- Sephiroth
        r = J("""const c=PM('sephiroth, fabled soldier'), o=PM('ornithopter'); render(); await ATK(c.id); TOP(); await W(400); PICK('ornithopter'); await W(200); BTN('Sacrifice|Choose|OK|Ornithopter'); await W(400); const h=G.me.hand.length; await W(300); G.mode=null; await DRAIN(); return [NM('gy'), h, G.opp.life, G.me.life];""")
        check('Sephiroth attacks: sacrifice another creature, draw, and its death drains 1', r == [['Ornithopter'], 1, 19, 21], str(r))
        r = J("""const c=PM('sephiroth, fabled soldier'); const os=[0,1,2,3].map(()=>PM('ornithopter')); render(); for(const o of os) move(o.id,'gy',{silent:true}); changed(); await W(500); await DRAIN(); await W(300); const a=[!!c.flip, (G.me.emb||[]).map(e=>e.o), G.opp.life, G.me.life]; const x=PM('ornithopter',{o:oppId()}); send({t:'hit', id:x.id, kind:'destroy', by:'test'}); await W(500); if(G.opp.bf.length){ asDummy(()=>move(x.id,'gy',{silent:true})); for(const q of DUMQ.splice(0)) onMsg(q); changed(); await W(300); } a.push(G.me.st.length); await DRAIN(); a.push(G.opp.life, G.me.life); return a;""")
        check('the fourth resolution transforms him with the emblem, and the emblem drains on any death', r == [True, ['Whenever a creature dies, target opponent loses 1 life and you gain 1 life.'], 16, 24, 1, 15, 25], str(r))
        r = J("""const c=PM('sephiroth, fabled soldier'); c.flip=true; PM('ornithopter'); PM('ornithopter'); PM('ornithopter'); render(); await ATK(c.id); TOP(); await W(400); const g=[...document.querySelectorAll('#modal .card[data-id]')]; g[0].click(); g[1].click(); await W(100); const n=g.length; BTN('Sacrifice'); await W(500); return [n, G.me.hand.length, G.me.gy.length, G.me.bf.length, powerOf(c)];""")
        check('One-Winged Angel attacks: sacrifice any number of others, draw that many', r == [3, 2, 2, 2, 5], str(r))

        # ---- The Meathook Massacre
        r = J("""const a=PM('ornithopter'), b=PM('endbringer',{o:oppId()}), d=PM('ornithopter',{o:oppId()}); const s=HD('the meathook massacre'); G.me.mana.B=4; render(); castSpellNow(s.id,{x:2}); await W(200); resolve(s.id); await W(400); const n=G.me.st.length, ab=G.me.st[0]&&G.me.st[0].ab.x; TOP(); await W(1200); const k=STK().sort(); await DRAIN(); return [n, ab, powerAny(findAny(b.id)), NM('bf'), ONM('bf'), k, G.opp.life, G.me.life];""")
        check('Meathook with X=2: -2/-2 for everyone, then one drain and one gain', r == [1, 2, 3, ['The Meathook Massacre'], ['Endbringer'], ['Each opponent loses 1 life.', 'You gain 1 life.'], 19, 21], str(r))

        # ---- The Wandering Minstrel
        TOWN = "const T=n=>{ for(let i=0;i<n;i++) G.me.bf.push(mk(null,{cu:{n:'Town '+i,t:'Land — Town',o:'{T}: Add {C}.'}})); };"
        r = J(TOWN + """const c=PM('the wandering minstrel'); T(5); render(); setTurn({...G.turn, phase:3}); await W(300); const n=G.me.st.length; await DRAIN(); await W(200); const t=G.me.bf.find(x=>x.tok); return [n, t&&cdata(t).pt, t&&cdata(t).n, t&&cardColors(t).length];""")
        check("Minstrel's Ballad with five Towns: a 2/2 Elemental of all colors", r == [1, '2/2', 'Elemental', 5], str(r))
        r = J(TOWN + """PM('the wandering minstrel'); T(4); render(); setTurn({...G.turn, phase:3}); await W(300); return [G.me.st.length, LOG(3).includes('check')];""")
        check('with four Towns nothing triggers', r == [0, False], str(r))
        r = J(TOWN + """const c=PM('the wandering minstrel'), o=PM('ornithopter'); T(3); for(const k of 'WUBRG') G.me.mana[k]=1; G.me.mana.C=3; render(); activate(c.id, abilitiesOf(c)[0]); await W(300); await DRAIN(); const l=HD('zagoth triome'); render(); playFromHand(l.id); await W(400); return [powerOf(o), powerOf(c), !!l.tap];""")
        check('its pump counts Towns for other creatures, and my lands enter untapped', r == [3, 1, False], str(r))

        # ---- Winternight Stories
        WS = "G.me.lib=[mk(keyOf('ornithopter')), ...G.me.lib]; const s=HD('winternight stories'); render(); castSpellNow(s.id,{}); resolve(s.id); await W(500); const DIS=()=>[...document.querySelectorAll('#modal footer button')].find(b=>/^Discard/.test(b.textContent)).disabled;"
        r = J(WS + """const t=MODAL(), d0=DIS(); PICK('forest'); await W(80); const d1=DIS(); PICK('forest'); await W(50); PICK('ornithopter'); await W(80); const d2=DIS(); BTN('^Discard'); await W(300); return [/creature card, or two cards/.test(t), d0, d1, d2, NM('hand'), NM('gy').sort(), MODAL()];""")
        check('Winternight Stories: one land is not enough, one creature card is', r == [True, True, True, False, ['Forest', 'Forest'], ['Ornithopter', 'Winternight Stories'], ''], str(r))
        r = J(WS + """const g=[...document.querySelectorAll('#modal .card[data-id]')].filter(e=>cname(find(e.dataset.id).c).includes('Forest')); g[0].click(); g[1].click(); await W(80); const d=DIS(); BTN('^Discard'); await W(300); return [d, NM('hand'), MODAL()];""")
        check('or two other cards', r == [False, ['Ornithopter'], ''], str(r))
        r = J("""const s=mk(keyOf('winternight stories')); G.me.gy.push(s); return harmonizeOf(s);""")
        check('Harmonize is offered from the graveyard', '{4}{U}' in str(r), str(r))

        # ---- Kroxa (likely covered)
        r = J("""const c=mk(keyOf("kroxa, titan of death's hunger")); G.me.st.push(c); G.opp.hand=[0,1].map(()=>mk(keyOf('lightning bolt'),{o:oppId()})); render(); const h=G.opp.hand.length; resolve(c.id); await W(400); const n=G.me.st.length; for(let i=0;i<6;i++){ if(G.me.st.length) TOP(); await W(500); if(MODAL()){ const k=document.querySelector('#modal .card[data-id]'); if(k) k.click(); await W(100); BTN('^Discard'); await W(300); } } await W(600); return [n, NM('gy').length, h-G.opp.hand.length, G.opp.life];""")
        check('Kroxa: sacrificed when it did not escape; the opponent discards a nonland card, no life lost', r == [2, 1, 1, 20], str(r))

        r = p.evaluate("""() => ["Emergency Eject","Endbringer","Graveyard Trespasser","Huskburster Swarm","Kroxa, Titan of Death's Hunger","Marwyn, the Preserver","Sephiroth, Fabled SOLDIER","The Meathook Massacre","The Wandering Minstrel","Winternight Stories"].filter(n=>!BAKED[keyOf(n)] && !learnedK(keyOf(n)))""")
        check("all 10 of this week's cards are built in", r == [], str(r))

        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
fails = [n for n, ok in results if not ok]
print(f"\n{'ALL PASS' if not fails else 'SOME FAILED'} ({len(results)-len(fails)}/{len(results)})")
sys.exit(1 if fails else 0)
