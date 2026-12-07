#!/usr/bin/env python3
"""Build index.html (the Modern Table, one file) and draft/index.html (the Draft Table) from src/. Run: python3 build.py"""
import json, re, collections, sys
decks=[]; cur=None; sec='main'
for line in open('src/decks.txt', encoding='utf-8'):
    line=line.rstrip('\n')
    if line.startswith('#'): continue
    if line.startswith('@@'):
        f=[x.strip() for x in line[2:].strip().split('|')]
        ev,date,tid,place,arch,pilot=f[:6]; did=f[6] if len(f)>6 else ''
        cur=dict(ev=ev,date=date,tid=tid,place=place,arch=arch,pilot=pilot,id=did,main=collections.OrderedDict(),side=collections.OrderedDict()); sec='main'; decks.append(cur)
    elif line.strip().lower()=='sideboard': sec='side'
    elif line.strip() and cur is not None:
        m=re.match(r'(\d+)\s+(.+)',line.strip())
        if m: cur[sec][m.group(2)]=cur[sec].get(m.group(2),0)+int(m.group(1))
def placenum(p):
    m=re.match(r'\d+',p); return int(m.group()) if m else 99
decks.sort(key=lambda d:(-int(d['date'].replace('-','')), -int(d['tid'] or 0), placenum(d['place'])))
# The Modern banned list (src/banned.txt, one name per line): a tournament deck running a banned card is left out (2026-11-30: Basking
# Broodscale and Malevolent Rumble banned, so lists from before the ban stop showing up), and the list is built into the Modern Table page as BANNED.
BANNED=[l.strip() for l in open('src/banned.txt', encoding='utf-8') if l.strip() and not l.lstrip().startswith('#')]
_bk={n.lower() for n in BANNED}
def _banned_in(d): return sorted({n for n in list(d['main'])+list(d['side']) if n.strip().lower() in _bk or re.split(r'\s*/{1,2}\s*', n.strip().lower())[0] in _bk})
out=[]; bad=0; banned_out=0
for d in decks:
    m=sum(d['main'].values()); s=sum(d['side'].values()); bn=_banned_in(d)
    ok = m>=60 and s<=15 and not bn
    print(f"{d['date']} {d['place']:4} {d['arch'][:28]:28} {d['pilot'][:18]:18} main={m} side={s}{'' if ok else '  <-- DROPPED'+(' (banned: '+', '.join(bn)+')' if bn else '')}")
    if not ok: bad+=1; banned_out+=bool(bn); continue
    d['main']=[[n,c] for n,c in d['main'].items()]; d['side']=[[n,c] for n,c in d['side'].items()]
    out.append(d)
if len(out)<10: sys.exit(f'Only {len(out)} valid decks; refusing to build.')
src=open('src/app.src.html', encoding='utf-8').read()
# A // comment runs to the end of the line, so code written after one on the same line never runs. v4.37 hid the city's blessing check
# that way (found in v4.55). Warn about any line comment that ends like a statement.
for _f in ('src/app.src.html', 'src/draft.src.html'):
    for _i, _l in enumerate(open(_f, encoding='utf-8'), 1):
        _m = re.search(r'(?:^|[;})\]]|\s{2})\s*//\s(.*)$', _l)
        if _m and re.search(r'(?:\bif\s*\(|\bsetTimeout\(|\bconst |\blet |\breturn\b|\w\(\))[^"“]*;\s*$', _m.group(1)):
            print(f'WARNING: {_f} line {_i}: code after a // comment never runs: {_m.group(1).strip()[:100]}')
peer=re.sub(r'//# sourceMappingURL=.*','',open('src/peerjs.min.js', encoding='utf-8').read()).replace('</script','<\\/script')
assert '/*__DECKS__*/[]' in src and '/*__PEERJS__*/' in src
# card data for the built-in decks (tools/make_cards.py writes it from Scryfall's bulk file; .github/workflows/cards.yml keeps it current)
import os
cards=json.load(open('src/cards.json', encoding='utf-8')) if os.path.exists('src/cards.json') else {}
assert '/*__CARDS__*/{}' in src
slash2=lambda n: ' // '.join(x.strip() for x in n.split('/')) if '/' in n and '//' not in n else n   # MTGTop8 writes split cards as Wear/Tear; the card data has Wear // Tear (it went unbaked before 2026-12-07)
for d in out:   # the pages get the card data's spelling too, so the deck's cards are found in BAKED
    for part in ('main','side'): d[part]=[[slash2(n.strip()), k] for n,k in d[part]]
need={slash2(n.strip()).lower() for d in out for n,_ in d['main']+d['side']}
if os.path.exists('src/extra.txt'):   # cards from decks we paste and play (see src/extra.txt)
    for line in open('src/extra.txt', encoding='utf-8'):
        mm=re.match(r'\s*(\d+)\s+(.+)', line)
        if mm and not line.lstrip().startswith('#'): need.add(slash2(mm.group(2).strip()).lower())
have=need & set(cards)
cards={k:v for k,v in cards.items() if k in need or k.startswith('id:')}
import unicodedata
def _plain(n): return ''.join(ch for ch in unicodedata.normalize('NFD', n) if unicodedata.category(ch)!='Mn').lower().strip()
aliases={}
if os.path.exists('src/aliases.txt'):
    for line in open('src/aliases.txt', encoding='utf-8'):
        line=line.strip()
        if line and not line.startswith('#') and '=' in line:
            a,b_=(x.strip() for x in line.split('=',1)); aliases[_plain(a)]=b_
assert '/*__ALIASES__*/{}' in src
src=src.replace('/*__ALIASES__*/{}', json.dumps(aliases, ensure_ascii=False).replace('</','<\\/'))
ready=re.search(r"const READY = (\[[^\]]*\])", open('src/draft.src.html', encoding='utf-8').read())
assert ready and '/*__READY__*/[]' in src
src=src.replace('/*__READY__*/[]', json.dumps(json.loads(ready.group(1).replace("'",'"'))))
readyn=sorted({l.strip().lower() for c in json.loads(ready.group(1).replace("'",'"')) if os.path.exists(f'draft/cubes/{c}.txt') for l in open(f'draft/cubes/{c}.txt', encoding='utf-8') if l.strip() and not l.startswith('#')})
assert '/*__READYN__*/[]' in src
src=src.replace('/*__READYN__*/[]', json.dumps(readyn, ensure_ascii=False).replace('</','<\\/'))
# v4.132: every card that has ever been in a built-in tournament deck stays learned (no violet ring) after the weekly refresh drops it.
# src/learned.txt keeps their names, one per line; each build adds the current decks' cards, so it only grows. Names only: no card data is built in for them.
def _sfn(n):
    n=re.sub(r'\s*(?<!/)/(?!/)\s*', ' // ', n.strip()); return aliases.get(_plain(n), n)
learned={}
if os.path.exists('src/learned.txt'):
    for line in open('src/learned.txt', encoding='utf-8'):
        if line.strip() and not line.startswith('#'): learned[line.strip().lower()]=line.strip()
_before=len(learned)
for d in out:
    for n,_ in d['main']+d['side']:
        nn=_sfn(n); learned.setdefault(nn.lower(), nn)
if len(learned)!=_before or not os.path.exists('src/learned.txt'):
    with open('src/learned.txt','w', encoding='utf-8') as f:
        f.write('# Cards that have been in a built-in tournament deck (src/decks.txt). The table counts them as learned (no violet ring) even after\n'
                '# the weekly refresh drops them. build.py adds the current decks\' cards on every build; commit this file with the rebuilt pages.\n')
        for k in sorted(learned): f.write(learned[k]+'\n')
    print(f'src/learned.txt: {len(learned)} names ({len(learned)-_before} new)')
assert '/*__LEARNED__*/[]' in src
assert '/*__BANNED__*/[]' in src
src=src.replace('/*__BANNED__*/[]', json.dumps(BANNED, ensure_ascii=False))
src=src.replace('/*__LEARNED__*/[]', json.dumps(sorted(learned), ensure_ascii=False).replace('</','<\\/'))
html=src.replace('/*__DECKS__*/[]',json.dumps(out,separators=(',',':'),ensure_ascii=False)).replace('/*__CARDS__*/{}',json.dumps(cards,separators=(',',':'),ensure_ascii=False).replace('</','<\\/')).replace('/*__PEERJS__*/',peer)
open('index.html','w', encoding='utf-8').write(html)
ver=re.search(r"const VERSION = '([^']+)'", src).group(1)
print(f'built index.html: {len(html)//1024} KB, {len(out)} decks, {bad} dropped ({banned_out} for banned cards), version {ver}, cards built in for {len(have)} of {len(need)} names')

# The phone table (m/, since v5.29): the same page plus src/mobile.css and src/mobile.js, which re-lay the table out for a phone held sideways
# and turn taps into the phone's gestures. Nothing in index.html changes: the phone layer is only in m/index.html. Paths to the repo's own
# files are pointed one folder up (img/, lgs/, night/, the icons).
mcss=open('src/mobile.css', encoding='utf-8').read(); mjs=open('src/mobile.js', encoding='utf-8').read().replace('</script','<\\/script')
mh=html
for a,b_ in [("'img/coin-flip.webp'","'../img/coin-flip.webp'"), ('url(img/coin-flip.webp)','url(../img/coin-flip.webp)'), ('src="lgs/','src="../lgs/'), ('href="night/"','href="../night/"'),
             ('href="icon.svg"','href="../icon.svg"'), ('href="icon-32.png"','href="../icon-32.png"'), ('href="apple-touch-icon.png"','href="../apple-touch-icon.png"')]:
    assert a in mh, f'phone page: {a} not found'
    mh=mh.replace(a, b_)
vp='<meta name="viewport" content="width=device-width,initial-scale=1">'
assert vp in mh and mh.count('</head>')==1 and mh.count('</body>')==1
mh=mh.replace(vp, '<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,viewport-fit=cover"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-status-bar-style" content="black">'
               '<script>document.documentElement.classList.add("mob")</script>', 1)
mh=re.sub(r'<title>[^<]*</title>', '<title>Modern Table (phone)</title>', mh, count=1)
mh=mh.replace('</head>', '<style id="mcss">'+mcss+'</style>\n</head>', 1).replace('</body>', '<script id="mjs">'+mjs+'</script>\n</body>', 1)
os.makedirs('m', exist_ok=True); open('m/index.html','w', encoding='utf-8').write(mh)
mver=re.search(r"const MVERSION = '([^']+)'", mjs)
print(f'built m/index.html: {len(mh)//1024} KB, phone layer {mver.group(1) if mver else "?"}')

# Draft Table: small page that loads PeerJS from ../src and one odds file per set from draft/sets/ (see tools/make_draft_sets.py)
dsrc=open('src/draft.src.html', encoding='utf-8').read()
sets=json.load(open('draft/sets/index.json', encoding='utf-8'))
assert '/*__SETS__*/[]' in dsrc and sets
# archetype guides (Draft v0.28 cubes: draft/cubes/<code>-archetypes.json; v0.36 sets: draft/guides/<code>-archetypes.json);
# warn about signposts and key cards that aren't in the cube's list / the set's built-in card file (draft/cards/<code>.json)
import unicodedata
def _nk(n): return unicodedata.normalize('NFD', n.lower()).encode('ascii', 'ignore').decode().strip()
guides=[]
for s_ in sets:
    code=s_['code']; cube=s_.get('group')=='Cubes'
    gp=f"draft/cubes/{code}-archetypes.json" if cube else f"draft/guides/{code}-archetypes.json"
    if not os.path.exists(gp): continue
    g_=json.load(open(gp, encoding='utf-8')); guides.append(code)
    if cube:
        names={_nk(l.strip()) for l in open(f"draft/cubes/{code}.txt", encoding='utf-8') if l.strip() and not l.startswith('#')} if os.path.exists(f"draft/cubes/{code}.txt") else set()
    else:
        cf=f"draft/cards/{code}.json"; names=set()
        if os.path.exists(cf):
            for n in json.load(open(cf, encoding='utf-8')).get('ids', {}).values(): names.update({_nk(n), _nk(n.split(' // ')[0])})
    for a in g_['list']:
        for k in a.get('s', [])+a['k']:
            if names and _nk(k) not in names: print(f"WARNING: {gp}: card {k!r} ({a['n']}) is not in the {'cube' if cube else 'set'}'s list")
assert '/*__GUIDES__*/[]' in dsrc
dsrc=dsrc.replace('/*__GUIDES__*/[]', json.dumps(guides))
dhtml=dsrc.replace('/*__SETS__*/[]', json.dumps(sets,separators=(',',':'),ensure_ascii=False))
open('draft/index.html','w', encoding='utf-8').write(dhtml)
dver=re.search(r"const VERSION = '([^']+)'", dsrc).group(1)
print(f'built draft/index.html: {len(dhtml)//1024} KB, {len(sets)} sets, version {dver}')

# Game Night (Draft v0.26): the same page, copied to night/ (Game Night, navy), sealed/ (plum) and cube/ (olive). Each copy knows which
# front page it is (VARIANT) and reads the set and pack files from draft/ (DBASE). night/decks.json is the Modern Table's tournament
# decks, for locking in a deck before a Modern night.
FELTS = {'gn': ('#2c4476', '#1b2a4a', '#f2d58f', '#c99a3e', 'Game Night'),
         'st': ('#704076', '#4a2a4e', '#f3c9ec', '#b0709f', 'Sealed Table'),
         'ct': ('#5c6840', '#3c4428', '#ece8a0', '#a39f4c', 'Cube Table')}
dicon = open('draft/icon.svg', encoding='utf-8').read()
for var, folder in (('gn', 'night'), ('st', 'sealed'), ('ct', 'cube')):
    os.makedirs(folder, exist_ok=True)
    glow, felt, b1, b2, title = FELTS[var]
    icon = dicon.replace('#7a4b3a', glow).replace('#5e3a2e', felt).replace('#f3c995', b1).replace('#b07440', b2)
    open(f'{folder}/icon.svg', 'w', encoding='utf-8').write(icon)
    v = dhtml.replace("/*__VARIANT__*/'dt'", f"/*__VARIANT__*/'{var}'").replace("/*__DBASE__*/''", "/*__DBASE__*/'../draft/'")
    v = v.replace('<title>Draft Table</title>', f'<title>{title}</title>', 1)
    v = v.replace('href="icon-32.png"', 'href="../draft/icon-32.png"', 1).replace('href="apple-touch-icon.png"', 'href="../draft/apple-touch-icon.png"', 1)
    open(f'{folder}/index.html', 'w', encoding='utf-8').write(v)
    print(f'built {folder}/index.html ({title})')
nd = [dict(arch=d['arch'], pilot=d['pilot'], ev=d['ev'], date=d['date'], place=d['place'], main=d['main'], side=d['side']) for d in out]
os.makedirs('night', exist_ok=True)
open('night/decks.json', 'w', encoding='utf-8').write(json.dumps(nd, separators=(',', ':'), ensure_ascii=False))
print(f'built night/decks.json: {len(nd)} decks')
