"""v5.48 (the maintainer, 2026-11-30): Basking Broodscale and Malevolent Rumble are banned in Modern, effective today.
The Modern banned list now lives in src/banned.txt and is built into the page as BANNED: build.py leaves out tournament decks running a
banned card, the deck editor refuses to add one, and Play this deck asks first (Go back and fix it / I'm playtesting), the playtest note
naming the banned cards. Draft and cube decks (exact printings) are never judged by it."""
import json, os, socket, subprocess, sys, time
from playwright.sync_api import sync_playwright
ROOT = os.environ.get('MT_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def _free_port():
    s = socket.socket(); s.bind(('127.0.0.1', 0)); p = s.getsockname()[1]; s.close(); return p
PORT = _free_port()
srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(0.8); res = []
def check(n, c, e=''): res.append(bool(c)); print('PASS' if c else 'FAIL', n, e)
SVG = '<svg xmlns="http://www.w3.org/2000/svg" width="488" height="680"><rect width="488" height="680" rx="24" fill="#3b4a3f"/></svg>'
def block(ctx):
    ctx.route('**/cards.scryfall.io/**', lambda r: r.fulfill(status=200, content_type='image/svg+xml', body=SVG))
    for h in ['**/svgs.scryfall.io/**', '**/backs.scryfall.io/**', '**/fonts.googleapis.com/**', '**/fonts.gstatic.com/**', '**/gc.zgo.at/**', '**/*.metered.live/**', '**/*.workers.dev/**']: ctx.route(h, lambda r: r.abort())
    ctx.route('**/api.scryfall.com/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"data":[]}'))
J = lambda p, js, *a: p.evaluate(js, *a)
BROOD = "{main:[['Basking Broodscale',4],['Malevolent Rumble',4],['Forest',52]], side:[['Pithing Needle',3]], art:{}}"
try:
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport={'width': 1500, 'height': 900}); block(ctx); p = ctx.new_page()
        errs = []; p.on('pageerror', lambda e: errs.append(str(e)))
        p.goto(f'http://127.0.0.1:{PORT}/?r=s'); p.wait_for_timeout(1000)
        J(p, "() => { const s=document.getElementById('spl'); if(s) s.remove(); }")
        p.wait_for_selector('.drow', timeout=15000)
        check('both new bans are on the built-in list', J(p, "() => isBanned('Basking Broodscale') && isBanned('malevolent rumble') && BANNED.size >= 54"))
        check('cards not on the list are fine', J(p, "() => !isBanned('Lightning Bolt') && !isBanned('Ancient Stirrings') && !isBanned('')"))
        bad = J(p, "() => BUILTIN.filter(d => [...d.main, ...d.side].some(([n]) => isBanned(n))).map(d => d.arch+' / '+d.pilot)")
        check('no built-in tournament deck runs a banned card', not bad, bad)
        w = J(p, f"() => deckIssues({BROOD})")
        check('a 60-card deck with them is flagged, naming both', len(w) == 1 and 'Basking Broodscale' in w[0] and 'Malevolent Rumble' in w[0] and w[0].startswith('banned cards'), w)
        check('a draft deck with exact printings is not judged by the list', J(p, "() => deckIssues({main:[['Ponder',1],['Island',39]], side:[], art:{ponder:'id:x'}}).length") == 0)
        check('the editor refuses a banned card even when Scryfall still says legal', J(p, "() => edBad({n:'Malevolent Rumble', lg:'legal'}, 'Malevolent Rumble') && edLg(null, 'Basking Broodscale') === 'banned'"))
        check('and still lets a legal one through', J(p, "() => !edBad({n:'Lightning Bolt', lg:'legal'}, 'Lightning Bolt')"))
        # Play this deck asks first
        J(p, f"() => playDeck({BROOD}, 'Old Broodscale', null, null, null)"); p.wait_for_timeout(400)
        m = J(p, "() => { const s=document.querySelector('#modal'); return s ? s.innerText : ''; }")
        check("Play this deck asks: this deck isn't tournament legal", "isn't tournament legal" in m and 'Basking Broodscale' in m and 'no cards banned in Modern' in m, m[:300])
        p.get_by_role('button', name="I'm playtesting").click(); p.wait_for_timeout(1500)
        pt = J(p, "() => G.me.ptest || ''")
        check("I'm playtesting plays it, the note naming the banned cards", 'Basking Broodscale' in pt and J(p, "() => !!document.querySelector('#table') && getComputedStyle(document.querySelector('#table')).display !== 'none'"), pt)
        # the editor's tally says so
        J(p, f"() => {{ showDecks && showDecks(); editDeck({{d:{BROOD}, name:'Old Broodscale', kind:'paste'}}); }}"); p.wait_for_timeout(500)
        t = J(p, "() => (document.querySelector('#edTally')||{}).innerText || ''")
        check('the deck editor shows the banned cards in its tally', 'Banned cards (Basking Broodscale, Malevolent Rumble)' in t, t)
        check('NEWS has the line', J(p, "() => NEWS.some(n=>n[0]==='v5.48' && /Basking Broodscale/.test(n[2]))"))
        check('no page errors', not errs, errs)
        br.close()
    gd = json.load(open(os.path.join(ROOT, 'night', 'decks.json'), encoding='utf-8')) if os.path.exists(os.path.join(ROOT, 'night', 'decks.json')) else []
    check("Game Night's decks have none either", not any(n in ('Basking Broodscale', 'Malevolent Rumble') for d in gd for n, _ in d['main'] + d['side']))
finally:
    srv.terminate()
print(('ALL PASS' if all(res) else 'SOME FAILED') + f' ({sum(res)}/{len(res)})')
sys.exit(0 if all(res) else 1)
