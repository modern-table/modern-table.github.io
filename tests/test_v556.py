"""v5.56: windows that ask something can be dragged by their title (the maintainer, 2026-12-19). The shared window (yes/no, pick, scry, search), the
payment window and the trigger-ordering panel; the next window opens where the last one was left until the turn changes; the table brightens behind a
moved window and stays unclickable; a double-click on the title puts it back; never out of reach. Real mouse drags in a practice game, then the phone page."""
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



        def box(sel): return p.evaluate("s => { const r=[...document.querySelectorAll(s)].find(e=>!e.closest('[hidden]') && e.getBoundingClientRect().width).getBoundingClientRect(); return [r.left, r.top, r.width, r.height].map(Math.round); }", sel)
        def drag(sel, dx, dy):
            x, y, w, h = box(sel); sx, sy = x+20, y+h/2
            p.mouse.move(sx, sy); p.mouse.down(); p.mouse.move(sx+dx/2, sy+dy/2, steps=4); p.mouse.move(sx+dx, sy+dy, steps=4); p.mouse.up(); p.wait_for_timeout(120)
        near = lambda a, b, t=3: abs(a-b) <= t
        bg = lambda: p.evaluate("getComputedStyle(document.querySelector('#modal')).backgroundColor")
        S, H = '#modal .sheet', '#modal .sheet>header'
        OPEN = "{ window.ANS='open'; yesNo('A question', 'Do it?', 'Yes', 'No').then(v=>{ window.ANS=v; }); }"

        # ---- the shared window
        p.evaluate("async () => { RESET(); G.turn.n=3; PM('mountain'); render(); " + OPEN + " }"); p.wait_for_timeout(200)
        a = box(S); dark = bg()
        check('a window opens in the middle, as before', near(a[0]+a[2]/2, 750) and near(a[1]+a[3]/2, 450), str(a))
        drag(H, -380, -260); c = box(S)
        check('dragging its title moves it by the same distance', near(c[0], a[0]-380) and near(c[1], a[1]-260) and c[2:] == a[2:], str([a, c]))
        check('the table brightens behind it', bg() != dark, f'{dark} {bg()}')
        check('the question is still open after the drag', p.evaluate('ANS') == 'open')
        m = p.evaluate("() => { const r=document.querySelector('#myBack .card, #myFront .card').getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]; }")
        p.mouse.click(*m); p.wait_for_timeout(150)
        check('the table behind it still takes no clicks', p.evaluate("[G.me.bf[0].tap||false, ANS]") == [False, 'open'], str(p.evaluate("[G.me.bf[0].tap, ANS]")))
        p.click('#modal footer button.go'); p.wait_for_timeout(150)
        check('its buttons work where it is', p.evaluate('ANS') is True, str(p.evaluate('ANS')))
        p.evaluate("() => " + OPEN); p.wait_for_timeout(150); d = box(S)
        check('the next window opens where the last one was left', near(d[0], c[0]) and near(d[1], c[1]) and bg() != dark, str([c, d]))
        p.evaluate("() => { G.turn.n=4; render(); }"); p.wait_for_timeout(100); d = box(S)
        check('a turn change does not move a window that is open', near(d[0], c[0]) and near(d[1], c[1]), str([c, d]))
        p.evaluate("() => { closeModal(); " + OPEN + " }"); p.wait_for_timeout(150); d = box(S)
        check('the first window of the next turn is back in the middle, the table dark', near(d[0], a[0]) and near(d[1], a[1]) and bg() == dark, str([a, d]))
        drag(H, 200, 100); x, y, w, h = box(H); p.mouse.dblclick(x+20, y+h/2); p.wait_for_timeout(200); d = box(S)
        check('a double-click on the title puts it back', near(d[0], a[0]) and near(d[1], a[1]) and bg() == dark, str([a, d]))
        p.evaluate("() => { closeModal(); " + OPEN + " }"); p.wait_for_timeout(120); d = box(S)
        check('…and the next one opens in the middle too', near(d[0], a[0]) and near(d[1], a[1]), str([a, d]))
        drag(H, 2000, 2000); d = box(S)
        check('dragged past the corner, its title stays in reach', d[0] <= 1500-100 and d[1] <= 900-40, str(d))
        p.evaluate("() => { closeModal(); " + OPEN + " }"); p.wait_for_timeout(150); d = box(S)
        check('…and the next window opens fully on screen, by that corner', near(d[0]+d[2], 1494) and near(d[1]+d[3], 894), str(d))
        p.evaluate("() => { closeModal(); modal('Cards', '<div class=\"grid\"></div>', [['OK', ()=>closeModal(), 'go']], {wide:1}); }"); p.wait_for_timeout(120)
        p.evaluate("() => { document.querySelector('#modal .grid').innerHTML='<div style=\"height:500px;width:900px\"></div>'; }"); p.wait_for_timeout(150); d = box(S)
        check('a wide window that grows after it opens stays fully on screen', d[0] >= 5 and d[1] >= 5 and d[0]+d[2] <= 1495 and d[1]+d[3] <= 895 and d[2] == 1100, str(d))
        p.set_viewport_size({'width': 1200, 'height': 700}); p.wait_for_timeout(200); d = box(S)
        check('a smaller browser window keeps it on screen', d[0] >= 5 and d[1] >= 5 and d[0]+d[2] <= 1195 and d[1]+d[3] <= 695, str(d))
        p.set_viewport_size({'width': 1500, 'height': 900}); p.wait_for_timeout(200)
        p.evaluate("() => { RESET(); G.turn.n=9; render(); window.ANS=null; ask('How many?', '1', 'Number').then(v=>{ window.ANS=v; }); }"); p.wait_for_timeout(200); p.focus('#askIn')
        drag(H, -100, 50); p.keyboard.press('Control+a'); p.keyboard.type('7'); p.click('#modal footer button.go'); p.wait_for_timeout(100)
        check('the box being typed in keeps its cursor through a drag', p.evaluate('ANS') == '7', str(p.evaluate('ANS')))

        # ---- the payment window
        p.evaluate("async () => { RESET(); S.autoPay=true; G.turn.n=11; PM('mountain'); PM('mountain'); const c=HD('flamecache gecko'); render(); castSpellNow(c.id, {}); await W(300); }"); P = '#payPanel'
        a = box(P); drag(P+'>h3', -300, -200); c = box(P)
        check('the payment window moves by its title', near(c[0], a[0]-300) and near(c[1], a[1]-200), str([a, c]))
        p.evaluate("() => { toggleTap(G.me.bf[0].id); render(); }"); p.wait_for_timeout(200); d = box(P)
        check('…and stays there while lands are tapped', near(d[0], c[0]) and near(d[1], c[1]), str([c, d]))
        p.evaluate("async () => { payAction('cancel'); await W(200); castSpellNow(G.me.hand[0].id, {}); await W(300); }"); d = box(P)
        check('the next payment this turn opens there', near(d[0], c[0]) and near(d[1], c[1]), str([c, d]))
        p.evaluate("() => { payAction('cancel'); " + OPEN + " }"); p.wait_for_timeout(150); d = box(S)
        check('moving the payment window leaves the other windows in the middle', near(d[0]+d[2]/2, 750), str(d))
        p.evaluate("async () => { closeModal(); G.turn.n=12; render(); await W(100); castSpellNow(G.me.hand[0].id, {}); await W(300); }"); d = box(P)
        check('next turn it is back above my box', near(d[0], a[0]) and near(d[1]+d[3], a[1]+a[3]), str([a, d]))
        drag(P+'>h3', -300, -200); x, y, w, h = box(P+'>h3'); p.mouse.dblclick(x+20, y+h/2); p.wait_for_timeout(150); d = box(P)
        check('…and so it is after a double-click', near(d[0], a[0]) and near(d[1]+d[3], a[1]+a[3]), str([a, d]))
        p.evaluate("() => payAction('cancel')")

        # ---- the trigger-ordering panel
        p.evaluate("""async () => { RESET(); G.turn.n=15; const tr=n=>mk(null,{cu:{n, t:'Triggered ability', o:'You gain 1 life.'}, ab:{tr:1}}); const a=tr('One'), c=tr('Two'), d=tr('Three'); G.me.st.push(a,c,d); G.ordHold={ids:new Set([a.id,c.id,d.id]), base:1, act:true}; window.TID=[a.id,c.id,d.id]; ordPanel(); await W(300); }"""); C = '#coPanel'
        a = box(C); drag(C+'>header', 40, 260); c = box(C)
        check('the trigger panel moves by its title', near(c[0], a[0]+40) and near(c[1], a[1]+260), str([a, c]))
        r = p.evaluate("() => { const q=i=>{ const r=document.querySelector(`#coTr .card[data-id=\"${TID[i]}\"]`).getBoundingClientRect(); return [r.left+12, r.top+r.height/2, r.right]; }; return [q(0), q(2)]; }")
        p.mouse.move(r[0][0], r[0][1]); p.mouse.down(); p.mouse.move(r[1][2]+30, r[0][1], steps=8); p.mouse.up(); p.wait_for_timeout(200); d = box(C)
        check('dragging a trigger still orders them, and the panel stays put', p.evaluate("CO.ord.map(x=>TID.indexOf(x.id))") == [1, 2, 0] and near(d[0], c[0]) and near(d[1], c[1]), str([p.evaluate("CO.ord.map(x=>TID.indexOf(x.id))"), c, d]))
        p.click('#coPanel [data-co="add"]'); p.wait_for_timeout(200)
        check('Add to stack works there', p.evaluate("[!CO, G.me.st.map(x=>TID.indexOf(x.id))]") == [True, [1, 2, 0]], str(p.evaluate("[!CO, G.me.st.map(x=>TID.indexOf(x.id))]")))
        check('no page errors', not errs, str(errs[:3]))

        # ---- the phone page is left alone
        if os.path.exists(os.path.join(ROOT, 'm', 'index.html')):
            c2 = b.new_context(viewport={'width': 844, 'height': 390}, is_mobile=True, has_touch=True)
            c2.route(lambda u: '127.0.0.1' not in u, lambda r: r.abort())
            q = c2.new_page(); e2 = []; q.on('pageerror', lambda e: e2.append(str(e))); q.goto(f'http://127.0.0.1:{PORT}/m/'); q.wait_for_timeout(900)
            r = q.evaluate("""() => { modal('A question', 'x', [['OK', ()=>closeModal(), 'go']]); const s=document.querySelector('#modal .sheet'), h=s.querySelector('header'), b0=s.getBoundingClientRect(); const ev=(t,x,y)=>h.dispatchEvent(new PointerEvent(t,{bubbles:true,button:0,pointerId:1,clientX:x,clientY:y})); ev('pointerdown',b0.left+20,b0.top+10); ev('pointermove',b0.left+90,b0.top+60); ev('pointerup',b0.left+90,b0.top+60); const b1=s.getBoundingClientRect(); return [Math.round(b1.left-b0.left), Math.round(b1.top-b0.top), getComputedStyle(h).cursor!=='move']; }""")
            check('on the phone, windows stay where they are', r == [0, 0, True] and not e2, str([r, e2[:2]]))
        b.close()
finally:
    srv.terminate()
fails = [n for n, ok in results if not ok]
print(f"\n{'ALL PASS' if not fails else 'SOME FAILED'} ({len(results)-len(fails)}/{len(results)})")
sys.exit(1 if fails else 0)
