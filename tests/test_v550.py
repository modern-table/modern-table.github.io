"""v5.50: the Rakdos Kirk deck's unknown cards. Salt Vampire (look at target opponent's hand, they exile the chosen nonland card and
draw), Carnage, Crimson Chaos (returns a creature card with mana value 3 or less from the graveyard; it gains "This creature attacks each
combat if able" and "When this creature deals combat damage to a player, sacrifice it."), every combat damage line of a creature (not only
the first), and Mayhem (cast from the graveyard for the mayhem cost on a turn the card was discarded). Practice game, baked card data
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

        menu_items = lambda: p.evaluate("() => [...document.querySelectorAll('#ctx button')].map(b=>b.textContent.trim())")
        ST = lambda: ev("() => G.me.st.map(x=>x.cu ? x.cu.n : cdata(x).n)")

        # ---- Salt Vampire
        ev(RESET)
        ev("async () => { await dummyDeck(parseDeck('20 Lightning Bolt\\n20 Thought-Knot Seer\\n20 Mountain'), 'Test'); }"); W(800)
        ev("""() => { G.opp.hand=[mk(keyOf('lightning bolt'),{o:oppId()}), mk(keyOf('mountain'),{o:oppId()})]; G.opp.ex=[]; window.__ol=G.opp.lib.length; const v=mk(keyOf('salt vampire')); G.me.hand.push(v); window.__v=v; render(); castSpellNow(v.id,{}); resolve(v.id); }"""); W(600)
        check('Salt Vampire: lifelink, and its enter trigger goes on the stack', ev("() => kwOn(window.__v,'lifelink')") and len(ST()) == 1 and 'look at target opponent' in ST()[0] + ev("() => G.me.st[0].cu.o"), str(ST()))
        ev("() => { G.mode=null; }"); resolve_top(); W(900)
        t = modal_text()
        check("…it shows Practice's hand: choose a nonland card to exile (they draw a card), the land greyed", 'to exile (they draw a card)' in t and ev("() => [...document.querySelectorAll('#rvGrid .card')].map(e=>e.classList.contains('dim'))") == [False, True], t[:160])
        pick_card('lightning bolt'); W(200)
        check('…the button reads Exile Lightning Bolt', ev("() => document.querySelector('#modal footer button.go').textContent") == 'Exile Lightning Bolt')
        click_btn('^Exile'); W(900)
        r = ev("() => [G.opp.ex.map(x=>cdata(x).n), G.opp.hand.length, window.__ol-G.opp.lib.length, G.opp.hand.some(x=>/Mountain/.test(cdata(x).n))]")
        check('…Practice exiles Lightning Bolt from its hand and draws a card', r == [['Lightning Bolt'], 2, 1, True], f'{r} {LOG(3)}')
        check('…the log says so, and nothing about the following sentences being left undone', 'exiled from their hand, then they draw a card' in LOG(3) and not ev("() => (G.log||[]).slice(-6).some(x=>/not (?:done|automated)|by hand/i.test(x.text||''))"), LOG(4))
        ev("""() => { G.me.st=[]; G.opp.hand=[mk(keyOf('lightning bolt'),{o:oppId()})]; G.opp.ex=[]; window.__ol=G.opp.lib.length; const v=mk(keyOf('salt vampire')); G.me.hand.push(v); render(); castSpellNow(v.id,{}); resolve(v.id); G.mode=null; }"""); W(500)
        resolve_top(); W(900)
        click_btn('^Choose nothing'); W(600)
        r = ev("() => [G.opp.ex.length, G.opp.hand.length, window.__ol-G.opp.lib.length]")
        check('…Choose nothing: nothing is exiled and Practice draws nothing', r == [0, 1, 0], str(r))
        # the owner's side of the message (a friend's page): exile, then draw
        ev("""() => { G.me.hand=[mk(keyOf('lightning bolt'))]; window.__h=G.me.hand[0]; window.__ml=G.me.lib.length; onMsg({t:'discardpick', id:window.__h.id, src:'Salt Vampire', by:'Friend', ex:1, drw:1}); }"""); W(400)
        r = ev("() => [G.me.ex.map(x=>cdata(x).n), G.me.hand.length, window.__ml-G.me.lib.length]")
        check("…on the hand owner's page: the card is exiled and they draw a card", r == [['Lightning Bolt'], 1, 1], f'{r} {LOG(1)}')

        # ---- Carnage, Crimson Chaos: return a creature card with mana value 3 or less; it gains two abilities
        ev(RESET)
        ev("""() => { const r=mk(keyOf('ragavan, nimble pilferer')), t=mk(keyOf('thought-knot seer')); G.me.gy.push(r, t); window.__r=r; window.__t=t; const c=mk(keyOf('carnage, crimson chaos')); G.me.hand.push(c); window.__c=c; render(); castSpellNow(c.id,{}); resolve(c.id); }"""); W(600)
        check('Carnage: trample, and its enter trigger goes on the stack', ev("() => kwOn(window.__c,'trample')") and len(ST()) == 1, str(ST()))
        ev("() => { G.mode=null; const s=G.me.st[0]; addGyTarget(s.id, window.__r.id, G.myId); render(); resolve(s.id); }"); W(900)
        r = ev("() => { const f=find(window.__r.id); return [f && f.z, f && cdata(f.c).o]; }")
        check('…Ragavan (mana value 1) returns to the battlefield', r[0] == 'bf', f'{r[0]} {LOG(3)}')
        check('…and gains "attacks each combat if able" and "When this creature deals combat damage to a player, sacrifice it."', r[1] and 'This creature attacks each combat if able.' in r[1] and 'When this creature deals combat damage to a player, sacrifice it.' in r[1], str(r[1])[-200:])
        check('…the log names both abilities', 'gains "This creature attacks each combat if able" and "When this creature deals combat damage to a player, sacrifice it."' in LOG(2) and not LOG(2).endswith('".'), LOG(2))
        check('…the must-attack reminder sees it', any('Ragavan' in n for n in ev("() => { window.__r.sick=false; return mustAttack(); }")), str(ev("() => mustAttack()")))
        check('…the card menu still offers its combat damage trigger', ev("() => cdmgLines(window.__r).length") == 2)
        ev(RESET)
        ev("""() => { const t=mk(keyOf('thought-knot seer')); G.me.gy.push(t); window.__t=t; const c=mk(keyOf('carnage, crimson chaos')); G.me.hand.push(c); render(); castSpellNow(c.id,{}); resolve(c.id); G.mode=null; const s=G.me.st[0]; addGyTarget(s.id, t.id, G.myId); render(); resolve(s.id); }"""); W(900)
        check('…Thought-Knot Seer (mana value 4) stays in the graveyard', ev("() => find(window.__t.id).z") == 'gy' and 'more than 3, so it stays' in LOG(3), LOG(3))

        # ---- combat: Ragavan returned by Carnage deals combat damage; both triggers; the sacrifice
        ev(RESET)
        ev("""() => { G.opp.bf=[]; G.opp.life=20; const r=mk(keyOf('ragavan, nimble pilferer')); G.me.gy.push(r); window.__r=r; const c=mk(keyOf('carnage, crimson chaos')); G.me.hand.push(c); render(); castSpellNow(c.id,{}); resolve(c.id); G.mode=null; const s=G.me.st[0]; addGyTarget(s.id, r.id, G.myId); render(); resolve(s.id); }"""); W(900)
        ev("() => { G.me.st=[]; window.__r.sick=false; G.turn.phase=3; G.turn.cs=undefined; G.atkSel=new Set([window.__r.id]); atkCommit(); }"); W(400)
        for _ in range(5):
            if ST(): break
            p.click('#next'); W(400)
        s = ST()
        check('Combat: Ragavan deals combat damage, and both its own trigger and the granted one go on the stack', s == ['Ragavan: combat damage trigger', 'Ragavan: combat damage trigger'] and ev("() => G.opp.life") == 18, f'{s} life {ev("() => G.opp.life")} {LOG(3)}')
        texts = ev("() => G.me.st.map(x=>x.cu.o)")
        check('…one is Ragavan\'s Treasure line, one the sacrifice', any('Treasure' in x for x in texts) and any(x.endswith('sacrifice it.') for x in texts), str(texts))
        ev("() => { const s=G.me.st.find(x=>/sacrifice it\\.$/.test(x.cu.o)); resolve(s.id); }"); W(700)
        r = ev("() => [find(window.__r.id).z, /sacrifice it/.test(cdata(window.__r).o||'')]")
        check('…the sacrifice trigger puts Ragavan into the graveyard, and it loses the granted text there', r == ['gy', False], f'{r} {LOG(2)}')
        cl = ev("() => { const c=mk(keyOf('psychic frog')); return cdmgLines(c).length; }")
        check('a creature with one line still has one (Psychic Frog)', cl == 1)

        # ---- Mayhem
        ev(RESET)
        ev("() => { const c=mk(keyOf('carnage, crimson chaos')); G.me.hand.push(c); window.__c=c; render(); }")
        check('Mayhem: Carnage reads its mayhem cost', ev("() => mayhemCost(window.__c)") == '{B}{R}')
        ev("() => discard([window.__c.id])"); W(400)
        check('…discarded this turn: the graveyard card carries the MAYHEM band', ev("() => mayhemOk(window.__c)") and 'MAYHEM {B}{R} · THIS TURN' in ev("() => cardHTML(window.__c,'gy')").replace('&middot;','·'), ev("() => cardHTML(window.__c,'gy')")[-300:])
        ev("() => cardMenu(window.__c.id, 200, 200)"); W(300)
        mi = menu_items()
        check('…its menu offers Cast with mayhem {B}{R} (discarded this turn)', 'Cast with mayhem {B}{R} (discarded this turn)' in mi, str(mi))
        click_btn('^Cast with mayhem', '#ctx'); W(600)
        r = ev("() => [find(window.__c.id).z, (G.log||[]).slice(-3).map(x=>x.text).join(' | ')]")
        check('…clicking it casts Carnage from the graveyard (to the stack)', r[0] == 'st' and 'with mayhem {B}{R}' in r[1], str(r))
        ev("() => resolve(window.__c.id)"); W(500)
        check('…and it resolves onto the battlefield', ev("() => find(window.__c.id).z") == 'bf')
        ev(RESET)
        ev("() => { const c=mk(keyOf('carnage, crimson chaos')); G.me.gy.push(c); window.__c=c; render(); }")
        check('…a card milled or put there otherwise has no mayhem this turn', not ev("() => mayhemOk(window.__c)") and 'MAYHEM' not in ev("() => cardHTML(window.__c,'gy')"))
        ev("() => { castMayhem(window.__c.id); }"); W(400)
        t = modal_text()
        check("…casting it anyway asks first", "hasn't seen it discarded this turn" in t, t[:160])
        click_btn('^Cast it anyway'); W(600)
        check('…Cast it anyway casts it and logs why', ev("() => find(window.__c.id).z") == 'st' and 'anyway: not seen discarded this turn' in LOG(2), LOG(2))
        ev("() => { G.turn.n=4; }")
        ev(RESET)
        ev("() => { const c=mk(keyOf('carnage, crimson chaos')); G.me.hand.push(c); window.__c=c; render(); discard([c.id]); }"); W(300)
        ev("() => { G.turn.n=4; render(); }")
        check('…the turn after the discard, mayhem is over', not ev("() => mayhemOk(window.__c)"))
        # Psychic Frog's discard cost counts as a discard
        ev(RESET)
        ev("() => { const f=mk(keyOf('psychic frog')); f.sick=false; G.me.bf.push(f); window.__f=f; const c=mk(keyOf('carnage, crimson chaos')); G.me.hand.push(c); window.__c=c; render(); const a=abilitiesOf(f).find(a=>/discard a card/i.test(a.cost)); window.__a=a; if(a) activate(f.id, a); }"); W(600)
        if modal_text(): pick_card('carnage'); W(200); click_btn('^(Discard|OK|Done)'); W(500)
        check("…discarding it to Psychic Frog's ability counts (mayhem this turn)", ev("() => !!window.__a && find(window.__c.id).z==='gy' && mayhemOk(window.__c)"), f'{ev("() => window.__a && window.__a.cost")} {ev("() => find(window.__c.id).z")} {LOG(2)} {modal_text()[:120]}')

        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
fails = [n for n, ok in results if not ok]
print(f"\n{'ALL PASS' if not fails else 'SOME FAILED'} ({len(results)-len(fails)}/{len(results)})")
sys.exit(1 if fails else 0)
