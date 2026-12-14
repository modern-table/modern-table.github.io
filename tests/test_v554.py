"""v5.54: the weekly new cards of 2026-12-14 (Anticausal Vestige, Aven Interrupter, Callous Sell-Sword // Burn Together, Captain Marvel,
Chancellor of the Annex, Chancellor of the Tangle, Gemstone Mine, Helga, Keruga, Leyline of Sanctity, Molten Rain, Providence, Serum Powder,
Spoils of the Vault, Temur Battle Rage, Thud, Whispers of Emrakul), the likely-covered ones (the Pathways, Copperline Gorge, Zagoth Triome,
Gingerbread Cabin, Cosmogoyf, Superior Spider-Man, Fire // Ice, Shard Volley, Tune the Narrative) and two fixes found on the way
("target opponent discards a card at random" made that player draw first; a double-faced land tapped for both faces' colors).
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
def check(name, cond, extra=''):
    results.append((name, bool(cond))); print(('PASS' if cond else 'FAIL'), name, extra if not cond else '')
HELP = r"""
window.W=ms=>new Promise(r=>setTimeout(r,ms||400));
window.RESET=()=>{ S.autoPay=false; G.me.hand=[]; G.me.bf=[]; G.me.st=[]; G.me.gy=[]; G.me.ex=[]; G.me.arrows=[]; G.me.gtg=[]; G.me.mana=noMana(); G.me.life=20; G.me.ctr.energy=0;
  G.opp.bf=[]; G.opp.st=[]; G.opp.ex=[]; G.opp.gy=[]; G.opp.arrows=[]; G.opp.life=20; G.turn={active:G.myId, phase:2, n:3}; G.mode=null; G.me.lp=null; G.me.lpx=null; delete G.me.pgRv; delete G.me.myDied;
  for(let i=0;i<20;i++) G.me.lib.push(mk(keyOf('forest'))); while(G.opp.hand.length<7) G.opp.hand.push(mk(keyOf('lightning bolt'),{o:oppId()})); closeModal(); render(); };
window.LOG=n=>(G.log||[]).slice(-(n||6)).map(x=>x.text||'').join(' | ');
window.MODAL=()=>document.querySelector('#modal').hidden ? '' : document.querySelector('#modal').innerText.replace(/\s+/g,' ');
window.BTN=rx=>{ const b=[...document.querySelectorAll('#modal button')].find(b=>new RegExp(rx,'i').test(b.textContent)); if(b) b.click(); return b ? b.textContent : null; };
window.PICK=rx=>{ const el=[...document.querySelectorAll('#modal .card')].find(e=>{ const f=e.dataset.id && (find(e.dataset.id)||findAny(e.dataset.id)); return f && new RegExp(rx,'i').test(cname(f.c)); }); if(el) el.click(); return !!el; };
window.TOP=()=>{ const s=G.me.st[G.me.st.length-1]; if(s) resolve(s.id); return !!s; };
window.NM=z=>G.me[z].map(x=>cdata(x).n);
window.STK=()=>G.me.st.map(x=>x.cu ? x.cu.o : cdata(x).n);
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

        # ---- Whispers of Emrakul (and the 'rdisc' fix: no card drawn first)
        r = J("""const c=mk(keyOf('whispers of emrakul')); G.me.hand.push(c); render(); castSpellNow(c.id,{}); G.me.arrows.push({a:c.id,b:'p2'}); const h0=G.opp.hand.length, l0=G.opp.lib.length; resolve(c.id); await W(800); return [h0-G.opp.hand.length, l0-G.opp.lib.length, LOG(3)];""")
        check('Whispers of Emrakul: Practice discards one card at random and draws nothing', r[0] == 1 and r[1] == 0, str(r))
        r = J("""for(const k of ['lightning bolt','ragavan, nimble pilferer','steam vents','urza\\'s saga']) G.me.gy.push(mk(keyOf(k)));
            const c=mk(keyOf('whispers of emrakul')); G.me.hand.push(c); render(); castSpellNow(c.id,{}); G.me.arrows.push({a:c.id,b:'p2'}); const h0=G.opp.hand.length; resolve(c.id); await W(1000); return [h0-G.opp.hand.length, LOG(2)];""")
        check('…with delirium (four card types, the spell itself not counted) it discards two', r[0] == 2, str(r))
        r = J("""for(const k of ['lightning bolt','ragavan, nimble pilferer','steam vents']) G.me.gy.push(mk(keyOf(k)));
            const c=mk(keyOf('whispers of emrakul')); G.me.hand.push(c); render(); castSpellNow(c.id,{}); G.me.arrows.push({a:c.id,b:'p2'}); const h0=G.opp.hand.length; resolve(c.id); await W(800); return [h0-G.opp.hand.length, LOG(1)];""")
        check('…three card types plus Whispers itself is not delirium: one card', r[0] == 1 and 'no delirium' in r[1], str(r))

        # ---- Temur Battle Rage
        r = J("""const cr=mk(keyOf('ragavan, nimble pilferer')); G.me.bf.push(cr); const c=mk(keyOf('temur battle rage')); G.me.hand.push(c); render(); castSpellNow(c.id,{}); G.me.arrows.push({a:c.id,b:cr.id}); resolve(c.id); await W(500); return grantedKw(cr, G.myId).map(x=>x.k);""")
        check('Temur Battle Rage: double strike, no trample without a power 4 creature', r == ['double strike'], str(r))
        r = J("""const cr=mk(keyOf('ragavan, nimble pilferer')); G.me.bf.push(cr, mk(keyOf('primeval titan'))); const c=mk(keyOf('temur battle rage')); G.me.hand.push(c); render(); castSpellNow(c.id,{}); G.me.arrows.push({a:c.id,b:cr.id}); resolve(c.id); await W(500); return grantedKw(cr, G.myId).map(x=>x.k);""")
        check('…ferocious: trample too with Primeval Titan out', sorted(r) == ['double strike', 'trample'], str(r))

        # ---- Molten Rain
        for land, life in [('steam vents', 18), ('mountain', 20)]:
            r = J(f"""const t=mk(keyOf('{land}'),{{o:oppId()}}); G.opp.bf.push(t); const c=mk(keyOf('molten rain')); G.me.hand.push(c); render(); castSpellNow(c.id,{{}}); G.me.arrows.push({{a:c.id,b:t.id}}); resolve(c.id); await W(500); return [G.opp.life, G.opp.bf.length, G.me.life];""")
            check(f'Molten Rain on {land}: destroyed, Practice at {life}', r == [life, 0, 20], str(r))

        # ---- Thud
        r = J("""const cr=mk(keyOf('primeval titan')); G.me.bf.push(cr); const c=mk(keyOf('thud')); G.me.hand.push(c); render(); castSpellNow(c.id,{}); await W(500); PICK('titan'); await W(400); G.me.arrows.push({a:c.id,b:'p2'}); resolve(c.id); await W(500); return [G.opp.life, NM('gy')];""")
        check('Thud: sacrifices Primeval Titan and deals 6 damage', r[0] == 14 and 'Primeval Titan' in r[1], str(r))

        # ---- Providence (the spell) and Spoils of the Vault
        r = J("""const c=mk(keyOf('providence')); G.me.hand.push(c); G.me.life=7; render(); castSpellNow(c.id,{}); resolve(c.id); await W(400); return G.me.life;""")
        check('Providence: life total becomes 26', r == 26, str(r))
        r = J("""G.me.lib=[mk(keyOf('forest')), mk(keyOf('lightning bolt')), mk(keyOf('thud')), mk(keyOf('mountain'))]; const c=mk(keyOf('spoils of the vault')); G.me.hand.push(c); render(); castSpellNow(c.id,{}); resolve(c.id); await W(500);
            const has=!!document.querySelector('#cnList option[value="Thud"]'); document.querySelector('#cnIn').value='thud'; BTN('^Choose$'); await W(500); return [has, NM('hand'), NM('ex'), G.me.life, NM('lib')];""")
        check('Spoils of the Vault: names Thud (offered from my deck), Thud to hand, two cards exiled, 2 life lost', r == [True, ['Thud'], ['Forest', 'Lightning Bolt'], 18, ['Mountain']], str(r))
        r = J("""G.me.lib=[mk(keyOf('forest')), mk(keyOf('mountain'))]; const c=mk(keyOf('spoils of the vault')); G.me.hand.push(c); render(); castSpellNow(c.id,{}); resolve(c.id); await W(500); document.querySelector('#cnIn').value='Emrakul, the Aeons Torn'; BTN('^Choose$'); await W(500); return [NM('hand').length, G.me.ex.length, G.me.lib.length, G.me.life];""")
        check('…a name not in the library: the whole library exiled, 1 life each', r == [0, 2, 0, 18], str(r))

        # ---- Keruga
        r = J("""G.me.bf.push(mk(keyOf('primeval titan')), mk(keyOf('primeval titan')), mk(keyOf('steam vents')), mk(keyOf('ragavan, nimble pilferer'))); const k=mk(keyOf('keruga, the macrosage')); G.me.hand.push(k); render(); castSpellNow(k.id,{}); resolve(k.id); await W(400); const h=G.me.hand.length; TOP(); await W(500); return G.me.hand.length-h;""")
        check('Keruga: draws one card for each other permanent with mana value 3 or more (2)', r == 2, str(r))

        # ---- Helga, Skittish Seer
        r = J("""const hg=mk(keyOf('helga, skittish seer')); G.me.bf.push(hg); const m1=manaAbilities(hg).map(a=>a.out); const ti=mk(keyOf('primeval titan')); G.me.hand.push(ti); render(); castSpellNow(ti.id,{}); await W(300); const st=STK();
            const h=G.me.hand.length; TOP(); await W(500); const rg=mk(keyOf('ragavan, nimble pilferer')); G.me.hand.push(rg); render(); castSpellNow(rg.id,{}); await W(300);
            return [m1, st, G.me.hand.length-h, G.me.life, hg.c, manaAbilities(hg).map(a=>a.out), G.me.st.length];""")
        check('Helga: taps for X = her power of one color (1)', r[0] == ['W', 'U', 'B', 'R', 'G'], str(r[0]))
        check('…Primeval Titan cast: her trigger, split into three sentences', len(r[1]) == 2 and 'Draw a card. You gain 1 life. Put a +1/+1 counter on this creature.' in r[1], str(r[1]))
        check('…it draws a card, gains 1 life and puts a counter on her; she now taps for two', r[2] == 1 and r[3] == 21 and r[4] == 1 and r[5] == ['WW', 'UU', 'BB', 'RR', 'GG'], str(r[2:6]))
        check('…Ragavan (mana value 1) doesn\'t trigger her (the stack: Primeval Titan, Ragavan)', r[6] == 2, str(r[6]))
        r = J("""const only='to cast creature spells with mana value 4 or greater or creature spells with {X} in their mana costs'; return ['primeval titan','ragavan, nimble pilferer','lightning bolt','walking ballista'].map(k=>{ const c=mk(keyOf(k)); return specAllows({k:'G', only}, {card:c, id:c.id, spell:true}); });""")
        check('…her mana: Primeval Titan and Walking Ballista yes, Ragavan and Lightning Bolt no', r == [True, False, False, True], str(r))

        # ---- Gemstone Mine
        r = J("""const c=mk(keyOf('gemstone mine')); G.me.hand.push(c); render(); playFromHand(c.id); await W(400); const n0=c.c; for(let i=0;i<2;i++){ c.tap=false; useAbility(c, manaAbilities(c)[0]); } const z2=findAny(c.id).z; c.tap=false; useAbility(c, manaAbilities(c)[0]); await W(200); return [n0, z2, findAny(c.id).z, G.me.mana.W];""")
        check('Gemstone Mine: three mining counters, sacrificed once the last one is removed (3 mana made)', r == [3, 'bf', 'gy', 3], str(r))

        # ---- Anticausal Vestige
        r = J("""G.me.bf.push(mk(keyOf('forest')), mk(keyOf('forest')), mk(keyOf('forest'))); const av=mk(keyOf('anticausal vestige')); G.me.bf.push(av); G.me.hand.push(mk(keyOf('ragavan, nimble pilferer')), mk(keyOf('primeval titan')), mk(keyOf('lightning bolt'))); render();
            move(av.id,'gy'); await W(400); const st=STK(); const h=G.me.hand.length; TOP(); await W(600); const offered=[...document.querySelectorAll('#modal .card')].map(e=>cname(findAny(e.dataset.id).c)); PICK('ragavan'); await W(500);
            const rg=G.me.bf.find(x=>/Ragavan/.test(cdata(x).n)); return [st.length, offered.some(n=>/Titan/.test(n)), offered.some(n=>/Bolt/.test(n)), offered.some(n=>/Ragavan/.test(n)), !!rg, rg && rg.tap, G.me.hand.length-h];""")
        check('Anticausal Vestige: leaves → trigger on the stack', r[0] == 1, str(r))
        check('…offers Ragavan (mana value ≤ 3 lands), not Primeval Titan or Lightning Bolt', r[3] and not r[1] and not r[2], str(r))
        check('…Ragavan enters tapped; a card was drawn', r[4] and r[5] and r[6] == 0, str(r))

        # ---- Aven Interrupter
        r = J("""const b=mk(keyOf('lightning bolt')); G.me.hand.push(b); render(); castSpellNow(b.id,{}); G.me.arrows.push({a:b.id,b:'p2'}); const av=mk(keyOf('aven interrupter')); G.me.hand.push(av); render(); castSpellNow(av.id,{}); resolve(av.id); await W(400);
            const tr=G.me.st[G.me.st.length-1], arm=!!(G.mode && G.mode.from===tr.id), sp=tgtSpec(tr), ok=tgtCheck(sp, b.id).ok; G.mode=null; G.me.arrows.push({a:tr.id,b:b.id}); resolve(tr.id); await W(400); render(); const pb=document.querySelector('.playbox.plot');
            return [arm, ok, NM('ex'), (G.me.ex.find(x=>x.id===b.id)||{}).plot===G.turn.n, !!pb && /PLOTTED/.test(pb.innerText), G.me.st.length];""")
        check('Aven Interrupter: its trigger asks for a target spell', r[0] and r[1], str(r))
        check('…my Lightning Bolt is exiled and plotted (the PLOTTED box shows)', r[2] == ['Lightning Bolt'] and r[3] and r[4] and r[5] == 0, str(r))
        r = J("""const ob=mk(keyOf('lightning bolt'),{o:oppId()}); G.opp.st.push(ob); const av=mk(keyOf('aven interrupter')); G.me.hand.push(av); render(); castSpellNow(av.id,{}); resolve(av.id); await W(300); const tr=G.me.st[G.me.st.length-1]; G.mode=null; G.me.arrows.push({a:tr.id,b:ob.id}); SENT.length=0; resolve(tr.id); await W(300); return SENT.filter(m=>m.t==='plotex').map(m=>m.id===ob.id);""")
        check('…the opponent\'s spell: a plotex message for it', r == [True], str(r))
        r = J("""const mb=mk(keyOf('lightning bolt')); G.me.st.push(mb); G.me.arrows.push({a:mb.id,b:'p2'}); onMsg({t:'plotex', id:mb.id, by:'Aven Interrupter', who:'Friend'}); await W(200); return [NM('ex'), (G.me.ex[0]||{}).plot===G.turn.n, G.me.st.length, G.me.arrows.length];""")
        check('…a plotex from a friend: my spell is exiled and plotted, its arrow gone', r == [['Lightning Bolt'], True, 0, 0], str(r))
        r = J("""G.me.bf.push(mk(keyOf('aven interrupter'))); const e=mk(keyOf('lightning bolt'),{o:oppId()}); G.opp.ex.push(e); const h=mk(keyOf('lightning bolt'),{o:oppId()}); G.opp.hand=[h]; const g=mk(keyOf('lightning bolt'),{o:oppId()}); G.opp.gy.push(g); const mg=mk(keyOf('lightning bolt')); G.me.gy.push(mg);
            return [spellMods(e, oppId()).map(x=>x.n+(x.more?'+':'-')), spellMods(h, oppId()).length, spellMods(g, oppId()).length, spellMods(mg, G.myId).length];""")
        check('…opponents\' spells from exile or a graveyard cost {2} more; from the hand, or mine, not', r == [['2+'], 0, 1, 0], str(r))

        # ---- Callous Sell-Sword // Burn Together
        r = J("""const r1=mk(keyOf('ragavan, nimble pilferer')), r2=mk(keyOf('ragavan, nimble pilferer')); G.me.bf.push(r1, r2); const o1=mk(keyOf('ragavan, nimble pilferer'),{o:oppId()}); G.opp.bf.push(o1); render(); move(r1.id,'gy'); move(r2.id,'gy'); onMsg({t:'cdied', n:'Ragavan', id:o1.id}); await W(200);
            const cs=mk(keyOf('callous sell-sword')); G.me.hand.push(cs); render(); castSpellNow(cs.id,{}); resolve(cs.id); await W(400); return [cs.c, powerOf(cs)];""")
        check('Callous Sell-Sword: two of my creatures died this turn (not the opponent\'s): two counters, 4 power', r == [2, 4], str(r))
        r = J("""G.turn.n=4; const cs=mk(keyOf('callous sell-sword')); G.me.hand.push(cs); render(); castSpellNow(cs.id,{}); resolve(cs.id); await W(400); return [cs.c||0];""")
        check('…none died this turn: no counters', r == [0], str(r))
        r = J("""const ti=mk(keyOf('primeval titan')); G.me.bf.push(ti); const cs=mk(keyOf('callous sell-sword')); G.me.hand.push(cs); G.me.mana.R=1; render(); castAdventure(cs.id); await W(300); G.me.arrows.push({a:cs.id,b:ti.id,s:0},{a:cs.id,b:'p2',s:1}); G.mode=null; resolve(cs.id); await W(500); return [G.opp.life, NM('gy'), NM('ex')];""")
        check('Burn Together: Primeval Titan deals 6 to the opponent, is sacrificed; the card goes on an adventure', r == [14, ['Primeval Titan'], ['Callous Sell-Sword // Burn Together']], str(r))
        r = J("""const ti=mk(keyOf('primeval titan')); G.me.bf.push(ti); const o=mk(keyOf('ragavan, nimble pilferer'),{o:oppId()}); G.opp.bf.push(o); const cs=mk(keyOf('callous sell-sword')); G.me.hand.push(cs); G.me.mana.R=1; render(); castAdventure(cs.id); await W(300); G.me.arrows.push({a:cs.id,b:ti.id,s:0},{a:cs.id,b:o.id,s:1}); G.mode=null; resolve(cs.id); await W(600); return [G.opp.bf.length, G.opp.gy.length, NM('gy')];""")
        check('…at a creature: it dies, Titan is sacrificed', r == [0, 1, ['Primeval Titan']], str(r))

        # ---- Captain Marvel
        r = J("""const cm=mk(keyOf("captain marvel, earth's protector")); G.me.hand.push(cm); render(); castSpellNow(cm.id,{}); resolve(cm.id); await W(300); const a0=abilitiesOf(cm).map(a=>a.cost);
            G.me.mana.C=2; activate(cm.id, abilitiesOf(cm)[0]); await W(300); TOP(); await W(300); const after=[cm.c, cm.kw, powerOf(cm)];
            activate(cm.id, abilitiesOf(cm)[0]); await W(300); const again=MODAL(); closeModal(); G.turn.n=4; return [a0, after, /only once/.test(again), abilitiesOf(cm).map(a=>a.cost)];""")
        check('Captain Marvel: power-up costs {2} the turn she entered', r[0] == ['{2}'], str(r))
        check('…+1/+1 counter and an indestructible counter (6/5)', r[1] == [1, ['indestructible'], 6], str(r))
        check('…only once (asks before a second one); {5}{W}{W} on a later turn', r[2] and r[3] == ['{5}{W}{W}'], str(r))

        # ---- Leyline of Sanctity
        r = J("""G.opp.bf.push(mk(keyOf('leyline of sanctity'),{o:oppId()})); const b=mk(keyOf('lightning bolt')); G.me.hand.push(b); render(); castSpellNow(b.id,{}); await W(200); const sp=tgtSpec(find(b.id).c); const a=[tgtCheck(sp,'p2').ok, tgtCheck(sp,'p1').ok];
            G.opp.bf=[]; G.me.bf.push(mk(keyOf('leyline of sanctity'))); return [...a, tgtCheck(sp,'p2').ok, tgtCheck(sp,'p1').ok];""")
        check('Leyline of Sanctity: my Bolt can\'t target Practice with its Leyline; my own Leyline doesn\'t stop me', r == [False, True, True, True], str(r))

        # ---- Serum Powder
        r = J("""G.turn={active:G.myId, phase:2, n:1}; G.me.kept=false; G.me.dealt=true; G.me.mull=1; G.me.hand=[mk(keyOf('serum powder')), mk(keyOf('lightning bolt')), mk(keyOf('forest'))]; const ex0=G.me.ex.length; render(); await W(200);
            const pb=document.querySelector('#banner [data-first="powder"]'); if(pb) pb.click(); await W(300); render(); const after=!!document.querySelector('#banner [data-first="powder"]'); G.me.kept=true;
            return [!!pb, G.me.hand.length, G.me.ex.length-ex0, G.me.mull, NM('ex').includes('Serum Powder')];""")
        check('Serum Powder: a button in the mulligan banner; the hand is exiled and three new cards drawn, mulligans unchanged', r == [True, 3, 3, 1, True], str(r))

        # ---- the opening-hand reveals
        r = J("""G.turn={active:null, phase:2, n:0}; const ct=mk(keyOf('chancellor of the tangle')), pv=mk(keyOf('providence')), ca=mk(keyOf('chancellor of the annex')); G.me.hand.push(ct, pv, ca); render();
            pregameModal(); await W(300); for(const b of [...document.querySelectorAll('[data-pg="rv"]')]) b.click(); await W(200); closeModal();
            takeFirst(G.myId); await W(300); const st=STK(); TOP(); await W(300); TOP(); await W(300); return [st, G.me.life, G.me.mana.G, (G.me.pgRv||[]).map(e=>e.k+(e.used?'*':''))];""")
        check('Reveals: Providence and Chancellor of the Tangle trigger as turn 1 begins (I go first)', len(r[0]) == 2 and 'Your life total becomes 26.' in r[0] and 'Add {G}.' in r[0], str(r))
        check('…life 26, {G} in the pool; the Annex waits for the opponent\'s first spell', r[1] == 26 and r[2] == 1 and r[3] == ['tangle*', 'prov*', 'annex'], str(r))
        r = J("""G.turn={active:null, phase:2, n:0}; const ca=mk(keyOf('chancellor of the annex')); G.me.hand.push(ca); pgReveal(ca); takeFirst(G.myId); await W(200);
            const ob=mk(keyOf('lightning bolt'),{o:oppId()}); G.opp.st.push(ob); oppCast({id:ob.id, smv:1, mv:1, cols:['R'], nc:true}); await W(200); const st=STK(); SENT.length=0; TOP(); await W(300); const c1=SENT.filter(m=>m.t==='counter').map(m=>[m.id===ob.id, m.pay]);
            const ob2=mk(keyOf('lightning bolt'),{o:oppId()}); G.opp.st.push(ob2); oppCast({id:ob2.id, smv:1, mv:1, cols:['R'], nc:true}); await W(200); return [st, c1, G.me.st.length];""")
        check('Chancellor of the Annex revealed: the opponent\'s first spell is countered unless they pay {1}', r[0] == ['Counter that spell unless that player pays {1}.'] and r[1] == [[True, 1]], str(r))
        check('…only their first spell', r[2] == 0, str(r))
        r = J("""const ca=mk(keyOf('chancellor of the annex')); G.me.bf.push(ca); const ob=mk(keyOf('lightning bolt'),{o:oppId()}); G.opp.st.push(ob); oppCast({id:ob.id, smv:1, mv:1, cols:['R'], nc:true}); await W(200); const st=STK(); SENT.length=0; TOP(); await W(300); return [st, SENT.filter(m=>m.t==='counter').map(m=>m.pay)];""")
        check('Chancellor of the Annex on the battlefield: every opponent spell, pay {1} or it is countered', r == [['Counter that spell unless that player pays {1}.'], [1]], str(r))
        r = J("""G.turn={active:null, phase:2, n:0}; const ct=mk(keyOf('chancellor of the tangle')); G.me.hand.push(ct); pgReveal(ct); takeFirst(oppId()); await W(200); const n1=G.me.st.length;
            G.turn={active:G.myId, phase:2, n:2}; delete G.me.m1T; main1Trigs(); const st=STK(); delete G.me.m1T; G.turn.n=4; main1Trigs(); return [n1, st, G.me.st.length];""")
        check('Chancellor of the Tangle when going second: nothing on turn 1, {G} at my first main phase, only once', r == [0, ['Add {G}.'], 1], str(r))
        r = J("""G.turn={active:null, phase:2, n:0}; const pv=mk(keyOf('providence')); G.me.hand.push(pv); pgReveal(pv); turnCleanup({active:null, phase:2, n:0}, {active:oppId(), phase:0, n:1}); return STK();""")
        check('Providence when the opponent goes first: the trigger comes as their turn 1 begins', r == ['Your life total becomes 26.'], str(r))
        r = p.evaluate("() => PER_GAME_KEYS.includes('pgRv') && PER_GAME_KEYS.includes('myDied')")
        check('the reveals and my died-this-turn count are cleared at a new game', r)

        # ---- likely covered (and the double-faced land fix)
        r = J("""const out=[]; for(const k of ['blightstep pathway','darkbore pathway']){ const a=mk(keyOf(k)); G.me.hand.push(a); render(); playBack(a.id,'bf'); await W(200); const b=mk(keyOf(k)); G.me.bf.push(b); out.push([manaAbilities(a).map(x=>x.out), manaAbilities(b).map(x=>x.out)]); } return out;""")
        check('Blightstep and Darkbore Pathway: the front taps for {B}, the back for {R} / {G} (not both)', r == [[['R'], ['B']], [['G'], ['B']]], str(r))
        r = J("""const out=[]; for(const n of [2,3]){ G.me.bf=[]; for(let i=0;i<n;i++) G.me.bf.push(mk(keyOf('forest'))); const c=mk(keyOf('copperline gorge')); G.me.hand.push(c); G.me.lp=null; render(); playFromHand(c.id); await W(300); out.push([c.tap, manaAbilities(c).map(a=>a.out)]); } return out;""")
        check('Copperline Gorge: untapped with two other lands, tapped with three; {R} or {G}', r == [[False, ['R', 'G']], [True, ['R', 'G']]], str(r))
        r = J("""const c=mk(keyOf('zagoth triome')); G.me.hand.push(c); render(); playFromHand(c.id); await W(400); closeModal(); return [findAny(c.id).z, c.tap, manaAbilities(c).map(a=>a.out), (cyclingOf ? cyclingOf(c) : null)];""")
        check('Zagoth Triome: enters tapped, {B}, {G} or {U}', r[:3] == ['bf', True, ['B', 'G', 'U']], str(r))
        r = J("""G.me.bf.push(mk(keyOf('forest')), mk(keyOf('forest')), mk(keyOf('forest'))); const c=mk(keyOf('gingerbread cabin')); G.me.hand.push(c); render(); playFromHand(c.id); await W(400); TOP(); await W(400); const a=[c.tap, NM('bf').includes('Food')];
            G.me.bf=[mk(keyOf('forest')), mk(keyOf('forest'))]; G.me.st=[]; G.me.lp=null; const d=mk(keyOf('gingerbread cabin')); G.me.hand.push(d); render(); playFromHand(d.id); await W(400); return [...a, d.tap, G.me.st.length];""")
        check('Gingerbread Cabin: untapped with three other Forests (and a Food), tapped with two', r == [False, True, True, 0], str(r))
        r = J("""const c=mk(keyOf('cosmogoyf')); G.me.bf.push(c); G.me.ex.push(mk(keyOf('forest')), mk(keyOf('lightning bolt'))); G.opp.ex.push(mk(keyOf('forest'),{o:oppId()})); render(); return [powerOf(c), toughNow(c, G.myId)];""")
        check('Cosmogoyf: 2/3 with two cards of mine in exile', r == [2, 3], str(r))
        r = J("""G.opp.gy.push(mk(keyOf('primeval titan'),{o:oppId()})); const c=mk(keyOf('superior spider-man')); G.me.hand.push(c); render(); castSpellNow(c.id,{}); resolve(c.id); await W(600); PICK('titan'); await W(600); return [cname(c).includes('Superior Spider-Man'), powerOf(c), /Spider Human Hero/.test(faceType(c)), G.opp.gy.length, G.opp.ex.length];""")
        check('Superior Spider-Man: a copy of Primeval Titan named Superior Spider-Man, 4/4, the card exiled', r == [True, 4, True, 0, 1], str(r))
        r = J("""const r1=mk(keyOf('ragavan, nimble pilferer'),{o:oppId()}); G.opp.bf.push(r1); const c=mk(keyOf('fire // ice')); G.me.hand.push(c); render(); castSpellNow(c.id,{half:0}); await W(300); G.me.arrows.push({a:c.id,b:r1.id},{a:c.id,b:'p2'}); G.mode=null; resolve(c.id); await W(600);
            const i=document.querySelector('#modal input'); if(i){ i.value=1; i.dispatchEvent(new Event('input',{bubbles:true})); } BTN('^OK$'); await W(500); return [G.opp.life, G.opp.bf.length];""")
        check('Fire: 1 to Ragavan, 1 to Practice', r == [19, 0], str(r))
        r = J("""const t=mk(keyOf('steam vents'),{o:oppId()}); G.opp.bf.push(t); const c=mk(keyOf('fire // ice')); G.me.hand.push(c); render(); castSpellNow(c.id,{half:1}); await W(300); G.me.arrows.push({a:c.id,b:t.id}); G.mode=null; const h=G.me.hand.length; resolve(c.id); await W(500); return [t.tap, G.me.hand.length-h];""")
        check('Ice: taps the land and draws a card', r == [True, 1], str(r))
        r = J("""G.me.bf.push(mk(keyOf('forest'))); const c=mk(keyOf('shard volley')); G.me.hand.push(c); render(); castSpellNow(c.id,{}); await W(400); PICK('forest'); await W(400); G.me.arrows.push({a:c.id,b:'p2'}); resolve(c.id); await W(400); return [G.opp.life, NM('gy')];""")
        check('Shard Volley: sacrifices a land, 3 damage', r == [17, ['Forest', 'Shard Volley']], str(r))
        r = J("""const c=mk(keyOf('tune the narrative')); G.me.hand.push(c); render(); castSpellNow(c.id,{}); const h=G.me.hand.length; resolve(c.id); await W(400); return [G.me.ctr.energy, G.me.hand.length-h];""")
        check('Tune the Narrative: a card and two energy (not four)', r == [2, 1], str(r))

        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
fails = [n for n, ok in results if not ok]
print(f"\n{'ALL PASS' if not fails else 'SOME FAILED'} ({len(results)-len(fails)}/{len(results)})")
sys.exit(1 if fails else 0)
