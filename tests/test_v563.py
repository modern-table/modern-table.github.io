"""v5.63: Hidden Herbalists (revolt: "if a permanent left the battlefield under your control this turn"). Practice game, baked card data."""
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
  G.opp.bf=[]; G.opp.st=[]; G.opp.ex=[]; G.opp.gy=[]; G.opp.arrows=[]; G.opp.life=20; G.turn={active:G.myId, phase:2, n:3}; G.mode=null; G.trigHold=null; G.ordHold=null; G.me.lp=null; G.me.lpx=null; delete G.me.leftT; delete G.me.pgRv; delete G.me.myDied; delete G.me.ncdT; delete G.me.peL; G.oppLost=null; G.oppLastLife=20; G.me.atkC=0; G.me.atkNT=0; G.atkSel=null; G.tqLast=null; G.me.ph=[]; G.me.cast=null; G.revN=0;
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

        p.evaluate(r"""() => { window.CAST=async(k,o)=>{ const c=HD(k); render(); castSpellNow(c.id,o||{}); await W(200); resolve(c.id); await W(350); return c; };
            window.OUT=()=>[STK().length, NM('bf').includes('Hidden Herbalists'), G.me.mana.G]; }""")
        check('Hidden Herbalists is a known card (no violet ring)', p.evaluate("() => !unlearned(mk(keyOf('hidden herbalists')))"))
        r = J("await CAST('hidden herbalists'); return [...OUT(), LOG(4)];")
        check('nothing left: it enters, no trigger, no mana', r[:3] == [0, True, 0] and 'has left the battlefield this turn' in r[3], str(r))
        r = J("const f=PM('forest'); move(f.id,'gy'); await CAST('hidden herbalists'); const a=OUT(); await DRAIN(); return [a, OUT()];")
        check('a permanent left: the trigger, then {G}{G}', r == [[1, True, 0], [0, True, 2]], str(r))
        r = J("const f=PM('polluted delta'); G.me.lib.push(mk(keyOf('island'))); render(); const a=abilitiesOf(f)[0]; activate(f.id, a); await W(500); await DRAIN(); const gone=!NM('bf').includes('Polluted Delta'); closeModal(); await CAST('hidden herbalists'); await DRAIN(); return [gone, ...OUT()];")
        check('a cracked fetch land turns revolt on', r == [True, 0, True, 2], str(r))
        r = J("const f=PM('forest'); move(f.id,'gy'); await CAST('hidden herbalists'); await CAST('hidden herbalists'); await DRAIN(); return OUT();")
        check('two Herbalists: {G}{G} each', r == [0, True, 4], str(r))
        r = J("const h=PM('hidden herbalists'); move(h.id,'ex'); move(h.id,'bf'); await W(300); await DRAIN(); return OUT();")
        check('a blinked Herbalists sees itself leave', r == [0, True, 2], str(r))
        r = J("G.me.leftT=2; await CAST('hidden herbalists'); return OUT();")
        check('a permanent that left last turn does not count', r == [0, True, 0], str(r))
        r = J("const f=mk(keyOf('mountain'),{o:oppId()}); G.opp.bf.push(f); G.opp.bf=[]; send({t:'left', id:f.id}); await CAST('hidden herbalists'); return OUT();")
        check("the opponent's permanent leaving does not count", r == [0, True, 0], str(r))
        r = J("const t=mk(null,{tok:true, cu:{n:'Goblin', t:'Token Creature — Goblin', o:'', pt:'1/1'}}); G.me.bf.push(t); move(t.id,'gy'); await CAST('hidden herbalists'); await DRAIN(); return OUT();")
        check('a token leaving counts', r == [0, True, 2], str(r))
        r = J("G.me.bf=[]; const f=PM('forest'); move(f.id,'gy'); await CAST('hidden herbalists'); await DRAIN(); await CAST('burning-tree emissary'); await DRAIN(); return [G.me.mana.R, G.me.mana.G];")
        check('...then Burning-Tree Emissary on top: {R}{G} more', r == [1, 3], str(r))
        r = J("S.autoPay=true; const f=PM('forest'); move(f.id,'gy'); const h=HD('hidden herbalists'); G.me.mana.G=2; render(); playFromHand(h.id); await W(500); const paid=G.me.mana.G; await DRAIN(); return [paid, ...OUT()];")
        check('cast from the hand with auto-pay: {1}{G} spent, {G}{G} back', r == [0, 0, True, 2], str(r))
        check('no page errors', not errs, str(errs[:3]))
        b.close()
finally:
    srv.terminate()
fails = [n for n, ok in results if not ok]
print(f"\n{'ALL PASS' if not fails else 'SOME FAILED'} ({len(results)-len(fails)}/{len(results)})")
sys.exit(1 if fails else 0)
