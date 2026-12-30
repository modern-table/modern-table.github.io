"""v5.66: a creature that can't attack (Ketramose under seven cards in exile, Ensnaring Bridge, "can't attack this turn") is left out of Attack with all
and asked about when chosen by hand. Practice game, baked card data."""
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
  G.opp.bf=[]; G.opp.st=[]; G.opp.ex=[]; G.opp.gy=[]; G.opp.arrows=[]; G.opp.life=20; G.turn={active:G.myId, phase:2, n:3}; G.mode=null; G.trigHold=null; G.ordHold=null; G.me.lp=null; G.me.lpx=null; delete G.me.pgRv; delete G.me.myDied; delete G.me.ncdT; delete G.me.peL; G.oppLost=null; G.oppLastLife=20; G.me.atkC=0; G.me.atkNT=0; G.atkSel=null; G.tqLast=null; G.me.ph=[]; G.me.cast=null; G.revN=0;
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
        check('Practice has a deck (needed for the "each player" checks)', p.evaluate("() => !!(G.opp && G.opp.deckSpec)"))
        J = lambda js: p.evaluate("async () => { RESET(); " + js + " }")
        p.evaluate(r"""() => { window.EX=(m,o)=>{ for(let i=0;i<m;i++) G.me.ex.push(mk(keyOf('forest'))); for(let i=0;i<(o||0);i++) G.opp.ex.push(mk(keyOf('forest'),{o:oppId()})); };
            window.CMB=()=>{ G.turn={active:G.myId, phase:3, n:3}; render(); }; window.AK=k=>{ const b=document.querySelector('#atkBar [data-ak="'+k+'"]'); if(b) b.click(); return !!b; };
            window.ASK=()=>/can't attack/.test(MODAL()); window.K='ketramose, the new dawn'; }""")

        r = J("const c=PM(K), t=PM('primeval titan'); CMB(); AK('all'); await W(150); const s=[...G.atkSel]; AK('go'); await W(400); return [s.includes(c.id), s.includes(t.id), !!c.atk, !!t.atk];")
        check('Attack with all, nothing in exile: Ketramose left out, Titan attacks', r == [False, True, False, True], str(r))
        def pick():
            cid = J("const c=PM(K); PM('primeval titan'); CMB(); return c.id;")
            p.click('#atkBar [data-ak="choose"]'); p.wait_for_timeout(700); p.click(f'#myFront [data-id="{cid}"]'); p.wait_for_timeout(300); return cid
        def btn(rx): p.evaluate("rx => { BTN(rx); }", rx); p.wait_for_timeout(300)
        cid = pick()
        r = p.evaluate("id => [ASK(), MODAL().includes('there are 0'), !!G.atkSel && G.atkSel.has(id)]", cid)
        btn('^Don'); r += p.evaluate("id => [G.atkSel.has(id), !!find(id).c.atk, !!find(id).c.tap]", cid)
        check('a real click on it asks and gives the count; Don\'t attack leaves it out', r == [True, True, False, False, False, False], str(r))
        cid = pick(); btn('anyway')
        r = [p.evaluate("id => G.atkSel.has(id)", cid)]; p.click('#atkBar [data-ak="go"]'); p.wait_for_timeout(500)
        r += p.evaluate("id => [!!find(id).c.atk, ASK(), LOG(8).includes('anyway, although')]", cid)
        check('Attack anyway: attacks, asked once, logged', r == [True, True, False, True], str(r))
        r = J("const c=PM(K); CMB(); attack(c.id, false); await W(150); const a=[ASK(), !!c.atk, !!c.tap]; BTN('anyway'); await W(200); return [a, !!c.atk, !!c.tap];")
        check('the A key / menu Attack asks before anything happens', r == [[True, False, False], True, True], str(r))
        r = J("const c=PM(K); EX(3,3); CMB(); const a=[canAttackNow(c), document.querySelector('#atkBar').innerText]; EX(0,1); render(); AK('all'); await W(150); const s=G.atkSel.has(c.id); AK('go'); await W(400); return [a[0], /No creature can attack/i.test(a[1]), s, !!c.atk, ASK()];")
        check('six in exile: can\'t; a seventh (both exiles counted): attacks with no question', r == [False, True, True, True, False], str(r))
        r = J("PM('ensnaring bridge'); const t=PM('primeval titan'); CMB(); const a=canAttackNow(t); for(let i=0;i<6;i++) HD('forest'); render(); return [a, canAttackNow(t)];")
        check('Ensnaring Bridge: held back with no hand, free with six cards', r == [False, True], str(r))
        r = J("const t=PM('primeval titan'); t.noAtk=3; CMB(); const a=canAttackNow(t); G.turn.n=5; return [a, canAttackNow(t)];")
        check('"can\'t attack this turn" ends with the turn', r == [False, True], str(r))
        r = J("const a={c:mk(keyOf('primeval titan'),{o:oppId()})}; G.opp.bf.push(a.c); const c=PM(K); const x=blockIssues(c, a.c).join(); EX(7); return [/can't block unless/.test(x), blockIssues(c, a.c).some(y=>/in exile/.test(y))];")
        check('blocking follows the same count', r == [True, False], str(r))
        r = J("const c=PM(K,{o:oppId()}); G.turn={active:oppId(), phase:3, n:4}; render(); const a=pAttackers().length; patkClick(c.id); await W(150); const q=[ASK(), G.patk.has(c.id)]; BTN('^Don'); EX(7); return [a, q, pAttackers().length];")
        check('Practice\'s Ketramose: the same rule', r == [0, [True, False], 1], str(r))
        r = p.evaluate("() => NEWS.some(n=>n[0]==='v5.66')")
        check('v5.66 has its What\'s new line', r)
        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
fails = [n for n, ok in results if not ok]
print(f"\n{'ALL PASS' if not fails else 'SOME FAILED'} ({len(results)-len(fails)}/{len(results)})")
sys.exit(1 if fails else 0)
