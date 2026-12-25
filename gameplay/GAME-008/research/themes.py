# Counts how many of the most helpful Steam reviews and thread posts touch each theme. One review can count for several themes.
# usage: python3 -I themes.py <folder with toprated_english.json and threads.json> [counts.json]
import json, re, sys
S = sys.argv[1].rstrip('/') + '/'
R = json.load(open(S + 'toprated_english.json'))
T = json.load(open(S + 'threads.json'))
norm = lambda t: re.sub(r'[^a-z]', '', t.lower())
def junk(r):
    t = r['text']
    letters = len(re.findall(r'[A-Za-z]', t))
    if re.search(r'leave (the|my|a) cat|got a cat here|leaving my cat|pass(ing)? by can (pet|touch)', t, re.I): return 'cat picture'
    if len(re.findall('[\u2610\u2611\U0001f532\u2705]', t)) > 8 or len(re.findall(r'\[ ?[xX\u2713]? ?\]', t)) > 8: return 'tick box form'
    if re.search(r'one of the oldest people playing|i am a \d\d.{0,8}(yo|year).{0,60}(father|mother|mom)', t, re.I): return 'copied family story'
    if re.search(r'(every time|each time|if|for every).{0,40}(like|thumb|upvote|helpful|review).{0,80}(i will|i\'ll|friend|money|gets?|buy|drink)', t, re.I) and letters < 400: return 'asks for votes'
    if letters < 12: return 'no words'
    if re.search(r'award|give me (money|points)|steam points', t, re.I) and letters < 160: return 'asks for awards'
    return ''
clean, dropped, seen = [], {}, {}
for r in sorted(R, key=lambda r: -r['helpful']):
    j = junk(r)
    k = norm(r['text'])[:70]
    if not j and k in seen: j = 'copy of another review'
    if j: dropped[j] = dropped.get(j, 0) + 1; continue
    seen[k] = 1; clean.append(r)
THEMES = {
 'calm, no pressure': r"\brelax|\bcalm|peaceful|\bcoz[yi]|\bchill|sooth|unwind|therap|wholesome|\bzen\b|meditat|(own|your|my) pace|no rush|no pressure|laid.?back|comfort(ing|able|y)?\b|playing a hug|stress.?(free|reliev|relief)|(de|less|reduce|relieve).?stress|escape (from )?(reality|real|the|my|your|this)",
 'help in hard times': r'depress(ion|ed)\b|anxi(ety|ous)|\bptsd\b|cancer|grief|griev|suicid|lonel(y|iness)|mental (health|illness)|saved my life|dark (place|time)|going through a|when i.?m sad|tough time|hard times\b|real life problems',
 'always something to do, own choice': r"(so|too) (much|many) (to do|things|stuff|content|different)|always something|lots? (of things )?to do|(ton|lot|bunch|wealth|plenty|variety|range)s? of (things|stuff|content|activit|different|other things)|endless|play (it )?(how|the way|however)|do (what|whatever|anything) you|freedom|many (different )?ways|variety|things to do|keeps? (you|me) (busy|occupied|entertained)|never (get |be |been |are )?(bor|gets? old)",
 'one more day, hours vanish': r"one more (day|turn|hour)|addict(ive|ing|ed|ion)|(lose|lost|losing|loose) track|time fl(ies|ew)|hours (fly|flew|went by|go by|pass|later)|can.?t (stop|put (it|this) down)|hooked|(5|five|10|ten|few) (more )?minutes (but|and|and then|turn)|realize how long",
 'people with stories': r'\bcharacters?\b(?! creat)|villager|\bnpcs?\b|towns?(folk|people|speople)|\bmarr(y|ied|iage|ying)\b|romanc|befriend|friendship|\bspouse|personalit|dialog|backstor|leah|abigail|sebastian|haley|penny|\bshane|harvey|krobus|\blinus',
 'music and sound': r'\bmusic|soundtrack|\bost\b|\bsongs?\b|sound (design|effect)|\baudio\b|melod|\btunes?\b',
 'the look': r'pixel|art.?style|artwork|\bart\b|graphics?\b|\bvisuals?\b|\bcute\b|adorabl|aesthetic',
 'playing together': r"\bco-op\b|\bcoop (mode|with|play|option)|multi-?player|(play|playing|played|game|time|started|it) (this |it |the game )?with (my|a|your|some) (\w+ )?(friends?|wife|husband|girlfriend|boyfriend|gf|bf|partner|son|daughter|kids?|brother|sister|mom|mum|dad|family|fianc|siblings?|children|crush)|(son|daughter|wife|husband|girlfriend|boyfriend|brother|sister|friend) and i\b",
 'animals and pets': r'\banimals?\b(?! crossing| husbandry)|\bcows?\b|chickens?|\bcats?\b|\bdogs?\b|\bpets?\b|petting|\bducks?\b|\bhorse|\bgoats?\b|\bsheep\b|\bpigs?\b|bunn(y|ies)|rabbit',
 'one maker, updates, fair price': r"concerned ?ape|barone|(one|single|1) (man|person|guy|dude|dev)|\bdevelopers?\b|\bdevs?\b|free (update|content)|(new|major|big|every|constant|regular|the|these|with) updates?\b|worth (every|the (price|money|full))|money.?s worth|(no|without) (dlc|microtrans)",
 'growing and small successes': r"\bprogress(ion|ing)?\b|\bupgrad|accomplish|\breward|satisf(y|ying|action|ied)|\bgoals?\b|expand(ing)? (my|your|the)|improv(e|ing) (my|your|the)|small success|little success|\bearn(ed|ing)?\b|\bpurpose\b|hard work|watch(ing)? .{0,40}grow",
 'secrets and discovery': r'\bsecrets?\b|\bdiscover|\bhidden\b|easter egg|\bmyster|\bexplor|little (details?|things|touches)|attention to detail|(thought|love) (and|&) detail',
 'making the place your own': r"decorat|customi[sz]|design(ing)? (my|your|the|a|every)|\blayouts?\b|(your|my) own (farm|house|home|place|little)|furnitur|(build|building|built|create|creating) (up )?(my|your|a|the) (own |perfect |dream |little )?(farm|house|home)",
 'seasons, weather, festivals': r"(?<!story of )(?<!stories of )\bseasons?\b|festival|\bspring\b|\bsummer\b|\bwinter\b|autumn|(?<!under the )\bweather\b|calendar",
 'easy to start, for any age': r"easy to (learn|pick|play|get into|understand|start)|simple (to|game|mechanic|gameplay|control|yet|but)|simplicity|accessible|beginner|anyone can|all ages|any age\b|for kids|your kids|my (son|daughter|kids?|grand\w+|child(ren)?)\b|not a gamer|non.?gamer|first game|casual|probably one of the oldest|i am (5|6|7|8)\d",
 'like the games they grew up with': r'harvest moon|animal crossing|rune factory|nostalg|childhood|\bgba\b|game ?boy|\bsnes\b|terraria|zelda',
 'fishing': r'\bfish(ing|es|ed)?\b',
 'mine and light combat': r'\bmin(e|es|ing)\b|\bcaves?\b|combat|monster|dungeon|sword|skull cavern',
 'mods': r'\bmods?\b|modd(ed|ing|er)',
}
ROUGH = {
 'fishing is hard': r'fish\w*.{0,60}(hard|difficult|frustrat|annoy|hate|impossible|suck|rage|pain|learn)|(hate|hard|difficult|frustrat|annoy).{0,40}fish',
 'days too short, clock, energy': r'(day|time|clock).{0,30}(too short|short|run(s)? out|not enough|too fast|goes by|pass(es)? (too )?(fast|quick))|(energy|stamina).{0,50}(run|low|limit|out|annoy|drain|bar)|not enough (time|hours)|pass(ed|ing)? out',
 'need the wiki, lost at the start': r'wiki|guide|google|look(ing)? up|no (tutorial|explanation|instructions)|don.?t know what to do|confus|overwhelm|lost at',
 'bag too small': r'inventory|backpack|storage|chest',
 'gets repetitive, grind': r'grind|repetiti|tedious|bor(ing|ed)|chore|slow (start|at first|pace)',
 'late game is empty': r'end.?game|late.?game|after (year|the) (2|3|two|three)|nothing (left )?to do|run out of',
 'controls, menus': r'control(s|ler)|\bui\b|menu|keyboard|mouse|click|gamepad|button',
}
if __name__ == '__main__':
    votes = sum(r['helpful'] for r in clean)
    big = [r for r in clean if len(r['text']) >= 150]
    print('read', len(R), 'kept', len(clean), 'dropped', dropped, 'votes on kept', votes, 'with at least 150 letters', len(big), 'their votes', sum(r['helpful'] for r in big))
    rep = [x for t in T for x in t['replies']] + [t['op'] for t in T if t['op']]
    rep = [x for x in rep if len(x) > 15]
    print('threads', len(T), 'posts', len(rep))
    rows = []
    for name, pat in THEMES.items():
        p = re.compile(pat, re.I)
        a = [r for r in clean if p.search(r['text'])]; b = [r for r in big if p.search(r['text'])]; c = [x for x in rep if p.search(x)]
        rows.append((name, len(a), sum(r['helpful'] for r in a), len(b), len(b) / len(big), len(c), len(c) / len(rep)))
    out = {'read': len(R), 'kept': len(clean), 'dropped': dropped, 'votes_kept': votes, 'long': len(big), 'votes_long': sum(r['helpful'] for r in big), 'threads': len(T), 'posts': len(rep), 'themes': {w[0]: {'all': w[1], 'votes_all': w[2], 'long': w[3], 'posts': w[5]} for w in sorted(rows, key=lambda w: -w[4])}}
    if len(sys.argv) > 2: json.dump(out, open(sys.argv[2], 'w'), indent=1)
    for w in sorted(rows, key=lambda w: -w[4]): print('%-38s all %4d  votes %7d | long %4d  %3d%% | threads %3d  %3d%%' % (w[0], w[1], w[2], w[3], round(100 * w[4]), w[5], round(100 * w[6])))
    print('--- rough edges')
    for name, pat in ROUGH.items():
        p = re.compile(pat, re.I)
        b = [r for r in big if p.search(r['text'])]; c = [x for x in rep if p.search(x)]
        print('%-34s long %4d  %3d%%  votes %6d | threads %3d %3d%%' % (name, len(b), round(100 * len(b) / len(big)), sum(r['helpful'] for r in b), len(c), round(100 * len(c) / len(rep))))
