"""v5.55 at a table with a friend (two browsers, a local PeerServer): Master of Barbs sees the friend's own painland and their own effects damage them
(message ncd) and my damage to them once, Gev's counter once the friend's life has dropped, and triggers with a lone "target opponent"
(Iridescent Vinelasher, Hired Claw) targeting the friend by themselves and resolving after their OK."""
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
        await me.evaluate(PUT, ['bf', ['master of barbs']]); await fr.evaluate(PUT, ['bf', ['shivan reef']]); await me.wait_for_timeout(700)
        await fr.evaluate("()=>{ const l=G.me.bf[0]; useAbility(l, manaAbilities(l).find(x=>x.dmg)); changed(); }"); await me.wait_for_timeout(700)
        s = await me.evaluate(STK); check("the friend's painland damages them: one Master of Barbs trigger on my stack", s == ['Master of Barbs: trigger'], s)
        check('…and their life drop counts as life lost this turn', await me.evaluate("()=>G.oppLost===G.turn.n && G.opp.life===19"), await me.evaluate("()=>[G.oppLost,G.turn.n,G.opp.life]"))
        await me.evaluate(CLR); await me.evaluate("()=>dealDamage(oppId(),2,'Test')"); await me.wait_for_timeout(900)
        s = await me.evaluate(STK); check('my damage to them: one trigger, not two', s == ['Master of Barbs: trigger'] and await fr.evaluate("()=>G.me.life") == 17, s)
        await me.evaluate(CLR); await fr.evaluate("()=>dealDamage(G.myId,1,'Their own effect')"); await me.wait_for_timeout(700)
        s = await me.evaluate(STK); check('their own effect damages them: one trigger', s == ['Master of Barbs: trigger'], s)
        check('nothing on their stack', await fr.evaluate(STK) == [])
        await me.evaluate(CLR); await me.evaluate("()=>{ G.me.bf=[]; changed(); }")
        await me.evaluate(PUT, ['bf', ['gev, scaled scorch']])
        r = await me.evaluate("()=>{ const c=mk(keyOf('hired claw')); G.me.hand.push(c); move(c.id,'bf',{silent:true}); if(!c.c) entered(c); changed(); return c.c||0; }")
        check('Gev: a creature entering gets its counter', r == 1, r)
        await me.wait_for_timeout(500); check('…and the friend sees it', await fr.evaluate("()=>{ const c=G.opp.bf.find(x=>/claw/.test(x.k||'')); return c && c.c; }") == 1)
        # landfall at a real table: the arrow goes by itself, the friend OKs, it resolves
        await me.evaluate("()=>{ G.me.bf=[]; G.me.st=[]; G.me.lp=null; changed(); }"); await me.evaluate(PUT, ['bf', ['iridescent vinelasher']]); await me.evaluate(PUT, ['hand', ['mountain']])
        life = await fr.evaluate("()=>G.me.life")
        await me.evaluate("()=>playFromHand(G.me.hand[0].id)"); await me.wait_for_timeout(900)
        r = await me.evaluate("()=>[G.me.st.length, G.mode, G.me.arrows.filter(x=>x.b===oppId()).length]"); check('Iridescent Vinelasher: its trigger targets the friend by itself', r == [1, None, 1], r)
        check('…the friend sees the trigger and its arrow', await fr.evaluate("()=>(G.opp.st||[]).length===1 && (G.opp.arrows||[]).some(x=>x.b===G.myId)"))
        for _ in range(4):
            await PT.settle(a, b); await me.wait_for_timeout(500)
            if not await me.evaluate("()=>G.me.st.length"): break
            await me.evaluate("()=>{ const s=G.me.st; if(s.length) resolve(s[s.length-1].id); }")
        await me.wait_for_timeout(600); l2 = await fr.evaluate("()=>G.me.life"); check('…and deals 1 after their OK', l2 == life-1, [life, l2])
        check('no page errors', not env.errors, env.errors[:3])
    finally:
        await env.stop() if hasattr(env, 'stop') else await env.close()

asyncio.run(main())
bad = res.count(False)
print(f"\n{'ALL PASS' if not bad else 'SOME FAILED'} ({len(res)-bad}/{len(res)})")
sys.exit(1 if bad else 0)
