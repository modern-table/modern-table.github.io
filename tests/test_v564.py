"""v5.64: opening-hand reveals (Chancellor of the Tangle, Providence) in the order a real game has: who goes first is chosen, THEN hands are drawn and kept,
THEN the card is revealed in the Pregame actions window. A practice game by its real buttons, and a table with a friend (two browsers, a local PeerServer)."""
import asyncio, os, sys
ROOT = os.environ.get('MT_ROOT') or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import priority_test as PT
res = []
def check(n, c, e=''): res.append(bool(c)); print('PASS' if c else 'FAIL', n, '' if c else e, flush=True)
STK = "()=>G.me.st.map(x=>x.cu ? x.cu.o : cdata(x).n)"
def hand(*ks): return "()=>{ const d0=drawOpening; drawOpening=()=>{ d0(); const ks=%s; ks.forEach((k,i)=>{ G.me.hand[i]=mk(keyOf(k)); }); changed(); }; }" % list(ks)
F = '#banner [data-first="%s"]'

async def reveal(p):
    await p.wait_for_selector('#pgList [data-pg="rv"]', timeout=8000)
    while await p.locator('#pgList [data-pg="rv"]:not([disabled])').count():
        await p.locator('#pgList [data-pg="rv"]:not([disabled])').first.click(); await p.wait_for_timeout(100)

async def practice(env, *ks):
    p = await env.ctx('solo')
    await p.goto(env.url()); await p.click('#soloBtn'); await PT.pick_deck(p, 0); await p.wait_for_timeout(500)
    bt = p.get_by_role('button', name='Random deck')
    if await bt.count(): await bt.first.click(); await p.wait_for_timeout(600)
    await p.evaluate(hand(*ks))
    for _ in range(12):
        b = await PT.banner_btns(p)
        k = next((x for x in ('nocomp', 'play', 'deal', 'keep') if x in b), None)
        if not k: break
        await p.click(F % k); await p.wait_for_timeout(200)
        if k == 'keep': break
    await reveal(p)
    return p

async def main():
    env = await PT.Env().start()
    try:
        # ---- practice
        p = await practice(env, 'chancellor of the tangle')
        check('practice: nothing while the Pregame actions window is open', await p.evaluate(STK) == [], await p.evaluate(STK))
        await p.locator('#modal footer button.go').click(); await p.wait_for_timeout(400)
        s = await p.evaluate("()=>[G.turn.n, G.turn.phase, G.me.st.map(x=>x.cu&&x.cu.o)]")
        check('practice: turn 1, first main phase: the {G} trigger is on the stack', s == [1, 2, ['Add {G}.']], s)
        r = await p.evaluate("async()=>{ const s=G.me.st[0]; if(s) resolve(s.id); await new Promise(r=>setTimeout(r,400)); return [G.me.mana.G, G.me.st.length]; }")
        check('…and it adds {G}', r == [1, 0], r)
        r = await p.evaluate("()=>{ G.turn={active:G.myId, phase:2, n:2}; main1Trigs(); changed(); return G.me.st.length; }")
        check('…once: nothing more on turn 2', r == 0, r)
        await p.context.close(); env.ctxs.remove(p.context)
        p = await practice(env, 'chancellor of the tangle', 'chancellor of the tangle', 'providence')
        await p.locator('#modal header [data-x]').click(); await p.wait_for_timeout(400)
        s = await p.evaluate(STK)
        check('two Chancellors and Providence (window closed with Close): three triggers', sorted(s) == ['Add {G}.', 'Add {G}.', 'Your life total becomes 26.'], s)
        r = await p.evaluate("async()=>{ for(let i=0;i<4 && G.me.st.length;i++){ resolve(G.me.st[G.me.st.length-1].id); await new Promise(r=>setTimeout(r,300)); } return [G.me.life, G.me.mana.G]; }")
        check('…26 life and {G}{G}', r == [26, 2], r)
        await p.context.close(); env.ctxs.remove(p.context)
        # ---- a friend: the host goes first with the Tangle, the guest second with the Tangle and Providence
        a, b = await PT.seat(env)
        await a.evaluate(hand('chancellor of the tangle')); await b.evaluate(hand('chancellor of the tangle', 'providence'))
        for _ in range(100):
            if await a.evaluate("()=>!!G.me.kept") and await b.evaluate("()=>!!G.me.dealt"): break
            for q in (a, b):
                bt = await PT.banner_btns(q)
                k = 'rollboth' if 'rollboth' in bt and q is a else 'nocomp' if 'nocomp' in bt else ('play' if q is a else 'draw') if 'play' in bt else 'deal' if 'deal' in bt else 'keep' if 'keep' in bt and q is a else None
                if k: await q.click(F % k)
                await q.wait_for_timeout(120)
        await reveal(a); await a.locator('#modal footer button.go').click(); await a.wait_for_timeout(700)
        check('a friend still deciding on their hand: the trigger waits', await a.evaluate(STK) == [], await a.evaluate(STK))
        await b.wait_for_selector(F % 'keep'); await b.click(F % 'keep'); await reveal(b); await b.locator('#modal footer button.go').click(); await b.wait_for_timeout(900)
        s = await a.evaluate(STK); check('both hands kept: my {G} trigger on turn 1', s == ['Add {G}.'], s)
        s = await b.evaluate(STK); check("going second: Providence at the first upkeep, the Tangle not yet", s == ['Your life total becomes 26.'], s)
        for _ in range(6):
            await PT.settle(a, b); await a.wait_for_timeout(300)
            for q in (a, b): await q.evaluate("()=>{ const s=G.me.st[G.me.st.length-1]; if(s) resolve(s.id); }")
            await a.wait_for_timeout(300)
            if not await a.evaluate("()=>G.me.st.length+G.opp.st.length"): break
        r = [await a.evaluate("()=>G.me.mana.G"), await b.evaluate("()=>[G.me.life, G.me.mana.G]")]
        check("after the OKs: {G} for me, 26 life for the friend", r == [1, [26, 0]], r)
        await a.evaluate("()=>setTurn({active:oppId(), phase:0, n:2})"); await b.wait_for_timeout(500); await b.evaluate("()=>changed()"); await b.wait_for_timeout(200)
        s0 = await b.evaluate(STK)
        await b.evaluate("()=>setTurn({active:G.myId, phase:2, n:2})"); await b.wait_for_timeout(500); s = await b.evaluate(STK)
        check("the friend's own first main phase: their {G}, not in the upkeep", s0 == [] and s == ['Add {G}.'], [s0, s])
        check('no page errors', not env.errors, env.errors[:3])
    except Exception as e:
        check('the run finished', False, repr(e)[:300])
    finally:
        await env.stop()

asyncio.run(main())
bad = res.count(False)
print(f"\n{'ALL PASS' if not bad else 'SOME FAILED'} ({len(res)-bad}/{len(res)})")
sys.exit(1 if bad else 0)
