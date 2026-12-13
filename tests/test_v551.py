"""v5.51: Snarling Gorehound with its real Oracle text ("Whenever another creature you control with power 2 or less enters, surveil 1.").
v5.15 read only the mocked word order ("another creature with power 2 or less you control"), so with the baked text the Gorehound never
triggered (reported: a second Gorehound on turn 2 didn't trigger the first). Also Jolted Awake with its baked text: its "You get {E}{E}"
sentence was read a second time by the sentence reader (4 energy). Practice game, baked card data (both cards are in src/extra.txt)."""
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
  G.opp.bf=[]; G.opp.st=[]; G.opp.arrows=[]; G.turn.n=2; G.turn.active=G.myId; G.turn.phase=2; G.mode=null; G.me.lp=null; closeModal(); render(); }"""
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
        p.evaluate("() => { G.me.kept=G.me.dealt=true; }")
        ev = lambda js: p.evaluate(js)
        W = lambda ms=500: p.wait_for_timeout(ms)
        ST = lambda: ev("() => G.me.st.map(x=>x.cu ? x.cu.o : cdata(x).n)")
        modal_text = lambda: ev("() => document.querySelector('#modal').hidden ? '' : document.querySelector('#modal').innerText.replace(/\\s+/g,' ')")

        txt = ev("() => frontText(mk(keyOf('snarling gorehound')))")
        check("the baked text is Scryfall's (\"another creature you control with power 2 or less enters\")", 'another creature you control with power 2 or less enters, surveil 1' in txt, txt)

        def cast(key, setup=''):
            ev("() => { const c=mk(keyOf('%s')); %s G.me.hand.push(c); window.__c=c; render(); castSpellNow(c.id,{}); resolve(c.id); G.mode=null; render(); }" % (key, setup)); W(500)

        # the report: Gorehound out, a second Gorehound cast on turn 2
        ev(RESET)
        ev("() => { const g=mk(keyOf('snarling gorehound')); G.me.bf.push(g); window.__g1=g; render(); }")
        cast('snarling gorehound')
        st = ev("() => G.me.st.map(x=>[x.ab && x.ab.id, x.cu && x.cu.o])")
        check('a second Gorehound triggers the first one: one trigger, from the first Gorehound, surveil 1',
              len(st) == 1 and st[0][0] == ev("() => window.__g1.id") and 'surveil 1' in (st[0][1] or ''), str(st))
        # resolve it: the surveil window, put the top card in the graveyard
        ev("() => { window.__top=G.me.lib[0]; window.__ll=G.me.lib.length; resolve(G.me.st[G.me.st.length-1].id); }"); W(700)
        t = modal_text()
        check('…resolving it opens the surveil 1 window', 'surveil 1' in t.lower() and ev("() => document.querySelectorAll('#scryBox .scryt').length") == 1, t[:120])
        ev("() => { document.querySelector('#scryBox button[data-s=\"b\"]').click(); }"); W(200)
        ev("() => { [...document.querySelectorAll('#modal footer button')].find(b=>/Done/.test(b.textContent)).click(); }"); W(500)
        r = ev("() => [G.me.gy.some(x=>x.id===window.__top.id), window.__ll-G.me.lib.length, G.me.st.length, document.querySelector('#modal').hidden]")
        check('…the top card goes to the graveyard, the trigger is done', r == [True, 1, 0, True], str(r))
        check('…the log says the Gorehound surveilled', 'surveils 1' in ev("() => (G.log||[]).slice(-3).map(x=>x.text||'').join(' | ')"))

        # power 1 and 2 trigger; power 3 (counters count) and 4 don't; the Gorehound alone doesn't trigger itself
        ev(RESET); cast('snarling gorehound')
        check("a lone Gorehound doesn't trigger on itself", ST() == [], str(ST()))
        ev(RESET); ev("() => { G.me.bf.push(mk(keyOf('snarling gorehound'))); render(); }")
        cast('ragavan, nimble pilferer')
        check('Ragavan (power 2) triggers it', any('surveil 1' in s for s in ST()), str(ST()))
        ev(RESET); ev("() => { G.me.bf.push(mk(keyOf('snarling gorehound'))); render(); }")
        cast('thought-knot seer')
        check("Thought-Knot Seer (power 4) doesn't", not any('surveil 1' in (s or '') for s in ST()), str(ST()))
        ev(RESET); ev("() => { G.me.bf.push(mk(keyOf('snarling gorehound'))); render(); }")
        # a creature entering with two +1/+1 counters: power read as it enters
        r = ev("() => { const s=mk(keyOf('monastery swiftspear')); s.c=2; const pw=powerOf(s); return [pw, othersEnter(s).length]; }")
        check('a Swiftspear entering with two +1/+1 counters (power 3) doesn\'t; without them it does',
              r[0] == 3 and r[1] == 0 and ev("() => othersEnter(mk(keyOf('monastery swiftspear'))).length") == 1, str(r))

        # the second report: two Gorehounds out, Matoya, Archon Elder (power 1) enters on turn 3: both Gorehounds trigger, and each surveil
        # sets off Matoya ("Whenever you scry or surveil, draw a card."), so two cards are drawn by the time the triggers are done.
        # Matoya isn't baked until the Build card data workflow runs (src/extra.txt), so its data comes from the Final Fantasy card file.
        import json as _j
        mat = _j.load(open(os.path.join(ROOT, 'draft', 'cards', 'fin.json')))
        mat = (mat.get('cards', mat))['matoya, archon elder']
        ev(RESET)
        p.evaluate("(d) => { const k=keyOf(d.name); if(!DB[k]) DB[k]=toDB(d); G.turn.n=3; G.me.bf.push(mk(keyOf('snarling gorehound')), mk(keyOf('snarling gorehound'))); render(); }", mat)
        check("Matoya's text is the real one", 'Whenever you scry or surveil, draw a card' in ev("() => frontText(mk(keyOf('matoya, archon elder')))"))
        cast('matoya, archon elder')
        st = ev("() => G.me.st.map(x=>x.ab && x.ab.id)")
        g = ev("() => G.me.bf.filter(x=>/Gorehound/.test(cdata(x).n)).map(x=>x.id)")
        check('Matoya entering triggers both Gorehounds', sorted(st) == sorted(g) and len(st) == 2, f'{st} {g}')
        ev("() => { window.__h=G.me.hand.length; }")
        for i in range(8):   # resolve the stack top to bottom; a surveil window keeps the top card
            if not ev("() => G.me.st.length"): break
            ev("() => { resolve(G.me.st[G.me.st.length-1].id); }"); W(700)
            if ev("() => !!document.querySelector('#scryBox')"):
                ev("() => { [...document.querySelectorAll('#modal footer button')].find(b=>/Done/.test(b.textContent)).click(); }"); W(500)
        r = ev("() => [G.me.st.length, G.me.hand.length-window.__h]")
        check('…two surveils, two Matoya triggers: two cards drawn when the stack is empty', r == [0, 2], f"{r} " + ev("() => (G.log||[]).slice(-10).map(x=>x.text||'').join(' | ')"))

        # Jolted Awake, the other v5.15 card, with its baked text ("You get {E}{E} (two energy counters).")
        ev(RESET)
        spec = ev("() => JSON.stringify(gyTargetSpec(mk(keyOf('jolted awake'))) || null)")
        check('Jolted Awake (baked text): casting asks for up to one artifact or creature card in the graveyard', spec != 'null' and 'artifact' in spec.lower(), spec)
        ev("() => { G.me.ctr.energy=0; const r=mk(keyOf('ragavan, nimble pilferer')); G.me.gy.push(r); window.__r=r; const j=mk(keyOf('jolted awake')); G.me.hand.push(j); window.__j=j; render(); castSpellNow(j.id,{}); }"); W(600)
        ev("() => { closeModal(); G.mode=null; G.me.gtg=[{s:window.__j.id, c:window.__r.id, o:G.myId, n:'Ragavan, Nimble Pilferer'}]; resolve(window.__j.id); }"); W(700)
        t = modal_text()
        check('…resolving gives two energy and offers to pay 1 for Ragavan (mana value 1)', ev("() => G.me.ctr.energy") == 2 and 'Pay 1 energy' in t, f"{ev('() => G.me.ctr.energy')} {t[-80:]} || " + ev("() => (G.log||[]).slice(-6).map(x=>x.text||'').join(' | ')"))
        ev("() => { [...document.querySelectorAll('#modal footer button')].find(b=>/^Pay 1 energy/.test(b.textContent)).click(); }"); W(600)
        r = ev("() => [G.me.bf.some(x=>x.id===window.__r.id), G.me.ctr.energy]")
        check('…paying returns Ragavan to the battlefield with 1 energy left', r == [True, 1], str(r))
        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
n = len(results); k = sum(1 for _, ok in results if ok)
print(f'ALL PASS ({k}/{n})' if k == n else f'SOME FAILED ({n-k}/{n})')
