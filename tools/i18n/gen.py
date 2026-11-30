import json,re,glob,subprocess,sys,os,tempfile
HERE=os.path.dirname(os.path.abspath(__file__));ROOT=os.path.dirname(os.path.dirname(HERE));SEGS=os.path.join(tempfile.gettempdir(),'dd_segs.json')
SRC=sys.argv[1] if len(sys.argv)>1 else os.path.join(ROOT,'index.html')
OUT=sys.argv[2] if len(sys.argv)>2 else os.path.join(ROOT,'en.html')
allv={o['id']:o['v'] for o in json.load(open(os.path.join(HERE,'all.json'),encoding='utf-8'))}
tr={}
for f in sorted(glob.glob(os.path.join(HERE,'o[0-9]*.json'))):
    for k,v in json.load(open(f,encoding='utf-8')).items():
        if v is not None: tr[allv[int(k)]]=v
VER=re.compile(r'v0\.9\.\d+')
def norm(t): return VER.sub('v0.9.X',t)
trn={norm(k):v for k,v in tr.items()}
ov=json.load(open(os.path.join(HERE,'overrides.json'),encoding='utf-8')) if os.path.exists(os.path.join(HERE,'overrides.json')) else {}
subprocess.run(['node',os.path.join(HERE,'ext.js'),SRC,SEGS],check=True,capture_output=True)
segs=json.load(open(SEGS,encoding='utf-8'))
s=open(SRC,encoding='utf-8').read()
u2p=[];
for pi,ch in enumerate(s):
    u2p.append(pi)
    if ord(ch)>0xFFFF: u2p.append(pi)
u2p.append(len(s))
for x in segs: x['s']=u2p[x['s']];x['e']=u2p[x['e']]
miss=[];out=s;n=0
skipr=[]
for fn in ['function fixJosa','function touchTxt']:
    a=s.find(fn);b=s.find('\n}',a);skipr.append((a,b))
segs=[x for x in segs if not any(a<=x['s']<b for a,b in skipr)]
for x in sorted(segs,key=lambda x:-x['s']):
    v=x['v']
    pre=s[max(0,x['s']-40):x['s']]
    t=None
    for o in ov.get(v,[]):
        if o['ctx'] in pre: t=o['en'];break
    if t is None: t=trn.get(norm(v))
    if t is None: miss.append(v);continue
    m=VER.search(v)
    if m: t=VER.sub(m.group(0),t)
    if x['k']=='L':
        lit=json.dumps(t,ensure_ascii=False)
    else:
        lit=t.replace('\\','\\\\').replace('`','\\`').replace('${','\\${')
        # keep original escapes like \x27 used in raw: translation already plain
    out=out[:x['s']]+lit+out[x['e']:] if x['k']=='L' else out[:x['s']]+lit+out[x['e']:]
    n+=1
STATIC=[('/완공|완성|마쳤다|도착|돌아왔다|닿았다|출격|무너졌다|포위|회복했다|시작했다|떠났다/','/complete|finished|arriv|returned|marched|fallen|fell|besieged|surrounded|recovered|begun|set out|left for|razed/i'),('const re=/[다요]\\.(\\s|$)/g;','const re=/[.!?](\\s|$)/g;'),('휴대폰을 가로로 돌려 주세요','Please rotate your phone to landscape'),('Deep Dark는 가로 화면에서 한다','Deep Dark is played in landscape'),('1일째 · 1막','Day 1 · Act I'),('aria-label="왕궁 지도"','aria-label="Palace map"'),('aria-label="전장 미니맵"','aria-label="Battle minimap"'),('<html lang="ko">','<html lang="en">')]
for a,b in STATIC: out=out.replace(a,b)
open(OUT,'w',encoding='utf-8').write(out)
print('replaced',n,'missing',len(miss))
for m in miss[:20]: print('MISS',repr(m[:80]))
# English changelog
out=open(OUT,encoding='utf-8').read()
i=out.find('const CHANGES=[');j=out.find('];',i)
EN_CH='''const CHANGES=[
 ["0.9.162","Sieges: defenders on the wall now push climbing ladders over: the ladder falls outward, the men on it drop, and the crew below raises it again (higher walls hurt more) · Fixed the feet and blade sinking into the ground during right-click slashes · The king is no longer a giant next to the townsfolk · Prevented the king in the capital from keeping the old king's look after the prologue"],
 ["0.9.161","Fixed the king looking slightly left while running straight: the helmet crest, modelled about 30 degrees crooked, is straightened, and a small sideways lean while running is corrected"],
 ["0.9.160","In battle, soldiers now step aside when the king (on foot or mounted) passes through them instead of overlapping · The mounted king faces forward and his shield arm moves with the horse's stride · The resource bar sits at the top of the screen and the raid bar moved to the left"],
 ["0.9.159","Enemies who climb a ladder now appear on top of the wall and jump down inside instead of rising out of it (all walled battles) · Soldiers no longer overlap Vargoth's body · Vargoth now strikes the king and soldiers near him · The running king swings his left arm naturally and looks ahead"],
 ["0.9.158","Credits in Settings now link to every original model and texture, link the CC BY 4.0 license and state that the assets were modified for the game · Added the source of the palace stone textures (Poly Haven)"],
 ["0.9.157","A loading screen (progress bar and current step) now appears when entering the game or a battle, and everything that caused stutter (models, soldier animations, graphics) is prepared before play starts, also after choosing whether to connect Claude · Building labels no longer show through the health bars, resource bar or minimap · Larger palace minimap labels on phones · Guards stand again on both sides of the palace gate and the great hall door · The king walks at his original speed again · The fonts (Gowun Batang, Cinzel) are now built into the game, so text looks the same without an internet connection"],
 ["0.9.156","The fortresses of the Dead have a new look: each has its own walls, towers, gate and keep (Morgash, Kalgor, Guldrak, Iskar Spire, Oshelm, Bargol Keep and the fallen neighbouring capital) · In fortress assaults the Dead stand properly on walls, towers and the gatehouse · Rams, catapults and ladders no longer glow at night · Big glowing orbs on the map and at fortresses are now small embers · Battlefield fire light toned down"],
 ["0.9.155","The mounted king now sits in the saddle (king, old king, cavalry, map riders) · A mounted swing no longer cuts through the horse's neck · The shield is carried in front when walking or running, so it no longer passes through the cloak · A more upright, dignified walk with no foot sliding · The king bumps into palace pillars, trees, bushes, lamps and houses (on foot and on horseback) · The great hall doors open onto the hall itself and you walk in and out without a cut · The camera no longer goes inside building walls · Townsfolk step aside for the king and his horse · Guards and wall patrols are now full size · Buttons, request cards and hints no longer overlap on phones and tablets · Fixed the no-walls briefing, prologue text and the day and night clock · English dates and names, short minimap labels · King's wardrobe in Settings · Removed black sticks on the battlefield and big glare on the map"],
 ["0.9.154","The king's new look: a Greek warrior in a crested helmet with shield and cloak; other armour (skins) add colour and ornaments on top · Vargoth, King of the Dead: a crowned skull-faced king in black armour. He fights the old king in the prologue and waits on the Throne of the Dead for the final battle · Title screen: the king and Vargoth face each other; silver title lettering and a text menu over distant ridges and a fortress silhouette · Typeface: buttons, menus and window titles now use Gowun Batang · Wardrobe: available from the start in the bottom bar and on the title screen · The crown no longer covers the king's eyes · New models for the palace walls, towers, gate and market stalls · Wall levels now show: level 0 no walls, 1 low walls, 2 walls and towers, 3 high walls with spires · Lose a siege and the walls must be rebuilt; win and you only repair the damage (Realm → Build) · Villages are now cities, each with its own houses, colours, layout and landmark · The Throne of the Dead is a black tower: the Dead pour out of it and you fight on the field before it · The king's horse is a new model · The old king in the prologue wears gold-trimmed armour · Defence outlook now matches real battle results · Soldiers no longer walk through walls and towers"],
 ["0.9.153","Title screen: the two figures stand still instead of twisting at the waist, lit from the front so they can be seen; the edges are less dark and the figures no longer hide behind the menu · Resetting the game in Settings now asks whether to start from the prologue or from day 1 · Capital: barrels, carts, hay, fences, targets, garden walls and benches outside buildings and houses are now solid; townsfolk walk around walls, props and benches and no longer walk into buildings · Grass no longer pokes through the cobbles of the capital square · Nights were too dark: added moonlight and sky light so ground and troops stay visible on the battlefield, in the capital and on the map; the ground around the dead's fortresses is now ashen rather than black · The deployment zone is now a faint marking on the ground instead of a grey sheet floating in the air"],
 ["0.9.152","Multiplayer: dead-lord requests sent to another player's Claude are accepted only from the host, with limits on model, reply length and frequency, so nobody can spend your API key at will · Title screen: the large sun and halo behind the title are now a small, faint sun under a darker sky · Wide letter-spacing removed from the subtitle, the What's new button and a few labels"],
 ["0.9.151","Houses: varied timber framing, joist ends under the upper floor, bargeboards and ridge, door frames and doorstep stones, window sills; some have a lean-to shed or a dormer, and a barrel, woodpile or bench by the door · Walls: corbels under the parapet, arrow slits and patched masonry · Towers: flared base, string course, corbels and arrow slits at different heights · Spells and prayers: thin wisps rising from the ground, low dark mist and scattering motes instead of big glowing blobs; the necromancer's bolt is a small dark orb trailing smoke · 'How to build strong companies' in the Garrison tab is now four short steps · English: key names removed on phones, sign-in page in English, singular and plural handled (1 company)"],
 ["0.9.150","Full pass over every line of text: press-this and click-that instructions and nagging phrasing are gone from descriptions, the guide and error messages · Phones no longer mention keyboard or mouse; the Controls tab and war-map notes in Help appear on PC only · Soldiers pushed off a wall no longer hang in the air at wall height · On phones the mount button is no longer cut off at the right edge · Notifications no longer cover the battle result table · Outdated wording removed"],
 ["0.9.149","Guidance text shortened to read like other games: the line at the bottom is now an Objective that states the task without telling you which button to press · The raid bar shows only the outlook, without urging you to recruit · Settings reorganised into Display, Sound, Mouse, Language, Claude, Game and Saves, one row each; duplicate buttons and rarely used options removed · Switching to English also switches the king's name in a game started in Korean"],
 ["0.9.148","Two typefaces only: a sans for the interface and a serif for titles and story text. Wide letter-spacing, the decorative display face and monospaced numbers are gone · Units flash briefly and kick up dust when they use a skill. Infantry already in contact shove the enemy back on the spot, javelins fly in twice the number, stick in the ground and knock back what they hit, and War Cry and Flank Charge shake the screen slightly · The palace roof no longer covers the lower half of the deployment view · On phones the title menu no longer overlaps the subtitle · Title menu text no longer washes out against the bright sky · Outdated wording in Help and Settings cleaned up"],
 ["0.9.147","A calmer, less machine-made look: gold gradient lettering, glowing borders, diamond ornaments and metallic buttons are gone in favour of dark panels with thin borders · One skill per branch (infantry Shove, spearmen Javelins, archers Fire Arrows, cavalry Flank Charge, army War Cry); the overlapping company abilities (R) were folded in · Fire arrows arc high, stick in the ground and set separate fires that die out one by one, with black smoke, sparks, burning dead and scorch marks afterwards · Arrows now have shafts, heads and fletching, and spent arrows stay stuck in the ground for a few seconds · No more coloured rings under units using skills · The dead's fire pots fly as pots, not arrows · Every tree differs in size, height, lean and colour · Houses vary in plaster and roof colour, roof pitch and chimneys, some built of stone · Walls get a plinth, string course and buttresses, with stone colour varying by section · Armies marching on the map no longer slide as a rigid block · Battle screen cleanup: unit cards and floating labels hidden in the king's view, enemy labels show only the unit letter, king panel shows bars only, duplicate buttons removed, unit cards hidden on phones, the army/dead balance bar no longer covers the middle of the phone screen · Palace minimap labels no longer overlap · Fountain water no longer looks striped · Emoji icons removed"],
 ["0.9.146","English version: switch between 한국어 and English with the language button on the title screen or in Settings. First-time players get their device's language. The Lord of the Dead (Claude) speaks English in the English version"],
 ["0.9.145","Trial notice on the title screen"],
 ["0.9.144","itch.io trial: starts without a Claude API key (the Lord of the Dead follows basic rules — add a key in Settings to let Claude command) · Google sign-in through a browser window"],
 ["0.9.143","Phone: no more 'press this button' instructions — only what to do and where"],
 ["0.9.142","Phone: battle buttons no longer overlap"],
 ["0.9.141","Long notices wrap instead of being cut off · deployment help merged into the advice panel"],
 ["0.9.140","Multiplayer: up to 4 kingdoms in one world, fighting the Dead together"]'''
out=out[:i]+EN_CH+out[j:]
out=out.replace('`${S.day} days in · Act I — Legions of the Dead`','`Day ${S.day} · Act I — Legions of the Dead`')
open(OUT,'w',encoding='utf-8').write(out)

# English singular/plural: "${n} companies" -> company when n is 1
out=open(OUT,encoding='utf-8').read()
SING={'companies':'company','days':'day','wins':'win','spies':'spy','soldiers':'soldier','villages':'village','cities':'city','armies':'army','kills':'kill','seconds':'second'}
def _pl(m):
    x,sp,w=m.group(1),m.group(2),m.group(3)
    if '=' in x.replace('==','').replace('!=','').replace('>=','').replace('<=','') or '++' in x: return m.group(0)
    return '${%s}%s${(%s)==1?"%s":"%s"}'%(x,sp,x,SING[w],w)
out,npl=re.subn(r'\$\{([^{}`]{1,60})\}( )(companies|days|wins|spies|soldiers|villages|cities|armies|kills|seconds)\b',_pl,out)
open(OUT,'w',encoding='utf-8').write(out);print('plurals',npl)
