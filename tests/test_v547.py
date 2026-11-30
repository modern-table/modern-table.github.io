"""v5.47: the weekly new cards of 2026-11-30 (Ashaya, Captain Kathryn Janeway, Castle Locthwain, Deep Space 9, Dredger's Insight,
Insidious Fungus, Khan, Mole Man's Moloid, Nexus of Becoming, Realm of Koh's Spirit, Shape Anew, Shatter Assumptions, Splinter Twin,
Springheart Nantuko, Thundertrap Trainer, U.S.S. Voyager), Spacecraft charge counters (Extinguisher Battleship), and a few of the
likely-covered cards (Ratchet Bomb, Test of Courage, World Breaker). Practice game, baked card data (real Oracle text from src/cards.json)."""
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
        ev = lambda js: p.evaluate(js)
        W = lambda ms=500: p.wait_for_timeout(ms)
        LOG = lambda n=4: p.evaluate("(n) => [...document.querySelectorAll('#log .le, #log div')].slice(-n).map(e=>e.textContent).join(' | ')", n)
        modal_text = lambda: p.evaluate("() => document.querySelector('#modal').hidden ? '' : document.querySelector('#modal').innerText.replace(/\\s+/g,' ')")
        def pick_card(rx):   # click the window's card whose name matches rx
            return p.evaluate("(rx) => { const el=[...document.querySelectorAll('#modal .card')].find(e=>{ const f=e.dataset.id && (find(e.dataset.id)||findAny(e.dataset.id)); return f && new RegExp(rx,'i').test(cname(f.c)); }); if(el) el.click(); return !!el; }", rx)
        def click_btn(rx, root='#modal'):
            return p.evaluate("([rx, root]) => { const b=[...document.querySelectorAll(root+' button')].find(b=>new RegExp(rx,'i').test(b.textContent)); if(b) b.click(); return b ? b.textContent : null; }", [rx, root])
        resolve_top = lambda: ev("() => { const s=G.me.st[G.me.st.length-1]; if(s) resolve(s.id); return !!s; }")
        stack = lambda: ev("() => G.me.st.map(x=>x.cu ? x.cu.o : cname(x))")

        # ---- Castle Locthwain: draw, then lose life equal to the cards in hand
        ev("""() => { const c=mk(keyOf('castle locthwain')); G.me.bf.push(c); for(let i=0;i<3;i++) G.me.hand.push(mk(keyOf('lightning bolt'))); G.me.mana.B=2; G.me.mana.C=1; render(); activate(c.id, abilitiesOf(c).find(a=>/Draw a card/.test(a.eff))); }""")
        W(400); resolve_top(); W(600)
        r = ev("() => [G.me.hand.length, G.me.life]")
        check('Castle Locthwain: draws a card, then loses 4 life for the 4 cards in hand', r == [4, 16], str(r))

        # ---- Dredger's Insight: the milled pick and the "artifact and/or creature cards leave your graveyard" trigger
        ev(RESET)
        ev("""() => { const d=mk(keyOf("dredger's insight")); G.me.hand.push(d); G.me.lib.unshift(mk(keyOf('thought-knot seer')), mk(keyOf('lightning bolt')), mk(keyOf('swamp')), mk(keyOf('lightning bolt'))); render(); castSpellNow(d.id,{}); resolve(d.id); }""")
        W(600); resolve_top(); W(800)
        t = modal_text()
        check("Dredger's Insight: offers the artifact, creature or land cards from among the milled cards", 'Thought-Knot Seer' in t and 'Swamp' in t and 'Lightning Bolt' not in t, t[:160])
        pick_card('swamp'); W(500)
        r = ev("() => [G.me.hand.map(x=>cdata(x).n), G.me.gy.length]")
        check("…and puts the chosen land into the hand", r == [['Swamp'], 3], str(r))
        ev("() => { const b=G.me.gy.find(x=>/bolt/i.test(cdata(x).n)); move(b.id,'ex'); }"); W(300)
        check("an instant leaving the graveyard doesn't trigger it", stack() == [], str(stack()))
        ev("() => { const t=G.me.gy.find(x=>/thought-knot/i.test(cdata(x).n)); move(t.id,'ex'); }"); W(300)
        check("a creature card leaving the graveyard triggers it (gain 1 life)", stack() == ['You gain 1 life.'], str(stack()))

        # ---- Khan, Vengeful Heart: sacrifice another creature or artifact, then draw two; cast from exile
        ev(RESET)
        ev("""() => { const k=mk(keyOf('khan, vengeful heart')); G.me.hand.push(k); window.__k=k; G.me.bf.push(mk(null,{tok:true, cu:{n:'Treasure', t:'Token Artifact — Treasure', o:'{T}, Sacrifice this artifact: Add one mana of any color.'}})); render(); castSpellNow(k.id,{}); resolve(k.id); }""")
        W(500); ev("() => { window.__h=G.me.hand.length; }"); resolve_top(); W(600)
        t = modal_text()
        check('Khan: asks to sacrifice another creature or artifact (a Treasure is offered)', 'creature or artifact' in t and 'Treasure' in t, t[:140])
        pick_card('treasure'); W(600)
        r = ev("() => [G.me.bf.map(x=>cdata(x).n), G.me.hand.length-window.__h]")
        check('…the Treasure is sacrificed and Khan draws two cards', r == [['Khan, Vengeful Heart'], 2], str(r))
        ev("() => { move(window.__k.id,'ex'); render(); }"); W(200)
        r = ev("""() => { const items=[]; const m0=menu; menu=(x,y,it)=>{ items.push(...it); }; try{ cardMenu(window.__k.id, 0, 0); } finally { menu=m0; } return [items.filter(Boolean).map(i=>Array.isArray(i)?i[0]:i)[0], !!document.querySelector(`[data-id="${window.__k.id}"] .plban`) || /MAY BE CAST FROM EXILE/.test(cardHTML(window.__k,'ex',true))]; }""")
        check('Khan in exile: its menu offers casting it, with a banner', r[0] == 'Cast Khan, Vengeful Heart (it may be cast from exile)' and r[1], str(r))
        ev("() => { castSpell(window.__k.id); }"); W(400)
        check('…and casting it from exile puts it on the stack', ev("() => find(window.__k.id).z") == 'st')

        # ---- Mole Man's Moloid: named creature token, "you may mill a card" on attack
        ev(RESET)
        ev("""() => { const m=mk(keyOf('mole man, moloid master')); G.me.bf.push(m); const l=mk(keyOf('swamp')); G.me.hand.push(l); render(); playFromHand(l.id); }""")
        W(500); resolve_top(); W(600)
        r = ev("() => { const t=G.me.bf.find(x=>x.tok); return t ? [cdata(t).n, cdata(t).t, cdata(t).pt, cdata(t).o] : null; }")
        check('Mole Man: landfall makes a 1/1 Minion token named Moloid with its attack trigger', r == ['Moloid', 'Token Creature — Minion', '1/1', 'Whenever this token attacks, you may mill a card.'], str(r))
        ev("() => { const t=G.me.bf.find(x=>x.tok); t.sick=false; G.me.st=[]; G.turn.phase=3; G.atkSel=new Set([t.id]); atkCommit(); window.__g=G.me.gy.length; }"); W(400)
        resolve_top(); W(500)
        t = modal_text()
        click_btn('^Mill a card'); W(400)
        check("Moloid attacks: asks, then mills a card", 'Mill a card?' in t and ev("() => G.me.gy.length-window.__g") == 1, t[:80])

        # ---- Realm of Koh's Spirit: can't block or be blocked by non-Spirit creatures
        ev(RESET)
        r = ev("""() => { const sp=mk(null,{tok:true, cu:{n:'Spirit', t:'Token Creature — Spirit', o:"This token can't block or be blocked by non-Spirit creatures.", pt:'1/1'}}), sp2=mk(null,{tok:true, cu:{n:'Spirit', t:'Token Creature — Spirit', o:'', pt:'1/1'}}), tk=mk(keyOf('thought-knot seer'));
            return [blockIssues(tk, sp).length, blockIssues(sp, tk).length, blockIssues(sp2, sp).length, blockIssues(sp, sp2).length]; }""")
        check("Realm of Koh's Spirit: a non-Spirit can't block it and it can't block a non-Spirit; Spirits can", r == [1, 1, 0, 0], str(r))

        # ---- Captain Kathryn Janeway: she and other creatures explore as they enter ("that creature")
        ev(RESET)
        ev("""() => { const j=mk(keyOf('captain kathryn janeway')); G.me.hand.push(j); window.__j=j; G.me.lib.unshift(mk(keyOf('lightning bolt'))); render(); castSpellNow(j.id,{}); resolve(j.id); }""")
        W(500)
        r = ev("() => G.me.st.map(x=>!!(x.ab && x.ab.ent===window.__j.id))")
        check('Janeway enters: her trigger (by her short name "Captain Janeway") goes on the stack', r == [True], str(r))
        resolve_top(); W(600); click_btn('Into the graveyard'); W(400)
        check('…she explores: a nonland, so a +1/+1 counter on her', ev("() => window.__j.c") == 1)
        ev("""() => { const t=mk(keyOf('thought-knot seer')); window.__t=t; G.me.hand.push(t); G.me.lib.unshift(mk(keyOf('swamp'))); render(); castSpellNow(t.id,{}); resolve(t.id); }""")
        W(600)
        ev("() => { const s=G.me.st.find(x=>x.ab && x.ab.ent===window.__t.id && /explores/.test(x.cu.o)); if(s) resolve(s.id); }"); W(600)
        r = ev("() => [window.__t.c||0, window.__j.c, G.me.hand.map(x=>cdata(x).n)]")
        check('another creature enters: that creature explores (the land goes to the hand), not Janeway', r == [0, 1, ['Swamp']], str(r))

        # ---- Insidious Fungus: modal activated ability
        ev(RESET)
        r = ev("""() => { const f=mk(keyOf('insidious fungus')); G.me.bf.push(f); window.__f=f; const a=mk(keyOf('ratchet bomb'),{o:oppId()}); G.opp.bf.push(a); window.__a=a; G.me.mana.C=2; render(); const ab=abilitiesOf(f)[0]; activate(f.id, ab); return ab.modes.length; }""")
        W(400)
        t = modal_text()
        check('Insidious Fungus: activating asks which of its three modes', r == 3 and 'Destroy target artifact.' in t and 'Destroy target enchantment.' in t, t[:160])
        ev("() => { const b=[...document.querySelectorAll('#modal *')].find(e=>e.children.length===0 && /^Destroy target artifact/.test(e.textContent)); (b.closest('button,[data-k],li,label,div')||b).click(); }"); W(500)
        r = ev("() => [G.me.st.map(x=>x.cu&&x.cu.o), G.mode && G.mode.type, find(window.__f.id).z]")
        check('…the chosen mode goes on the stack (sacrificed as the cost), asking for its target', r == [['{2}, Sacrifice this creature: Destroy target artifact.'], 'arrow', 'gy'], str(r))
        ev("() => { finishMode(window.__a.id); }"); W(300); resolve_top(); W(600)
        check('…and destroys the targeted artifact', ev("() => findAny(window.__a.id).z") == 'gy')
        ev("""() => { G.me.st=[]; G.me.arrows=[]; const f=mk(keyOf('insidious fungus')); G.me.bf.push(f); G.me.hand.push(mk(keyOf('forest'))); G.me.mana.C=2; render(); activate(f.id, abilitiesOf(f)[0]); }"""); W(400)
        ev("() => { const b=[...document.querySelectorAll('#modal *')].find(e=>e.children.length===0 && /^Draw a card/.test(e.textContent)); (b.closest('button,[data-k],li,label,div')||b).click(); }"); W(500)
        resolve_top(); W(700); pick_card('forest'); W(500)
        r = ev("() => G.me.bf.filter(x=>/Forest/.test(cdata(x).n)).map(x=>!!x.tap)")
        check('…the draw mode then lets me put a land from my hand onto the battlefield tapped ("Then you may …")', r == [True], str(r))

        # ---- Thundertrap Trainer: offspring
        ev(RESET)
        ev("""() => { const t=mk(keyOf('thundertrap trainer')); G.me.hand.push(t); window.__t=t; S.autoPay=true; G.me.mana.C=6; G.me.mana.U=1; render(); castSpell(t.id,{}); }"""); W(500)
        pt = ev("() => document.querySelector('#payPanel') ? document.querySelector('#payPanel').innerText.replace(/\\s+/g,' ') : ''")
        check('Thundertrap Trainer: the payment window offers offspring (+{4})', 'Pay offspring (+{4})' in pt, pt[:200])
        ev("() => { document.querySelectorAll('#payPanel input[type=checkbox]').forEach(x=>x.click()); }"); W(300)
        click_btn('^Pay \\{5\\}\\{U\\}', '#payPanel'); W(500)
        r = ev("() => [find(window.__t.id).z, window.__t.offs]")
        check('…ticking it costs {5}{U} and marks the spell', r == ['st', True], str(r))
        ev("() => resolve(window.__t.id)"); W(600)
        st = stack()
        check('…it enters: the offspring trigger goes on the stack with its own enter trigger', 'Create a 1/1 token copy of this creature.' in st and len(st) == 2, str(st))
        ev("() => { const s=G.me.st.find(x=>/token copy/.test(x.cu.o)); resolve(s.id); }"); W(600)
        r = ev("() => G.me.bf.map(x=>[!!x.tok, cdata(x).n, cdata(x).pt])")
        check('…the token is a 1/1 copy of Thundertrap Trainer', r == [[False, 'Thundertrap Trainer', '1/2'], [True, 'Thundertrap Trainer', '1/1']], str(r))
        check("…and the token's own enter trigger goes on the stack", len(stack()) == 2)
        ev(RESET)
        ev("() => { const t=mk(keyOf('thundertrap trainer')); G.me.hand.push(t); window.__t=t; render(); castSpellNow(t.id,{}); }"); W(300)
        t = modal_text(); click_btn('No offspring'); W(300)
        check('with auto-pay off it asks about offspring; "No offspring" casts it plain', 'offspring cost {4}' in t and ev("() => [find(window.__t.id).z, window.__t.offs]") == ['st', False], t[:100])

        # ---- Springheart Nantuko: landfall copies the enchanted creature, else an Insect
        ev(RESET)
        ev("""() => { const cr=mk(keyOf('thought-knot seer')); G.me.bf.push(cr); window.__cr=cr; const n=mk(keyOf('springheart nantuko')); n.att=cr.id; G.me.bf.push(n); window.__n=n; S.autoPay=true; G.me.mana.G=2; const l=mk(keyOf('forest')); G.me.hand.push(l); render(); playFromHand(l.id); }"""); W(500)
        resolve_top(); W(600)
        pt = ev("() => document.querySelector('#payPanel') ? document.querySelector('#payPanel').innerText.replace(/\\s+/g,' ') : ''")
        check('Springheart Nantuko: landfall asks to pay {1}{G} to copy the enchanted creature', 'pay {1}{G} to copy Thought-Knot Seer' in pt, pt[:120])
        click_btn('^Pay \\{1\\}\\{G\\}', '#payPanel'); W(600)
        r = ev("() => G.me.bf.filter(x=>x.tok).map(x=>cdata(x).n)")
        check('…paying makes a token copy of it', r == ['Thought-Knot Seer'], str(r))
        ev("() => { G.me.st=[]; delete window.__n.att; const l=mk(keyOf('forest')); G.me.hand.push(l); G.me.lp=null; render(); playFromHand(l.id); }"); W(400)
        resolve_top(); W(600)
        r = ev("() => G.me.bf.filter(x=>x.tok).map(x=>[cdata(x).n, cdata(x).pt])")
        check('…unattached: a 1/1 Insect token instead', r == [['Thought-Knot Seer', '4/4'], ['Insect', '1/1']], str(r))

        # ---- Splinter Twin: the granted {T} ability
        ev(RESET)
        r = ev("""() => { const cr=mk(keyOf('thought-knot seer')); G.me.bf.push(cr); window.__cr=cr; const t=mk(keyOf('splinter twin')); t.att=cr.id; G.me.bf.push(t); render(); return abilitiesOf(cr).map(a=>[a.cost, a.from]); }""")
        check('Splinter Twin: the enchanted creature has its {T} ability', r == [['{T}', 'Splinter Twin']], str(r))
        ev("() => { activate(window.__cr.id, abilitiesOf(window.__cr)[0]); }"); W(400); resolve_top(); W(600)
        r = ev("() => G.me.bf.filter(x=>x.tok).map(x=>[cdata(x).n, x.hst===G.turn.n, !!x.exEnd])")
        check('…it makes a hasty token copy that will be exiled at the next end step', r == [['Thought-Knot Seer', True, True]], str(r))

        # ---- Nexus of Becoming
        ev(RESET)
        ev("""() => { G.me.bf.push(mk(keyOf('nexus of becoming'))); G.me.hand.push(mk(keyOf('ratchet bomb')), mk(keyOf('lightning bolt'))); G.me.lib.unshift(mk(keyOf('thought-knot seer'))); render(); G.turn.phase=2; nextPhase(); }"""); W(600)
        resolve_top(); W(700)
        t = modal_text()
        check('Nexus of Becoming: at the beginning of combat it draws, then offers an artifact or creature card from hand', 'Ratchet Bomb' in t and 'Thought-Knot Seer' in t and 'Lightning Bolt' not in t, t[:160])
        pick_card('ratchet bomb'); W(500)
        r = ev("() => G.me.bf.filter(x=>x.tok).map(x=>[cdata(x).n, cdata(x).t, cdata(x).pt, powerOf(x), isCreature(x)])")
        check('…the token copy is a 3/3 Golem artifact creature in addition to its types', r == [['Ratchet Bomb', 'Artifact Creature — Golem', '3/3', 3, True]], str(r))

        # ---- Shatter Assumptions (Practice's hand)
        ev(RESET)
        ev("async () => { await dummyDeck(parseDeck('20 Lightning Bolt\\n20 Thought-Knot Seer\\n20 Ratchet Bomb'), 'Test'); }"); W(800)
        ev("""() => { G.opp.hand=[mk(keyOf('ratchet bomb'),{o:oppId()}), mk(keyOf('lightning bolt'),{o:oppId()}), mk(keyOf('thought-knot seer'),{o:oppId()}), mk(keyOf('ragavan, nimble pilferer'),{o:oppId()}), mk(keyOf('forest'),{o:oppId()})]; G.opp.gy=[];
            const s=mk(keyOf('shatter assumptions')); G.me.hand.push(s); render(); castSpellNow(s.id,{md:[1]}); G.mode=null; s.tg=[oppId()]; resolve(s.id); }"""); W(700)
        r = ev("() => [G.opp.hand.map(x=>cdata(x).n), G.opp.gy.map(x=>cdata(x).n)]")
        check('Shatter Assumptions: Practice discards every colorless nonland card (not the land)', r == [['Lightning Bolt', 'Ragavan, Nimble Pilferer', 'Forest'], ['Ratchet Bomb', 'Thought-Knot Seer']], str(r))

        # ---- Shape Anew (Practice's artifact, then my own)
        ev("""() => { G.me.st=[]; G.me.arrows=[]; G.opp.lib.sort((a,b)=>/ratchet/i.test(cdata(a).n)-/ratchet/i.test(cdata(b).n)); const rb=mk(keyOf('ratchet bomb'),{o:oppId()}); G.opp.bf=[rb]; window.__rb=rb; G.opp.gy=[];
            const s=mk(keyOf('shape anew')); G.me.hand.push(s); render(); castSpellNow(s.id,{}); G.mode=null; G.me.arrows.push({a:s.id,b:rb.id}); resolve(s.id); }"""); W(900)
        r = ev("() => [G.opp.bf.length, G.opp.bf[0] && cdata(G.opp.bf[0]).n, G.opp.bf[0] && G.opp.bf[0].id!==window.__rb.id, G.opp.gy.map(x=>cdata(x).n)]")
        check("Shape Anew on Practice's artifact: it's sacrificed, and Practice reveals until an artifact and puts it onto the battlefield", r == [1, 'Ratchet Bomb', True, ['Ratchet Bomb']], str(r))
        ev(RESET)
        ev("""() => { const a=mk(keyOf('ratchet bomb')); G.me.bf.push(a); window.__a=a; for(let i=0;i<3;i++) G.me.lib.unshift(mk(keyOf('lightning bolt'))); G.me.lib.splice(3,0,mk(keyOf('ratchet bomb'))); const s=mk(keyOf('shape anew')); G.me.hand.push(s); render(); castSpellNow(s.id,{}); G.mode=null; G.me.arrows.push({a:s.id,b:a.id}); resolve(s.id); }"""); W(900)
        r = ev("() => [G.me.bf.map(x=>cdata(x).n), G.me.bf.some(x=>x.id===window.__a.id), G.me.gy.filter(x=>/Ratchet/.test(cdata(x).n)).length]")
        check('Shape Anew on my own artifact: the same on my side', r == [['Ratchet Bomb'], False, 1], str(r))

        # ---- Spacecraft counters: Extinguisher Battleship
        ev(RESET)
        r = ev("""() => { const b=mk(keyOf('extinguisher battleship')); b.c=6; G.me.bf.push(b); render(); const a=[powerOf(b), toughNow(b, G.myId), kwOn(b,'flying'), kwOn(b,'trample'), ctrName(b)]; b.c=3; render(); a.push(isCreature(b), kwOn(b,'flying')); return a; }""")
        check('Extinguisher Battleship: charge counters aren\'t +1/+1 counters (10/10 with 6), and "5+ | Flying, trample" counts at 5+', r == [10, 10, True, True, 'charge', False, False], str(r))

        # ---- Deep Space 9
        ev(RESET)
        ev("""() => { const d=mk(keyOf('deep space 9')); G.me.hand.push(d); window.__d=d; G.me.lib.unshift(mk(keyOf('lightning bolt')), mk(keyOf('thought-knot seer')), mk(keyOf('forest')), mk(keyOf('ratchet bomb')), mk(keyOf('swamp'))); const c=mk(keyOf('ragavan, nimble pilferer')); G.me.bf.push(c); window.__c=c; render(); castSpellNow(d.id,{}); resolve(d.id); }"""); W(500)
        st = stack()
        check('Deep Space 9 enters: "When … enters and at the beginning of your upkeep" triggers on entering', len(st) == 1 and st[0].startswith('When Deep Space 9 enters and at the beginning of your upkeep'), str(st))
        resolve_top(); W(700)
        r = ev("() => [G.me.bf.map(x=>cdata(x).n).sort(), G.me.ex.map(x=>cdata(x).n), cdata(G.me.lib[0]).n]")
        check('…exiles the top four and puts the permanent cards onto the battlefield (the instant stays in exile)', r == [sorted(['Ragavan, Nimble Pilferer', 'Deep Space 9', 'Thought-Knot Seer', 'Forest', 'Ratchet Bomb']), ['Lightning Bolt'], 'Swamp'], str(r))
        r = ev("""() => { const items=[]; const m0=menu; menu=(x,y,it)=>{ items.push(...it); }; try{ cardMenu(window.__d.id, 0, 0); } finally { menu=m0; } return items.filter(Boolean).some(i=>Array.isArray(i) && /^Station/.test(i[0])); }""")
        check('…a Spacecraft that never becomes a creature still offers Station', r is True)
        r = ev("() => { const c=window.__c, d=window.__d, a=[powerOf(c), toughNow(c, G.myId)]; d.c=9; render(); a.push(powerOf(c), toughNow(c, G.myId), isCreature(d)); return a; }")
        check('…at 9 charge counters "Creatures you control get +3/+3" applies (Ragavan 2/1 → 5/4)', r == [2, 1, 5, 4, False], str(r))
        ev("() => { G.me.st=[]; phaseTrigs('upkeep', true); }")
        st = stack()
        check('…and the same ability triggers at the beginning of my upkeep', len(st) == 1 and st[0].startswith('At the beginning of your upkeep, exile the top four cards'), str(st))

        # ---- U.S.S. Voyager
        ev(RESET)
        ev("""() => { const v=mk(keyOf('u.s.s. voyager, lone wanderer')); G.me.hand.push(v); window.__v=v; G.me.lib.unshift(mk(keyOf('lightning bolt')), mk(keyOf('forest')), mk(keyOf('thought-knot seer')), mk(keyOf('swamp')), mk(keyOf('ratchet bomb'))); render(); castSpellNow(v.id,{}); resolve(v.id); }"""); W(500)
        ev("() => { window.__L=G.me.lib.length; }"); resolve_top(); W(700)
        r = ev("() => [G.me.bf.filter(x=>isLand(x)).map(x=>[cdata(x).n, !!x.tap]), cdata(G.me.lib[0]).n, G.me.lib.slice(-2).map(x=>cdata(x).n).sort(), G.me.lib.length-window.__L]")
        check('U.S.S. Voyager enters ("U.S.S." no longer splits the sentence): reveals until two lands, both onto the battlefield tapped, the rest on the bottom',
              r == [[['Forest', True], ['Swamp', True]], 'Ratchet Bomb', ['Lightning Bolt', 'Thought-Knot Seer'], -2], str(r))
        r = ev("() => { const v=window.__v, a=[isCreature(v), kwOn(v,'flying')]; v.c=8; render(); a.push(isCreature(v), kwOn(v,'flying'), kwOn(v,'vigilance'), powerOf(v)); return a; }")
        check('…at 8 charge counters it is a 3/3 artifact creature with flying and vigilance ("8+ | Flying, vigilance")', r == [False, False, True, True, True, 3], str(r))

        # ---- Ashaya, Soul of the Wild
        ev(RESET)
        r = ev("""() => { const a=mk(keyOf('ashaya, soul of the wild')); G.me.bf.push(a); window.__a=a; const t=mk(keyOf('thought-knot seer')); G.me.bf.push(t); window.__t=t; G.me.bf.push(mk(keyOf('forest'))); const tok=mk(null,{tok:true, cu:{n:'Spirit', t:'Token Creature — Spirit', o:'', pt:'1/1'}}); G.me.bf.push(tok); render();
            return [cdata(t).t, isLand(t), isCreature(t), isLand(tok), powerOf(a), toughNow(a, G.myId)]; }""")
        check('Ashaya: my nontoken creatures are Forest lands too (tokens aren\'t); she counts them (3 lands: 3/3)', r == ['Creature Land — Eldrazi Forest', True, True, False, 3, 3], str(r))
        r = ev("() => { const t=window.__t; delete t.sick; t.tap=false; toggleTap(t.id, true); return [t.tap, G.me.mana.G]; }")
        check('…a creature that is a Forest taps for {G}', r == [True, 1], str(r))
        r = ev("() => { G.opp.bf.push(mk(keyOf('thought-knot seer'),{o:oppId()})); render(); return isLand(G.opp.bf[0]); }")
        check("…the opponent's creatures aren't affected", r is False)

        # ---- likely-covered checks
        ev(RESET)
        ev("""() => { const r=mk(keyOf('ratchet bomb')); r.c=1; G.me.bf.push(r); window.__r=r; const a=mk(keyOf('thought-knot seer'),{o:oppId()}), b=mk(keyOf('ragavan, nimble pilferer'),{o:oppId()}); G.opp.bf.push(a,b); window.__a=a; window.__b=b; render(); activate(r.id, abilitiesOf(r)[1]); }"""); W(300)
        resolve_top(); W(700)
        r = ev("() => [findAny(window.__a.id).z, findAny(window.__b.id).z]")
        check('Ratchet Bomb with one charge counter: destroys the mana value 1 permanent after being sacrificed', r == ['bf', 'gy'], str(r))
        ev(RESET)
        ev("""() => { const t=mk(keyOf('test of courage')); G.me.hand.push(t); window.__t=t; const ar=mk(keyOf('ratchet bomb'),{o:oppId()}); G.opp.bf.push(ar); window.__ar=ar; render(); castSpellNow(t.id,{md:[2]}); G.mode=null; G.me.arrows.push({a:t.id,b:ar.id}); resolve(t.id); }"""); W(600)
        check("Test of Courage's long mode label (\"Obliterate the Transwarp Network — \") is read", ev("() => findAny(window.__ar.id).z") == 'gy')
        r = ev("() => { const s=normSyms(costSyms('{2}{C}')); G.me.mana=noMana(); G.me.mana.G=3; const a=payPlan(s, {abil:true}, {}).ok; G.me.mana.G=2; G.me.mana.C=1; return [a, payPlan(s, {abil:true}, {}).ok]; }")
        check("World Breaker's {2}{C}: {C} needs colorless mana", r == [False, True], str(r))
        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
fails = [n for n, ok in results if not ok]
print(f"\n{'ALL PASS' if not fails else 'SOME FAILED'} ({len(results)-len(fails)}/{len(results)})")
sys.exit(1 if fails else 0)
