"""v5.65 at a table with a friend (two browsers, a local PeerServer): day and night agree on both pages and are judged by the page whose turn begins,
Endbringer untaps as the friend's turn starts, Graveyard Trespasser's ward asks the friend for a card, Marwyn's lands can't be targeted by them,
and The Meathook Massacre sees a creature of the friend's die."""
import asyncio, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import priority_test as PT
res = []
def check(n, c, e=''): res.append(bool(c)); print('PASS' if c else 'FAIL', n, '' if c else e)
PUT = "([z, ks]) => { for(const k of ks){ const c=mk(keyOf(k)); c.sick=false; G.me[z].push(c); } changed(); }"
STK = "()=>G.me.st.map(x=>x.cu ? x.cu.n : cdata(x).n)"
CLR = "()=>{ G.me.st=[]; G.me.arrows=[]; G.mode=null; changed(); }"

async def main():
    env = await PT.Env().start()
    try:
        a, b = await PT.table(env)
        await PT.settle(a, b)
        # whoever's turn it is plays the Lizards
        me, fr = (a, b) if await a.evaluate("()=>G.turn.active===G.myId") else (b, a)
        for p in (me, fr): await p.evaluate("()=>{ G.me.hand=[]; G.me.bf=[]; G.me.st=[]; G.me.arrows=[]; changed(); }")
        await me.evaluate("()=>{ G.turn.phase=2; G.oppLost=null; sendTurn && sendTurn(); }") if await me.evaluate("()=>typeof sendTurn==='function'") else await me.evaluate("()=>{ G.turn.phase=2; G.oppLost=null; send({t:'turn', turn:G.turn}); }")
        NX = "()=>{ G.turn=Object.assign({}, G.turn, {active:G.myId, phase:0, n:G.turn.n+1}); startMyTurn(); }"
        TR = "()=>[dayNow(), document.querySelector('.tld').textContent]"
        await me.evaluate("()=>{ G.me.cast={n:0,is:0}; }"); await fr.evaluate("()=>{ G.me.cast={n:0,is:0}; }")
        await me.evaluate(PUT, ['bf', ['graveyard trespasser', 'endbringer']]); await me.wait_for_timeout(700)
        check('a daybound card makes it day on both pages', [await me.evaluate(TR), await fr.evaluate(TR)] == [['day', '☀ Day']]*2, [await me.evaluate(TR), await fr.evaluate(TR)])
        await me.evaluate("()=>{ G.me.bf[1].tap=true; changed(); }"); await me.wait_for_timeout(500)
        await fr.evaluate(NX); await me.wait_for_timeout(1000)
        r = [await me.evaluate(TR), await fr.evaluate(TR), await me.evaluate("()=>[!!G.me.bf[0].flip, G.me.bf[1].tap]"), await fr.evaluate("()=>!!G.opp.bf[0].flip")]
        check("I cast nothing: the friend's turn begins at night, my card turns over, my Endbringer untaps", r == [['night', '☾ Night'], ['night', '☾ Night'], [True, False], True], r)
        await fr.evaluate("()=>{ G.me.cast={n:2,is:0}; changed(); }"); await me.wait_for_timeout(600)
        await me.evaluate(NX); await me.wait_for_timeout(1000)
        r = [await me.evaluate(TR), await fr.evaluate(TR), await me.evaluate("()=>!!G.me.bf[0].flip"), await fr.evaluate("()=>!!G.opp.bf[0].flip")]
        check('the friend cast two spells: my turn begins at day', r == [['day', '☀ Day'], ['day', '☀ Day'], False, False], r)
        # ward: the friend's spell at my Trespasser
        await fr.evaluate("()=>{ G.me.hand=[]; const h=mk(keyOf('forest')); G.me.hand.push(h); const b=mk(keyOf('lightning bolt')); G.me.st.push(b); G.me.arrows.push({a:b.id, b:G.opp.bf[0].id}); changed(); }"); await me.wait_for_timeout(1000)
        s = await me.evaluate("()=>G.me.st.map(x=>x.cu.o)"); check("ward goes on my stack when the friend's spell targets it", len(s) == 1 and 'discards a card' in s[0], s)
        for _ in range(4):
            if not await me.evaluate("()=>G.me.st.length"): break
            await PT.settle(a, b); await me.wait_for_timeout(500); await me.evaluate("()=>{ const s=G.me.st; if(s.length) resolve(s[s.length-1].id); }"); await me.wait_for_timeout(400)
        await fr.wait_for_timeout(500)
        t = await fr.evaluate("()=>{ const t=document.querySelector('#modal').innerText; const b=[...document.querySelectorAll('#modal button')].find(b=>/^Discard a card/i.test(b.textContent)); if(b) b.click(); return t; }"); await fr.wait_for_timeout(400)
        await fr.evaluate("()=>{ document.querySelector('#modal .card[data-id]').click(); [...document.querySelectorAll('#modal button')].find(b=>/^Discard/i.test(b.textContent)).click(); }"); await fr.wait_for_timeout(600)
        r = await fr.evaluate("()=>[G.me.hand.length, G.me.gy.some(x=>x.k==='forest'), G.log.some(x=>/paid the ward cost, so .*isn't countered/.test(x.text||''))]"); check('the friend discards a card and the spell isn\'t countered', 'discard a card' in t.lower() and r == [0, True, True], [t, r])
        await fr.evaluate(CLR); await me.evaluate(CLR); await me.evaluate("()=>{ G.me.bf=[]; changed(); }")
        await me.evaluate(PUT, ['bf', ['marwyn, the preserver', 'forest']]); await me.wait_for_timeout(600)
        r = await fr.evaluate("()=>{ const s=mk(keyOf('molten rain')); G.me.st.push(s); const ok=tgtCheck(tgtSpec(s,0), G.opp.bf.find(x=>x.k==='forest').id); G.me.st=[]; return ok; }"); check("Marwyn: the friend can't target my land", r.get('ok') is False and 'Marwyn' in r.get('why', ''), r)
        await me.evaluate("()=>{ G.me.bf=[]; changed(); }"); await me.evaluate(PUT, ['bf', ['the meathook massacre']]); await fr.evaluate(PUT, ['bf', ['endbringer']]); await me.wait_for_timeout(500)
        await fr.evaluate("()=>{ move(G.me.bf.find(x=>x.k==='endbringer').id,'gy'); changed(); }"); await me.wait_for_timeout(800)
        s = await me.evaluate("()=>G.me.st.map(x=>x.cu.o)"); check("Meathook: the friend's creature dying gives me one life trigger", s == ['You gain 1 life.'], s)
        check('no page errors', not env.errors, env.errors[:3])
    finally:
        await env.stop() if hasattr(env, 'stop') else await env.close()

asyncio.run(main())
bad = res.count(False)
print(f"\n{'ALL PASS' if not bad else 'SOME FAILED'} ({len(res)-bad}/{len(res)})")
sys.exit(1 if bad else 0)
