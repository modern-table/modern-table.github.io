"""v5.60: spells that read the colors spent on them (Firespout, Wistfulness): the payment window shows what is being spent instead of a hybrid choice,
spends every color they read when it can, and asks only when the pool allows more than one result. Practice game, baked card data."""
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
        SETUP = """(k, lands) => { RESET(); S.autoPay=true; window.A=PM('ragavan, nimble pilferer',{o:oppId()}); window.B=PM('valgavoth, terror eater'); window.F=HD(k); render(); }"""
        POOL = "m => { Object.assign(G.me.mana, m); changed(); render(); if(PAY) paintPay(); }"
        panel = lambda: p.evaluate("() => $('#payPanel').hidden ? '' : $('#payPanel').innerText.replace(/\\s+/g,' ')")
        wants = lambda: p.evaluate("() => [...document.querySelectorAll('#payPanel [data-pay^=\"want:\"]')].map(b=>b.dataset.pay.slice(5)+(b.classList.contains('on')?'*':''))")
        click = lambda k: (p.locator(f'#payPanel [data-pay="{k}"]').click(), p.wait_for_timeout(300))
        def start(k='firespout', pool=None):
            p.evaluate(SETUP, k)
            if pool: p.evaluate(POOL, pool)
            p.evaluate("() => playFromHand(F.id)"); p.wait_for_timeout(500)
        def result():
            p.evaluate("() => TOP()"); p.wait_for_timeout(700)
            return p.evaluate("() => [G.opp.bf.some(x=>x.id===A.id), B.dmg||0]")   # Ragavan (ground) alive, damage on Valgavoth (flyer)

        # ---- the reported case: nothing in the pool, then red and green tapped
        start(); t = panel()
        check('Firespout: no "pay with" choice in the window', 'Cast Firespout' in t and 'pay with' not in t and p.locator('#payPanel [data-pay^="ch:"]').count()==0, t)
        check('it says the mana decides, nothing spent yet', 'decides what it does' in t and t.count('not yet')==2, t)
        p.evaluate(POOL, {'R':1}); t = panel()
        check('one red tapped: red marked, green not yet', t.count('✓')==1 and t.count('not yet')==1, t)
        p.evaluate(POOL, {'R':1,'G':2}); t = panel()
        check('{R}{G}{G}: both marked, nothing to choose', t.count('✓')==2 and wants()==[], t)
        click('pay'); check('both recorded', p.evaluate("() => F.sp1")==['R','G'])
        r = result(); check('both halves happen: the ground creature dies and the flyer takes 3', r==[False,3], str(r))

        # ---- exact mana already in the pool: cast at once
        start(pool={'R':1,'G':1,'C':1}); check('exact {C}{R}{G} in the pool: no window, both recorded', panel()=='' and p.evaluate("() => F.sp1")==['R','G'])
        start(pool={'R':3}); check('{R}{R}{R}: no window, red only', panel()=='' and p.evaluate("() => F.sp1")==['R'])
        r = result(); check('red only: the flyer is untouched', r==[False,0], str(r))
        start(pool={'G':1,'C':2}); r = result(); check('green only: the ground creature lives', r==[True,3], str(r))

        # ---- more mana than it costs: both by default, the player may pick
        start(pool={'R':1,'G':1,'C':2}); check('{C}{C}{R}{G}: asks, both picked by default', wants()==['RG*','R','G'], str(wants())+panel())
        p.screenshot(path='/tmp/after.png')
        click('pay'); check('default spends both, one {C} left', p.evaluate("() => [F.sp1.join(''), G.me.mana.R, G.me.mana.G, G.me.mana.C]")==['RG',0,0,1])
        start(pool={'R':1,'G':1,'C':2}); click('want:G'); check('picking {G} only moves the mark', wants()==['RG','R','G*'], str(wants()))
        click('pay'); check('{G} only: the red stays in the pool', p.evaluate("() => [F.sp1.join(''), G.me.mana.R, G.me.mana.G, G.me.mana.C]")==['G',1,0,0])
        start(); p.evaluate(POOL, {'R':1,'G':1,'W':3}); click('pay')
        check('three white floating: both colors are still spent', p.evaluate("() => F.sp1.join('')")=='RG')

        # ---- two of a color (Wistfulness, {3}{G/U}{G/U}; evoke {G/U}{G/U})
        start('wistfulness'); p.evaluate(POOL, {'G':2,'U':2,'C':1}); t = panel()
        check('Wistfulness {G}{G}{U}{U}{C}: both marked, no hybrid rows', t.count('✓')==2 and 'pay with' not in t and wants()==[], t)
        click('pay'); check('both conditions recorded', p.evaluate("() => (F.spent||[]).slice().sort().join('')")=='GU')
        start('wistfulness'); p.evaluate(POOL, {'G':2,'U':2,'C':3})
        check('two extra {C}: both by default, every result offered', wants()==['GU*','G','U','']  , str(wants()))
        click('pay'); check('both spent', p.evaluate("() => (F.spent||[]).slice().sort().join('')")=='GU')
        start('wistfulness'); p.evaluate(POOL, {'G':2,'U':2}); p.locator('#payPanel [data-pay^="alt:"]').first.click(); p.wait_for_timeout(400)
        check('evoke with {G}{G}{U}{U}: asks which pair', sorted(x.strip('*') for x in wants())==['','G','U'], str(wants())+panel())
        click('want:U'); click('pay'); check('{U}{U} spent, {G}{G} stays', p.evaluate("() => [(F.spent||[]).join(''), G.me.mana.G, G.me.mana.U]")==['U',2,0])

        # ---- other hybrid spells keep their row
        k = p.evaluate("() => { for(const [k,d] of Object.entries(BAKED)){ if(/^\\{[WUBRG]\\/[WUBRG]\\}/.test(d.mana_cost||d.mc||'') && !/was spent/.test(d.oracle_text||d.o||'') && /Creature/.test(d.type_line||d.t||'') && !k.startsWith('id:')) return k; } return null; }")
        if k:
            p.evaluate(SETUP, k); r = p.evaluate("() => { const c=F; payFor(['1','R/G'],{spell:true,card:c,id:c.id,from:'hand'},{title:'x',verb:'cast',done:()=>{}}); return $('#payPanel').querySelectorAll('[data-pay^=\"ch:\"]').length; }")
            check('a hybrid spell that reads no colors keeps its choice ('+k+')', r==2, str(r)); p.evaluate("() => closePay()")
        check('no page errors', not errs, str(errs))
        b.close()
finally:
    srv.kill()
ok = sum(1 for _, c in results if c)
print(f"{'ALL PASS' if ok==len(results) else 'SOME FAILED'} ({ok}/{len(results)})")
sys.exit(0 if ok==len(results) else 1)
