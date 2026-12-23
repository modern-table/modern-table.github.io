"""v5.62: with more mana in the pool than the cost, the payment window asks which mana stays (a Titan player's floating red for Hanweir Battlements),
only when there is a choice, with a setting to turn it off. Practice game, baked card data; the phone's window fits."""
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
        START = """([k, m, set]) => { RESET(); S.autoPay=true; S.payKeep=set; G.paySel=null; window.F=HD(k); Object.assign(G.me.mana, m); render(); playFromHand(F.id); }"""
        def start(k, m, keep=True): p.evaluate(START, [k, m, keep]); p.wait_for_timeout(500)
        shown = lambda: p.evaluate("() => !$('#payPanel').hidden")
        row = lambda: p.evaluate("() => [...document.querySelectorAll('#payPanel [data-pay^=\"kp:\"]')].map(b=>b.dataset.pay.split(':')[1]+(b.classList.contains('on')?'*':b.disabled?'-':'')).join(' ')")
        def keep(k): p.locator(f'#payPanel [data-pay="kp:{k}:0"]:not([disabled])').first.click(); p.wait_for_timeout(150)
        def pay(): p.locator('#payPanel [data-pay="pay"]').click(); p.wait_for_timeout(350)
        left = lambda: p.evaluate("() => MANA.filter(k=>G.me.mana[k]).map(k=>k+G.me.mana[k]).join(' ')")
        z = lambda: p.evaluate("() => find(F.id).z")

        # ---- the reported case: Primeval Titan {4}{G}{G}
        start('primeval titan', {'G':3,'R':3,'C':1})
        check('Titan with one mana too many: asks, not cast yet', shown() and z()=='hand', row())
        check('the greens the cost needs can\'t be kept', row().count('G')==3 and '*' in row(), row())
        if 'R*' not in row(): keep('R')
        check('red is kept', 'R*' in row() and row().count('*')==1, row()); p.screenshot(path='/tmp/keep.png')
        pay(); check('the Titan is cast and {R} still floats', z()=='st' and left()=='R1', left())
        start('primeval titan', {'G':3,'R':3,'C':1}); keep('C'); check('keeping the colorless instead moves the mark', 'C*' in row() and row().count('*')==1, row())
        keep('R'); check('...and back to red', 'R*' in row() and row().count('*')==1, row())
        pay(); check('the last click counts', left()=='R1', left())
        start('primeval titan', {'G':6,'R':1,'C':1}); keep('C') if 'C*' not in row() else None; keep('R') if 'R*' not in row() else None
        check('two left over: both picks stay', row().count('*')==2 and 'R*' in row() and 'C*' in row(), row())
        pay(); check('{R}{C} float', left()=='R1 C1', left())

        # ---- no choice, no window
        start('primeval titan', {'G':4,'R':2}); check('exact mana: cast at once', z()=='st' and not shown() and left()=='')
        start('primeval titan', {'G':8}); check('all green: cast at once', z()=='st' and left()=='G2', left())
        start('lightning bolt', {'R':1,'G':2}); check('Lightning Bolt with one red: cast at once', z()=='st' and left()=='G2', left())

        # ---- the setting
        start('primeval titan', {'G':3,'R':3,'C':1}, False); check('Settings, Don\'t ask: pays by itself as before', z()=='st' and not shown())
        r = p.evaluate("() => { S.payKeep=true; const x=SETROWS.find(r=>r.k==='keep'); const a=x.get(); x.set('off'); const b=x.get(); x.set('on'); return [a,b,x.get()]; }")
        check('the setting is on by default and switches', r==['on','off','on'], str(r))

        # ---- mana tapped while the window is open; an ability; colors a spell reads
        start('primeval titan', {'G':2}); check('short: the window waits, no row yet', shown() and row()=='', row())
        p.evaluate("() => { Object.assign(G.me.mana,{G:3,R:2,C:2}); changed(); render(); paintPay(); }"); check('lands tapped past the cost: the row appears', row()!='', row())
        if 'R*' not in row(): keep('R')
        pay(); check('red kept there too', left()=='R1', left())
        p.evaluate("""() => { RESET(); S.autoPay=true; S.payKeep=true; window.B=PM('walking ballista'); B.c=1; Object.assign(G.me.mana,{R:1,G:4}); render(); activate(B.id, abilitiesOf(B)[0]); }"""); p.wait_for_timeout(400)
        if shown() and 'R*' not in row(): keep('R')
        r = row(); check('an ability with one mana over asks too', shown() and 'R*' in r, r)
        pay(); check('{R} floats after it', left()=='R1', left())
        start('firespout', {'R':1,'G':1,'C':1,'W':1}); r = row()
        check('Firespout: both colors stay needed, the extra is white or colorless', 'R-' in r and 'G-' in r and r.count('*')==1, r)
        keep('W') if 'W*' not in r else None; pay(); check('...both halves, white floats', p.evaluate("() => F.sp1.join('')")=='RG' and left()=='W1', left())
        start('mutagenic growth', {'G':1,'R':1}); r = row(); check('Phyrexian mana: keeping green never turns into paying life by itself', 'G*' not in r, r); p.evaluate("() => closePay()")
        r = p.evaluate("""() => { let bad=0, n=0; RESET(); const cs=[['1','R/G'],['2','G','G'],['3','U/R','U/R'],['2/W','1'],['4','G','G']], c=HD('primeval titan');
            for(let i=0;i<400;i++){ const m=noMana(); for(const k of MANA) m[k]=Math.floor(Math.random()*4); G.me.mana=m; for(const sy of cs){ const kp=[0,1,2].map(()=>MANA[Math.floor(Math.random()*6)]), x=payPlan(sy,{},{}), y=payPlan(sy,{},{kp}); if(!x.ok) continue; n++;
              const tot=o=>MANA.reduce((a,k)=>a+o[k],0); if(!y.ok || tot(y.pool)!==tot(x.pool) || MANA.some(k=>y.pool[k]<0 || y.pool[k]+y.cols[k]!==m[k])) bad++; } } return [bad, n>300]; }""")
        check('random pools: every kept plan pays the cost exactly', r==[0,True], str(r))
        check('no page errors', not errs, str(errs[:3]))
        # ---- the phone
        m = b.new_context(viewport={'width':844,'height':390}, has_touch=True, is_mobile=True)
        m.route('**/api.scryfall.com/**', lambda r: r.fulfill(status=200, content_type='application/json', body='{"data":[]}'))
        q = m.new_page(); q.goto(f'http://127.0.0.1:{PORT}/m/?phone=1'); q.wait_for_timeout(900)
        q.evaluate("() => begin('solo')"); q.wait_for_timeout(600)
        q.evaluate("() => { closeModal(); loadDeck(TOURS[0]); }") if q.evaluate("() => typeof TOURS!=='undefined'") else None
        r = q.evaluate("""async () => { try{ showTable(); }catch(e){} closeModal(); G.me.kept=G.me.dealt=true; S.autoPay=true; G.turn={active:G.myId,phase:2,n:3}; G.me.st=[]; const c=mk(keyOf('primeval titan')); G.me.hand=[c]; G.me.mana=Object.assign(noMana(),{G:3,R:3,C:1}); render(); castSpellNow(c.id,{}); await new Promise(r=>setTimeout(r,500));
            const e=$('#payPanel').getBoundingClientRect(), k=[...document.querySelectorAll('#payPanel [data-pay^="kp:"]')].map(x=>x.getBoundingClientRect()); return [k.length, e.top>=0 && e.bottom<=390.5, k.every(x=>x.right<=e.right && x.left>=e.left), Math.min(...k.map(x=>x.height))]; }""")
        check('phone: the row is there and the window fits', r[0]==7 and r[1] and r[2], str(r)); q.screenshot(path='/tmp/keepm.png')
        b.close()
finally:
    srv.terminate()
fails = [n for n, ok in results if not ok]
print(f"\n{'ALL PASS' if not fails else 'SOME FAILED'} ({len(results)-len(fails)}/{len(results)})")
sys.exit(1 if fails else 0)
