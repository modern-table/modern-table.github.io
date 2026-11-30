"""v5.46: life gained from several sources at once is one life-gain event per source (CR 119.9, 120.3f; Reality Fracture's
ruling on Ajani Resolute: "If more than one creature you control with lifelink deals combat damage at the same time, you will
gain life that many times, and Ajani's first ability (as well as Ajani's Pridemate's ability) will trigger that many times").
The table saw only the rise of the life total between renders, so two Ocelot Prides hitting together triggered Ajani once;
and a gain in the same step as a loss (a lifelink blocker while an unblocked attacker hits) was not seen at all.
Checks: in a practice game, two Ocelot Prides (first strike, lifelink) hitting Practice put two Ajani Resolute triggers and two
Ajani's Pridemate token triggers on the stack (real Oracle text), a "for the first time each turn" line still triggers once,
resolving gives Ajani two loyalty; a single lifelinker still triggers once; at a friend's table, two lifelink blockers while an
unblocked attacker hits trigger the blocking player's Ajani twice (loyalty 2 → 4).
MT_ROOT: serve another build's folder (a worktree of the old commit) to see the checks fail there."""
import asyncio, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import priority_test as PT
ROOT = os.environ.get('MT_ROOT') or PT.ROOT
res = []
def check(n, c, e=''): res.append(bool(c)); print('PASS' if c else 'FAIL', n, '' if c else e, flush=True)

class Env(PT.Env):
    async def start(self):
        PT.ROOT = ROOT
        return await super().start()

# Oracle text from src/cards.json (Ajani Resolute, FRA; its Ajani's Pridemate token; Ocelot Pride's first line)
AJANI = "Whenever you gain life, put a loyalty counter on Ajani.\n0: You gain 1 life.\n−4: Create a 2/2 white Cat Soldier creature token named Ajani's Pridemate with \"Whenever you gain life, put a +1/+1 counter on this token.\"\n−10: You get an emblem with \"Creatures you control get +2/+2.\""
PRIDEMATE = "Whenever you gain life, put a +1/+1 counter on Ajani's Pridemate."
OCELOT = "First strike, lifelink"
FIRST = "Whenever you gain life for the first time each turn, put a +1/+1 counter on this creature."   # test-only wording check
AJ_JS = "(o)=>{ const c=mk(null,{cu:{n:'Ajani Resolute', t:'Legendary Planeswalker — Ajani', pt:'', o, img:'', cl:['W']}}); c.c=2; G.me.bf.push(c); changed(); return c.id; }"
TOKJS = "(a)=>{ const c=mk(null,{tok:true, cu:{n:a[0], t:'Token Creature — Cat Soldier', pt:a[1], o:a[2], img:'', cl:['W']}}); c.tokT=G.turn.n; G.me.bf.push(c); changed(); return c.id; }"
STK = "()=>G.me.st.map(c=>cdata(c).n)"

async def practice(env, prides):
    p = await env.ctx('solo%d' % prides)
    await p.goto(env.url()); await p.wait_for_selector('#soloBtn'); await p.click('#soloBtn')
    await PT.pick_deck(p, 0)
    bt = p.get_by_role('button', name='Random deck')
    if await bt.count(): await bt.first.click()
    await p.wait_for_timeout(800)
    await p.evaluate("()=>{ closeModal(); G.me.kept=G.me.dealt=true; takeFirst(G.myId); }"); await p.wait_for_timeout(500)
    await p.evaluate("()=>{ closeModal(); S.autoPay=false; G.turn.n=3; G.turn.active=G.myId; G.turn.phase=2; G.me.bf=[]; G.me.hand=[]; G.me.st=[]; G.me.life=20; G.opp.bf=[]; G.opp.life=20; changed(); }"); await p.wait_for_timeout(300)
    aj = await p.evaluate(AJ_JS, AJANI)
    pm = await p.evaluate(TOKJS, ["Ajani's Pridemate", '2/2', PRIDEMATE])
    ft = await p.evaluate(PT.PERM_JS, ['Test Firstgain', 'Creature — Test', '1/1', FIRST, True])
    oc = [await p.evaluate(PT.PERM_JS, ['Ocelot Pride', 'Creature — Cat', '1/1', OCELOT]) for _ in range(prides)]
    await p.wait_for_timeout(300)
    await p.evaluate("(ids)=>{ G.turn.phase=3; G.turn.cs=undefined; G.atkSel=new Set(ids); atkCommit(); }", oc); await p.wait_for_timeout(300)
    for _ in range(3):
        if await p.evaluate("G.opp.life") < 20: break
        await p.evaluate("()=>combatStep()"); await p.wait_for_timeout(500)
    return p, aj, pm, ft

async def main():
    env = await Env().start()
    try:
        p, aj, pm, ft = await practice(env, 2)
        st = await p.evaluate(STK); life = await p.evaluate("[G.me.life, G.opp.life]")
        check('two Ocelot Prides hit Practice in the first-strike step: 22 / 18', life == [22, 18], life)
        check('Ajani Resolute triggers twice', st.count('Ajani Resolute: trigger') == 2, st)
        check("Ajani's Pridemate triggers twice", st.count("Ajani's Pridemate: trigger") == 2, st)
        check('"for the first time each turn" triggers once', st.count('Test Firstgain: trigger') == 1, st)
        for _ in range(8):
            if not await p.evaluate("G.me.st.length"): break
            await p.evaluate("()=>resolve(G.me.st[G.me.st.length-1].id)"); await p.wait_for_timeout(450)
        aL = await p.evaluate("(id)=>{ const f=find(id); return f ? f.c.c : null; }", aj)
        check('after resolving, Ajani has 4 loyalty (2 + 2)', aL == 4, aL)
        pp = await p.evaluate("(id)=>{ const f=find(id); return f ? powerOf(f.c) : null; }", pm)
        check("the Pridemate is 4/4 (two counters)", pp == 4, pp)
        await env.close_all()

        p, aj, pm, ft = await practice(env, 1)
        st = await p.evaluate(STK)
        check('one Ocelot Pride: Ajani triggers once', st.count('Ajani Resolute: trigger') == 1, st)
        await env.close_all()

        # a friend's table: Bob attacks with three creatures, Ann blocks two with lifelinkers and takes 3 from the third
        a, b = await PT.table(env)
        await PT.stage(a, b)
        aj = await a.evaluate(AJ_JS, AJANI)
        l1 = await a.evaluate(PT.PERM_JS, ['Test Lifelinker', 'Creature — Cleric', '1/4', 'Lifelink'])
        l2 = await a.evaluate(PT.PERM_JS, ['Test Lifelinker', 'Creature — Cleric', '1/4', 'Lifelink'])
        await a.evaluate("()=>{ const o=G.me.bf.find(c=>cdata(c).n==='Test Ox'); if(o){ move(o.id,'gy',{silent:true}); changed(); } }")
        await a.wait_for_timeout(300)
        # Ann passes her turn
        for _ in range(10):
            if await b.evaluate("G.turn.active===G.myId"): break
            await PT.press(a, 400); await PT.settle(a, b)
        await b.evaluate('T.trim()')
        for _ in range(6):
            if await b.evaluate("G.turn.phase>=2 && !G.me.st.length && !(G.opp&&G.opp.st.length)"): break
            await PT.press(b, 500); await PT.settle(a, b)
        x1 = await b.evaluate(PT.PERM_JS, ['Test Bear', 'Creature — Bear', '2/2'])
        x2 = await b.evaluate(PT.PERM_JS, ['Test Bear', 'Creature — Bear', '2/2'])
        x3 = await b.evaluate(PT.PERM_JS, ['Test Brute', 'Creature — Brute', '3/3'])
        await b.wait_for_timeout(300)
        for _ in range(4):
            if await b.evaluate("atkStep()"): break
            await PT.press(b, 500); await PT.settle(a, b)
        tb = await PT.info(b)
        await b.evaluate("(ids)=>{ G.atkSel=new Set(ids); atkCommit(); }", [x1, x2, x3]); await b.wait_for_timeout(500)
        await PT.press(b, 500); await PT.settle(a, b)
        await a.evaluate("([w,x])=>{ startMode('block', w); finishMode(x); }", [l1, x1]); await a.wait_for_timeout(250)
        await a.evaluate("([w,x])=>{ startMode('block', w); finishMode(x); }", [l2, x2]); await a.wait_for_timeout(250)
        await PT.press(a, 500)
        for _ in range(4):
            if (await PT.info(a))['life'] != 20: break
            await PT.settle(a, b)
            if (await PT.info(b))['text'].startswith('Apply'): await PT.press(b, 600)
        await a.wait_for_timeout(700)
        ia = await PT.info(a)
        check("Ann gains 1 + 1 from her blockers and takes 3: life 19", ia['life'] == 19, [ia['life'], ia['log'], tb['text']])
        await PT.settle(a, b); await a.wait_for_timeout(600)
        gl = await a.evaluate("()=>G.log.map(l=>String(l.text)).filter(t=>/^Ann gained \\d+ life: Ajani Resolute trigger/.test(t)).length")
        check("Ann's Ajani triggers twice, though her life went down", gl == 2, [gl, (await PT.info(a))['log']])
        aL = await a.evaluate("(id)=>{ const f=find(id); return f ? f.c.c : null; }", aj)
        check("once the triggers resolve, Ann's Ajani has 4 loyalty", aL == 4, aL)
        check('no page errors', not env.errors, env.errors[:3])
    finally:
        await env.stop()

asyncio.run(main())
print(('ALL PASS' if all(res) else 'SOME FAILED') + f' ({sum(res)}/{len(res)})')
