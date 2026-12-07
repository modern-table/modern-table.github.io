"""v5.49: the weekly new cards of 2026-12-07 (Anthropological Mission, Coiling Oracle, Elixir of Immortality, Great Hall of the Biblioplex,
Illness in the Ranks, Oblivion Stone, Portent of Calamity, Return the Favor, Sapling Nursery, The Endstone, Treasure Vault) and the
likely-covered ones (Sakura-Tribe Scout, Skycoach Conductor // All Aboard, Takenuma, Talisman of Dominance, Vindictive Triumph).
Practice game, baked card data (real Oracle text from src/cards.json; the cards are listed at the end of src/extra.txt)."""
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
    results.append((name, bool(cond))); print(('PASS' if cond else 'FAIL'), name, extra)
RESET = """() => { S.autoPay=false; G.me.hand=[]; G.me.bf=[]; G.me.st=[]; G.me.gy=[]; G.me.ex=[]; G.me.arrows=[]; G.me.gtg=[]; G.me.mana=noMana(); G.me.life=20;
  G.opp.bf=[]; G.opp.st=[]; G.opp.ex=[]; G.opp.gy=[]; G.opp.arrows=[]; G.turn.n=3; G.turn.active=G.myId; G.turn.phase=2; G.mode=null; G.me.lp=null; G.me.lpx=null; closeModal(); render(); }"""
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={'width': 1500, 'height': 900})
        for h in ['**/cards.scryfall.io/**','**/svgs.scryfall.io/**','**/backs.scryfall.io/**','**/fonts.googleapis.com/**','**/fonts.gstatic.com/**','**/gc.zgo.at/**','**/*.metered.live/**']:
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
        p.evaluate("() => { G.me.kept=G.me.dealt=true; }"); p.evaluate(RESET)
        ev = lambda js, a=None: p.evaluate(js, a) if a is not None else p.evaluate(js)
        W = lambda ms=500: p.wait_for_timeout(ms)
        LOG = lambda n=4: p.evaluate("(n) => (G.log||[]).slice(-n).map(x=>x.text||'').join(' | ')", n)
        modal_text = lambda: p.evaluate("() => document.querySelector('#modal').hidden ? '' : document.querySelector('#modal').innerText.replace(/\\s+/g,' ')")
        def pick_card(rx):   # click the window's card whose name matches rx
            return p.evaluate("(rx) => { const el=[...document.querySelectorAll('#modal .card')].find(e=>{ const f=e.dataset.id && (find(e.dataset.id)||findAny(e.dataset.id)); return f && new RegExp(rx,'i').test(cname(f.c)); }); if(el) el.click(); return !!el; }", rx)
        def click_btn(rx, root='#modal'):
            return p.evaluate("([rx, root]) => { const b=[...document.querySelectorAll(root+' button')].find(b=>new RegExp(rx,'i').test(b.textContent)); if(b) b.click(); return b ? b.textContent : null; }", [rx, root])
        resolve_top = lambda: ev("() => { const s=G.me.st[G.me.st.length-1]; if(s) resolve(s.id); return !!s; }")
        stack = lambda: ev("() => G.me.st.map(x=>x.cu ? x.cu.o : cdata(x).n)")
        names = lambda z: ev(f"() => G.me.{z}.map(x=>cdata(x).n)")

        # ---- Anthropological Mission: quest counter, draw, then discard unless three or more quest counters
        ev(RESET)
        ev("""() => { const c=mk(keyOf('anthropological mission')); G.me.bf.push(c); window.__a=c; const b=mk(keyOf('lightning bolt')); G.me.hand.push(b, mk(keyOf('forest'))); G.me.lib.unshift(mk(keyOf('swamp'))); render(); castSpellNow(b.id,{}); }"""); W(400)
        check('Anthropological Mission: a noncreature spell puts its trigger on the stack', len(stack()) == 2, str(stack()))
        ev("() => { const s=G.me.st.find(x=>x.ab); resolve(s.id); }"); W(700)
        t = modal_text()
        check('…one quest counter, a card drawn, then it asks for a discard (1 of 3 counters)', ev("() => window.__a.c") == 1 and 'discard a card (1 of 3 quest counters)' in t, t[:120])
        pick_card('forest'); W(400)
        check('…the chosen card is discarded', names('hand') == ['Swamp'] and names('gy') == ['Forest'], f"{names('hand')} {names('gy')}")
        ev("() => { window.__a.c=2; G.me.st=[]; const b=mk(keyOf('lightning bolt')); G.me.hand.push(b); G.me.lib.unshift(mk(keyOf('forest'))); render(); castSpellNow(b.id,{}); }"); W(400)
        ev("() => { const s=G.me.st.find(x=>x.ab); resolve(s.id); }"); W(700)
        check('…at three quest counters it draws and keeps the card (no discard)', ev("() => window.__a.c") == 3 and modal_text() == '' and names('hand') == ['Swamp', 'Forest'], f"{names('hand')} {LOG(1)}")

        # ---- Coiling Oracle: a land onto the battlefield (untapped), anything else into the hand
        for top, want_bf, want_hand in [('forest', ['Coiling Oracle', 'Forest'], []), ('lightning bolt', ['Coiling Oracle'], ['Lightning Bolt'])]:
            ev(RESET)
            ev(f"""() => {{ const c=mk(keyOf('coiling oracle')); G.me.hand.push(c); G.me.lib.unshift(mk(keyOf('{top}'))); render(); castSpellNow(c.id,{{}}); resolve(c.id); }}"""); W(500)
            resolve_top(); W(600)
            untapped = ev("() => G.me.bf.every(x=>!x.tap)")
            check(f'Coiling Oracle reveals {top}: battlefield {want_bf}, hand {want_hand}', names('bf') == want_bf and names('hand') == want_hand and untapped, f"{names('bf')} {names('hand')}")

        # ---- Elixir of Immortality: 5 life, the artifact and the graveyard shuffled into the library
        ev(RESET)
        ev("""() => { const c=mk(keyOf('elixir of immortality')); G.me.bf.push(c); window.__e=c; G.me.gy.push(mk(keyOf('lightning bolt')), mk(keyOf('forest'))); G.me.mana.C=2; window.__n=G.me.lib.length; render(); activate(c.id, abilitiesOf(c)[0]); }"""); W(400)
        resolve_top(); W(600)
        r = ev("() => [G.me.life, G.me.gy.length, G.me.lib.length-window.__n, findAny(window.__e.id).z]")
        check('Elixir of Immortality: 25 life, graveyard empty, the Elixir and two cards into the library', r == [25, 0, 3, 'lib'], str(r))

        # ---- Great Hall of the Biblioplex
        ev(RESET)
        r = ev("""() => { const c=mk(keyOf('great hall of the biblioplex')); return manaAbilities(c).map(a=>a.out+(a.only?'*':'')+(a.life?'L':'')).join(' '); }""")
        check('Great Hall: {C}, and any color for 1 life restricted to instants and sorceries', r == 'C W*L U*L B*L R*L G*L', r)
        ev("""() => { const c=mk(keyOf('great hall of the biblioplex')); G.me.bf.push(c); window.__h=c; const b=mk(keyOf('lightning bolt')); G.me.hand.push(b); G.me.mana.R=1; render(); castSpellNow(b.id,{}); }"""); W(400)
        check("Great Hall: a land that isn't a creature doesn't trigger on an instant (its quoted ability isn't its own yet)", len(stack()) == 1, str(stack()))
        ev("() => { G.me.st=[]; G.me.mana.C=5; render(); activate(window.__h.id, abilitiesOf(window.__h)[0]); }"); W(400); resolve_top(); W(500)
        r = ev("() => [isCreature(window.__h), isLand(window.__h), cdata(window.__h).t, powerOf(window.__h), toughNow(window.__h), manaAbilities(window.__h).length]")
        check('…{5}: it becomes a 2/4 Wizard creature land, keeping its mana abilities', r == [True, True, 'Land Creature — Wizard', 2, 4, 6], str(r))
        ev("() => { G.turn.n=4; turnCleanup && 0; render(); }")
        check('…and stays one (not until end of turn)', ev("() => [isCreature(window.__h), window.__h.bc && window.__h.bc.till>1e8]") == [True, True])
        ev("() => { G.turn.n=3; G.me.st=[]; const b=mk(keyOf('lightning bolt')); G.me.hand.push(b); G.me.mana.R=1; render(); castSpellNow(b.id,{}); }"); W(400)
        check('…then an instant triggers its +1/+0', stack()[-1] == 'This creature gets +1/+0 until end of turn.', str(stack()))
        resolve_top(); W(400)
        check('…resolved: 3/4', ev("() => [powerOf(window.__h), toughNow(window.__h)]") == [3, 4])
        ev("() => { G.me.st=[]; G.me.mana.C=5; render(); activate(window.__h.id, abilitiesOf(window.__h)[0]); }"); W(400); resolve_top(); W(400)
        check("…activated again while it's a creature: nothing happens", 'already a creature' in LOG(1), LOG(1))

        # ---- Illness in the Ranks: every creature token gets -1/-1
        ev(RESET)
        ev("""() => { G.me.bf.push(mk(keyOf('illness in the ranks'))); const t=mk(null,{tok:true, o:oppId(), cu:{n:'Soldier', t:'Token Creature — Soldier', o:'', pt:'2/2'}}); G.opp.bf.push(t); window.__t=t; const t2=mk(null,{tok:true, cu:{n:'Spirit', t:'Token Creature — Spirit', o:'', pt:'1/1'}}); G.me.bf.push(t2); window.__t2=t2; const k=mk(keyOf('thought-knot seer')); G.me.bf.push(k); window.__k=k; render(); changed(); }"""); W(1200)
        r = ev("() => [powerOf(window.__t), toughNow(window.__t), findAny(window.__t2.id) ? findAny(window.__t2.id).z : 'gone', powerOf(window.__k), toughNow(window.__k)]")
        check("Illness in the Ranks: the opponent's 2/2 token is 1/1, my 1/1 token dies, a nontoken creature is unchanged", r == [1, 1, 'gone', 4, 4], str(r))

        # ---- Oblivion Stone: fate counters on either side, then the wipe
        ev(RESET)
        ev("""() => { const o=mk(keyOf('oblivion stone')); G.me.bf.push(o); window.__o=o; const a=mk(keyOf('thought-knot seer')), b=mk(keyOf('coiling oracle')); G.me.bf.push(a,b, mk(keyOf('forest'))); window.__ka=a; window.__kb=b;
            const x=mk(keyOf('thought-knot seer'),{o:oppId()}), y=mk(keyOf('ratchet bomb'),{o:oppId()}); G.opp.bf.push(x,y, mk(keyOf('swamp'),{o:oppId()})); window.__x=x; window.__y=y; G.me.mana.C=4; render(); activate(o.id, abilitiesOf(o)[0]); }"""); W(400)
        ev("() => { finishMode(window.__ka.id); }"); W(300); resolve_top(); W(400)
        ev("() => { window.__o.tap=false; G.me.mana.C=4; render(); activate(window.__o.id, abilitiesOf(window.__o)[0]); }"); W(400)
        ev("() => { finishMode(window.__x.id); }"); W(300); resolve_top(); W(500)
        check("Oblivion Stone {4}: a fate counter on my creature and on Practice's", ev("() => [window.__ka.fate, window.__x.fate]") == [1, 1])
        check('…shown on the card', ev("() => !!document.querySelector(`[data-id=\"${window.__ka.id}\"] .badge.fate`)"))
        ev("() => { window.__o.tap=false; G.me.mana.C=5; render(); activate(window.__o.id, abilitiesOf(window.__o)[1]); }"); W(400); resolve_top(); W(900)
        r = ev("() => [G.me.bf.map(x=>cdata(x).n), G.opp.bf.map(x=>cdata(x).n), G.me.bf.concat(G.opp.bf).some(x=>x.fate)]")
        check('…{5}, sacrifice: the nonland permanents without fate are destroyed on both sides, lands stay, fate counters come off', r == [['Thought-Knot Seer', 'Forest'], ['Thought-Knot Seer', 'Swamp'], False], str(r))

        # ---- Portent of Calamity: one card per type to exile, the rest to the graveyard, a free spell with four, the others to the hand
        ev(RESET)
        ev("""() => { const c=mk(keyOf('portent of calamity')); G.me.hand.push(c); window.__p=c; G.me.lib.unshift(...['lightning bolt','forest','thought-knot seer','ratchet bomb','anthropological mission'].map(n=>mk(keyOf(n)))); G.me.mana.U=1; G.me.mana.C=5; render(); castSpellNow(c.id,{x:5}); resolve(c.id); }"""); W(800)
        t = modal_text()
        check('Portent of Calamity: the top five in the card-type boxes, to exile', 'top 5 of your library' in t and 'exile one card of that type' in t, t[:160])
        def place(nm, slot):
            ev("""([nm, slot]) => { const a=[...document.querySelectorAll('#axBox .axpile [data-ax]')].find(e=>{ const f=findAny(e.dataset.ax); return f && new RegExp(nm,'i').test(cdata(f.c).n); }); a.click(); document.querySelector(`#axBox [data-slot="${slot}"]`).click(); }""", [nm, slot]); W(150)
        place('lightning', 'Instant'); place('forest', 'Land'); place('thought', 'Creature'); place('ratchet', 'Artifact')
        click_btn('^Exile 4'); W(700)
        t = modal_text()
        check('…four exiled: it offers the spells among them (not the land) to cast free', 'Cast a spell from among them without paying its mana cost' in t and 'Forest' not in t, t[:200])
        pick_card('lightning'); W(800)
        r = [names('hand'), names('gy'), names('ex'), stack(), ev("() => G.mode && G.mode.type")]
        check('…Bolt is cast free (asking for its target), the other exiled cards go to the hand, the rest to the graveyard', r == [['Forest', 'Thought-Knot Seer', 'Ratchet Bomb'], ['Portent of Calamity', 'Anthropological Mission'], [], ['Lightning Bolt'], 'arrow'], str(r))
        ev(RESET)
        ev("""() => { const c=mk(keyOf('portent of calamity')); G.me.hand.push(c); G.me.lib.unshift(...['lightning bolt','forest','swamp'].map(n=>mk(keyOf(n)))); render(); castSpellNow(c.id,{x:3}); resolve(c.id); }"""); W(800)
        place('lightning', 'Instant'); place('forest', 'Land'); click_btn('^Exile 2'); W(700)
        r = [names('hand'), names('gy'), modal_text()]
        check('…two exiled: no free spell, both go to the hand', r == [['Lightning Bolt', 'Forest'], ['Portent of Calamity', 'Swamp'], ''], str(r))

        # ---- Return the Favor (spree)
        ev(RESET)
        ev("""() => { const b=mk(keyOf('lightning bolt')); b.ts=Date.now()-5000; G.me.st.push(b); G.me.arrows.push({a:b.id, b:oppId()}); window.__b=b;
            const r=mk(keyOf('return the favor'),{md:[1], ts:Date.now()}); G.me.st.push(r); G.me.arrows.push({a:r.id, b:b.id, s:0}); render(); resolve(r.id); }"""); W(700)
        r = ev("() => G.me.arrows.filter(a=>a.a!==window.__b.id).map(a=>[cdata(find(a.a).c).n, a.b===oppId()])")
        check('Return the Favor, copy: my Lightning Bolt is copied with the same target', stack() == ['Lightning Bolt', 'Lightning Bolt'] and r == [['Lightning Bolt', True]], f'{stack()} {r}')
        ev(RESET)
        ev("""() => { const b=mk(keyOf('lightning bolt'),{o:oppId()}); b.ts=Date.now()-5000; G.opp.st.push(b); G.opp.arrows.push({a:b.id, b:G.myId}); window.__b=b;
            const r=mk(keyOf('return the favor'),{md:[1], ts:Date.now()}); G.me.st.push(r); G.me.arrows.push({a:r.id, b:b.id, s:0}); render(); resolve(r.id); }"""); W(700)
        r = ev("() => [G.me.st.map(x=>cdata(x).n+':'+x.o), G.me.arrows.map(a=>a.b===G.myId)]")
        check("…copy of Practice's Bolt aimed at me: the copy is mine, with the same target to redirect", r == [['Lightning Bolt:'+ev('() => G.myId')], [True]], str(r))
        ev(RESET)
        ev("""() => { const x=mk(keyOf('thought-knot seer'),{o:oppId()}); G.opp.bf.push(x); window.__x=x; const b=mk(keyOf('lightning bolt')); b.ts=Date.now()-5000; G.me.st.push(b); G.me.arrows.push({a:b.id, b:oppId()}); window.__b=b;
            const r=mk(keyOf('return the favor'),{md:[2], ts:Date.now()}); G.me.st.push(r); G.me.arrows.push({a:r.id, b:b.id, s:0}); render(); resolve(r.id); }"""); W(700)
        t = modal_text()
        check('…change the target: the legal new targets are offered (a creature, me), not the current one', 'choose a new target for Lightning Bolt' in t and 'Thought-Knot Seer' in t and 'Leave it' in t and 'Practice' not in t.split('Leave it')[1], t[:200])
        pick_card('thought'); W(500)
        check('…my Bolt now targets the creature', ev("() => G.me.arrows.filter(a=>a.a===window.__b.id).map(a=>a.b===window.__x.id)") == [True], LOG(1))
        ev(RESET)
        ev("""() => { const b=mk(keyOf('lightning bolt'),{o:oppId()}); b.ts=Date.now()-5000; G.opp.st.push(b); G.opp.arrows.push({a:b.id, b:G.myId}); window.__b=b;
            const r=mk(keyOf('return the favor'),{md:[2], ts:Date.now()}); G.me.st.push(r); G.me.arrows.push({a:r.id, b:b.id, s:0}); render(); resolve(r.id); }"""); W(700)
        click_btn('^Practice$'); W(600)
        check("…Practice's Bolt aimed at me is turned back on Practice", ev("() => G.opp.arrows.filter(a=>a.a===window.__b.id).map(a=>a.b===oppId())") == [True], LOG(1))

        # ---- Sapling Nursery
        ev(RESET)
        ev("""() => { const s=mk(keyOf('sapling nursery')); G.me.bf.push(s); window.__s=s; G.me.bf.push(mk(keyOf('swamp'))); const l=mk(keyOf('forest')); G.me.hand.push(l); render(); playFromHand(l.id); }"""); W(500)
        resolve_top(); W(500)
        r = ev("() => { const t=G.me.bf.find(x=>x.tok); return t ? [cdata(t).n, cdata(t).pt, kwOn(t,'reach')] : null; }")
        check('Sapling Nursery: landfall makes a 3/4 Treefolk with reach', r == ['Treefolk', '3/4', True], str(r))
        ev("() => { G.me.st=[]; G.me.mana.G=1; G.me.mana.C=1; render(); activate(window.__s.id, abilitiesOf(window.__s)[0]); }"); W(400)
        check('…{1}{G}, exile it: the enchantment is exiled as the cost', ev("() => findAny(window.__s.id).z") == 'ex')
        resolve_top(); W(500)
        r = ev("() => G.me.bf.map(x=>cdata(x).n+':'+indestr(x))")
        check('…Treefolk and Forests gain indestructible, the Swamp does not', r == ['Swamp:false', 'Forest:true', 'Treefolk:true'], str(r))

        # ---- The Endstone
        ev(RESET)
        ev("""() => { G.me.bf.push(mk(keyOf('the endstone'))); const l=mk(keyOf('forest')); G.me.hand.push(l); render(); playFromHand(l.id); }"""); W(500)
        check('The Endstone: playing a land triggers it (draw a card)', stack() == ['Draw a card.'], str(stack()))
        ev("""() => { G.me.st=[]; const l=mk(keyOf('swamp')); G.me.bf.push(l); render(); landEnters(l.id); }"""); W(400)
        check('…a land put onto the battlefield (not played) does not', stack() == [], str(stack()))
        ev("""() => { const b=mk(keyOf('lightning bolt')); G.me.hand.push(b); render(); castSpellNow(b.id,{}); }"""); W(400)
        check('…casting a spell triggers it', stack() == ['Lightning Bolt', 'Draw a card.'], str(stack()))
        ev("() => { G.me.st=[]; G.me.life=27; render(); phaseTrigs('end', true); }"); W(400); resolve_top(); W(400)
        check('…at my end step my life total becomes 10 (half of 20)', ev("() => G.me.life") == 10, LOG(1))

        # ---- Treasure Vault: {X}{X}
        ev(RESET)
        ev("""() => { S.autoPay=true; const c=mk(keyOf('treasure vault')); G.me.bf.push(c); window.__v=c; G.me.mana.C=4; render(); activate(c.id, abilitiesOf(c)[0]); }"""); W(400)
        ev("() => { const i=document.querySelector('#modal input'); i.value='2'; i.dispatchEvent(new Event('input')); }"); click_btn('^OK'); W(700)
        r = ev("() => [G.me.mana.C, findAny(window.__v.id).z]")
        check('Treasure Vault: X = 2 costs {4}, paid from the pool, the land sacrificed', r == [0, 'gy'], str(r))
        resolve_top(); W(500)
        check('…two Treasure tokens', names('bf') == ['Treasure', 'Treasure'], str(names('bf')))

        # ---- likely covered: Sakura-Tribe Scout, Talisman of Dominance, Takenuma, All Aboard, Vindictive Triumph
        ev(RESET)
        ev("""() => { const c=mk(keyOf('sakura-tribe scout')); c.sick=false; G.me.bf.push(c); G.me.hand.push(mk(keyOf('forest')), mk(keyOf('lightning bolt'))); render(); activate(c.id, abilitiesOf(c)[0]); }"""); W(400)
        resolve_top(); W(600); pick_card('forest'); W(500)
        check('Sakura-Tribe Scout: {T} puts a land from the hand onto the battlefield', names('bf') == ['Sakura-Tribe Scout', 'Forest'] and names('hand') == ['Lightning Bolt'], f"{names('bf')} {modal_text()[:80]}")
        r = ev("() => manaAbilities(mk(keyOf('talisman of dominance'))).map(a=>a.out+(a.dmg||'')).join(' ')")
        check('Talisman of Dominance: {C}, or {U}/{B} with 1 damage', r == 'C U1 B1', r)
        ev(RESET)
        ev("""() => { G.me.bf.push(mk(keyOf('sakura-tribe scout'))); const t=mk(keyOf('takenuma, abandoned mire')); G.me.hand.push(t); window.__tk=t; G.me.lib.unshift(mk(keyOf('thought-knot seer')), mk(keyOf('forest')), mk(keyOf('swamp'))); G.me.mana.B=1; G.me.mana.C=3; render(); }""")
        ch = ev("() => handAbils(window.__tk).map(a=>a.cost||a.c||JSON.stringify(a)).join(' / ')")
        ev("() => { channel(window.__tk.id, 0); }"); W(400); resolve_top(); W(800)
        t = modal_text(); pick_card('thought'); W(500)
        check('Takenuma: channel mills three, then returns a creature card to the hand', names('hand') == ['Thought-Knot Seer'] and 'Takenuma, Abandoned Mire' in names('gy') and 'Forest' in names('gy'), f"{ch} | {t[:100]} | {names('hand')} {names('gy')}")
        r = ev("""() => { const sky=mk(keyOf('skycoach conductor')); G.me.bf.push(sky); const k=mk(keyOf('thought-knot seer')); G.me.bf.push(k); const x=mk(keyOf('thought-knot seer'),{o:oppId()}); G.opp.bf.push(x);
            const cp=mk(keyOf('skycoach conductor'),{flip:true, tok:true}); G.me.st.push(cp); const sp=tgtSpec(cp); return [sp && sp.phrase, tgtCheck(sp, sky.id).ok, tgtCheck(sp, k.id).ok, tgtCheck(sp, x.id).ok]; }""")
        check('All Aboard: targets a non-Pilot creature I control (not Skycoach itself, not the opponent\'s)', r[1:] == [False, True, False], str(r))
        ev(RESET)
        ev("""() => { const x=mk(keyOf('coiling oracle'),{o:oppId()}); G.opp.bf.push(x); window.__x=x; const v=mk(keyOf('vindictive triumph')); G.me.st.push(v); G.me.arrows.push({a:v.id, b:x.id}); render(); resolve(v.id); }"""); W(900)
        r = ev("() => { const f=findAny(window.__x.id); const c=G.me.bf.find(y=>/Coiling/.test(cdata(y).n)); return [!!c, c && !!c.tap]; }")
        check('Vindictive Triumph: a mana value 2 creature comes back tapped under my control', r == [True, True], f'{r} {LOG(3)}')

        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
fails = [n for n, ok in results if not ok]
print(f"\n{'ALL PASS' if not fails else 'SOME FAILED'} ({len(results)-len(fails)}/{len(results)})")
sys.exit(1 if fails else 0)
