import hashlib, json, struct, sys, os
# names, triangles, bounds and clips of the finished files; stops on missing or doubled parts
R=sys.argv[1]; out={}
WANT={'assets/tree.glb':['tree_body','tree_crown','tree_staff','blossoms','eyes_open','eyes_closed','brows_grumpy','brows_soft','mouth_jagged','mouth_round','mouth_smile'],
 'grove/stones.glb':['post_north','post_south','ring']}
for f,want in WANT.items():
    b=open(os.path.join(R,f),'rb').read(); n=struct.unpack('<I',b[12:16])[0]; g=json.loads(b[20:20+n])
    parts={}
    for x in g['nodes']:
        if 'mesh' not in x: continue
        if x['name'] in parts: sys.exit('doubled '+x['name'])
        t=0; lo=[1e9]*3; hi=[-1e9]*3
        for p in g['meshes'][x['mesh']]['primitives']:
            a=g['accessors'][p['attributes']['POSITION']]; t+=g['accessors'][p['indices']]['count']//3
            lo=[min(u,v) for u,v in zip(lo,a['min'])]; hi=[max(u,v) for u,v in zip(hi,a['max'])]
        parts[x['name']]={'triangles':t,'min':[round(v,3) for v in lo],'max':[round(v,3) for v in hi]}
    if sorted(parts)!=sorted(want): sys.exit(f+' parts differ: '+str(set(parts)^set(want)))
    out[f]={'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'triangles':sum(p['triangles'] for p in parts.values()),'parts':parts,
      'joints':len(g['skins'][0]['joints']) if g.get('skins') else 0,'clips':{a['name']:round(max(g['accessors'][s['input']]['max'][0] for s in a['samplers']),2) for a in g.get('animations',[])},'images':len(g.get('images',[]))}
print(json.dumps(out,indent=1))
