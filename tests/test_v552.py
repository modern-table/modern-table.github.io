"""v5.52: "If that permanent / that creature would die this turn, exile it instead" is marked before the damage, as Spikefield Hazard's
wording was since v4.135. Essence Burn (Reality Fracture) never exiled ("that permanent" was read only after the damage, by a handler
that never ran for it); Suplex (Final Fantasy) and Mawloc (DF07 cube) exiled only your own creature: Practice's creatures, and a
friend's on their own page, die the moment they take lethal damage, before the later sentence marked them. Found by the v5.51 text
audit (tools/pattern_audit.js). Practice game; the draft cards' data comes from draft/cards/*.json."""
import json, os, socket, subprocess, sys, time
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
def card(setc, name):
    j = json.load(open(os.path.join(ROOT, 'draft', 'cards', setc + '.json'))); return (j.get('cards', j))[name]
DATA = {'essence burn': card('fra', 'essence burn'), 'suplex': card('fin', 'suplex')}
RESET = """() => { closeModal(); S.autoPay=false; G.me.hand=[]; G.me.bf=[]; G.me.st=[]; G.me.gy=[]; G.me.ex=[]; G.me.arrows=[]; G.me.mana=noMana();
  G.opp.bf=[]; G.opp.st=[]; G.opp.ex=[]; G.opp.gy=[]; G.opp.arrows=[]; G.turn.n=3; G.turn.active=G.myId; G.turn.phase=2; G.mode=null; render(); }"""
ZAP = """async ([name, md, mine, vic]) => { const W=ms=>new Promise(r=>setTimeout(r,ms)); const t=mk(keyOf(vic), mine ? {} : {o:oppId()}); if(mine) G.me.bf=[t]; else G.opp.bf=[t]; render();
  const c=mk(keyOf(name)); G.me.hand.push(c); render(); castSpellNow(c.id, md!=null ? {md:[md]} : {}); await W(300); G.me.arrows.push({a:c.id, b:t.id}); G.mode=null; resolve(c.id); await W(900);
  const z=mine ? G.me : G.opp; return [z.gy.map(x=>cdata(x).n), z.ex.map(x=>cdata(x).n)]; }"""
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
        p.evaluate("() => { G.me.kept=G.me.dealt=true; }")
        p.evaluate("(d) => { for(const v of Object.values(d)){ const k=keyOf(v.name); if(!DB[k]) DB[k]=toDB(v); } }", DATA)
        zap = lambda *a: (p.evaluate(RESET), p.evaluate(ZAP, list(a)))[1]
        t = p.evaluate("() => frontText(mk(keyOf('essence burn')))")
        check("Essence Burn's text is the real one (\"If that permanent would die this turn\")", 'If that permanent would die this turn, exile it instead' in t, t)
        r = zap('essence burn', None, False, 'dryad of the ilysian grove')
        check("Essence Burn kills Practice's Dryad of the Ilysian Grove: it is exiled, not put into the graveyard", r == [[], ['Dryad of the Ilysian Grove']], str(r))
        r = zap('essence burn', None, True, 'dryad of the ilysian grove')
        check('…and my own Dryad is exiled too', 'Dryad of the Ilysian Grove' in r[1] and 'Dryad of the Ilysian Grove' not in r[0], str(r))
        r = zap('suplex', 1, False, 'monastery swiftspear')
        check("Suplex's first mode kills Practice's Monastery Swiftspear: it is exiled", r == [[], ['Monastery Swiftspear']], str(r))
        r = zap('suplex', 1, True, 'monastery swiftspear')
        check('…and my own Swiftspear is exiled (as before)', 'Monastery Swiftspear' in r[1] and 'Monastery Swiftspear' not in r[0], str(r))
        r = zap('suplex', 1, False, 'dryad of the ilysian grove')
        on = p.evaluate("() => G.opp.bf.map(x=>cdata(x).n)")
        check("a creature that survives the damage stays on the battlefield (Suplex's 3 to the 2/4 Dryad)", r == [[], []] and on == ['Dryad of the Ilysian Grove'], f'{r} {on}')
        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
n = len(results); k = sum(1 for _, ok in results if ok)
print(f'ALL PASS ({k}/{n})' if k == n else f'SOME FAILED ({n-k}/{n})')
