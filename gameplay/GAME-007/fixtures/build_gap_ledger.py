# Builds gap_ledger.json from gap_ledger_src.py and gameplay/COVERAGE.md.
# Python 3, standard library only. Run from anywhere:
#   python3 gameplay/GAME-007/fixtures/build_gap_ledger.py
# It writes the ledger only when every qualified row is listed, no listed row is
# missing from COVERAGE.md, and every row a part points at exists and passes.
import re, json, os, collections
HERE=os.path.dirname(os.path.abspath(__file__))
R=os.path.normpath(os.path.join(HERE,'..','..','..'))+os.sep
ns={}; exec(open(os.path.join(HERE,'gap_ledger_src.py')).read(), ns); E=ns['E']
METHOD=["0.6 behaviour reproduced","synthetic events","demo","direct module test","opt-in","opt-in default","proposal, opt-in"]
rows={}; order=[]
for l in open(R+'gameplay/COVERAGE.md').read().split('\n'):
    if l.startswith('| '):
        c=[x.strip() for x in l.strip().strip('|').split('|')]
        if re.match(r'^G\d',c[0]): rows[c[0]]=c; order.append(c[0])
def qualified(s):
    if s=='pass' or s.startswith('proposal, not built'): return False
    m=re.match(r'^pass \(([^)]*)\)$',s)
    if m and m.group(1) in METHOD: return False
    return True
q=[r for r in order if qualified(rows[r][4])]
miss=[r for r in q if r not in E]; extra=[r for r in E if r not in q]
print('qualified',len(q),'missing',miss,'extra',extra)
def expand(ref):
    if '..' in ref:
        a,b=ref.split('..'); pa,na=a.rsplit('-',1); pb,nb=b.rsplit('-',1); assert pa==pb
        return ['%s-%0*d'%(pa,len(na),n) for n in range(int(na),int(nb)+1)]
    return [ref]
bad=[]
for r,parts in E.items():
    for part,kind,ref in parts:
        if kind=='rows':
            for x in ref:
                for y in expand(x):
                    if y not in rows: bad.append((r,part,y,'missing'))
                    elif not rows[y][4].startswith('pass'): bad.append((r,part,y,rows[y][4][:30]))
print('bad refs',bad)
kinds=collections.Counter(k for p in E.values() for _,k,_ in p)
print(kinds, sum(kinds.values()))
out={'about':'GAME-007 sixth slice: the gap ledger. Every row of gameplay/COVERAGE.md whose status is not a plain pass, a pass with a method note or a proposal not built, split into the parts it leaves open, each with one kind. Written by hand from the rows themselves; run_tests.gd checks it against COVERAGE.md. Updated in the seventh slice for G7-29, G7-64 and G7-70, in the eighth slice for G7-70, in the ninth slice for G4-21, G5-38, G5B-28, G5C-44, G6-105 and G7-54, in the tenth slice for G4-18, G4-19, G4B-16 and G6-112, in the eleventh slice for G7-16, G7-29, G7-42, G7-54 and G7-70, in the twelfth slice for G6-66 and G6-77, and with GAME-008 for G8-31.',
 'kinds':{'rows':'covered by the named rows, each of which passes','here':'closed in this slice by the named test in GAME-007','pc':'needs the PC build or Codex\'s port','art':'drawing, layout or look, not a rule','family':'a decision for the family','design':'design work or new content, not a 0.6 rule','measure':'a measurement kept for reference, not a rule','limit':'a limit of the evidence the row already names','open':'nothing covers it yet; the note says who or what could'},
 'method_notes':METHOD,
 'counts':{'rows_in_coverage':len(order),
   'by_status':{'pass':sum(1 for r in order if rows[r][4]=='pass'),
     'method':sum(1 for r in order if rows[r][4]!='pass' and not qualified(rows[r][4]) and not rows[r][4].startswith('proposal, not built')),
     'proposal':sum(1 for r in order if rows[r][4].startswith('proposal, not built')),
     'qualified':len(q)},
   'parts_by_kind':{k:kinds.get(k,0) for k in ['rows','here','pc','art','family','design','measure','limit','open']}},
 'rows':[{'id':r,'status':rows[r][4],'parts':[{'part':p,'kind':k,('rows' if k=='rows' else ('test' if k=='here' else 'note')):ref} for p,k,ref in E[r]]} for r in order if r in E]}
if not miss and not extra and not bad:
    open(os.path.join(HERE,'gap_ledger.json'),'w').write(json.dumps(out,ensure_ascii=True,indent=1)+'\n')
    print('written')
else:
    raise SystemExit('not written')
