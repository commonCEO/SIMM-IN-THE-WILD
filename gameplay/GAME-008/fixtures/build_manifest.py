"""Writes manifest.json: every model and picture in assets/, items/ and icons/ with its sha256 and where it comes from.
Run it again after a file was replaced: python3 fixtures/build_manifest.py [root of the repository]
A file with an equal copy in the last commit gets the path of that copy. When the original has changed since, the commit is named that
brought the equal one. A file that was made for this prototype gets the script that made it (MADE). Anything else is an error."""
import collections, hashlib, json, os, subprocess, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(HERE))
PACKETS = 'art_source/handoff/claude_production/'
KEYART = PACKETS + 'KEYART-001/'
MADE = {KEYART + 'tools/build_crops.py': ['assets/%s.glb' % n for n in ['bed_empty', 'sprout', 'stump', 'carrot_2', 'carrot_3', 'potato_2', 'potato_3', 'berries_2', 'berries_3', 'herbs_2', 'herbs_3', 'magicFlower_2', 'magicFlower_3']],
        KEYART + 'tools/build_bare_bush.py': ['assets/berry_bush_bare.glb'],
        KEYART + 'tools/layout.py': ['assets/ground_mask.png', 'assets/sand_tone.png', 'assets/turf_hue.png'],
        KEYART + 'icons.gd': ['icons/face_%s.png' % n for n in ['simm', 'leina', 'bronkings']]}
KINDS = {'assets': ('.glb', '.png'), 'items': ('.glb',), 'icons': ('.png',)}


def git(*a, **k):
    return subprocess.run(['git', '-C', ROOT] + list(a), capture_output=True, text=True, **k).stdout.split('\n')[:-1]


def main():
    made = {f: script for script, files in MADE.items() for f in files}
    here = ['%s/%s' % (d, f) for d in KINDS for f in sorted(os.listdir(os.path.join(HERE, d))) if f.endswith(KINDS[d])]
    skip = set(git('check-ignore', '--stdin', input='\n'.join('gameplay/GAME-008/' + f for f in here) + '\n'))
    files = [f for f in here if 'gameplay/GAME-008/' + f not in skip]
    blobs = git('hash-object', '--no-filters', '--stdin-paths', input='\n'.join(os.path.join(HERE, f) for f in files) + '\n')
    assert len(blobs) == len(files), 'git gave %d hashes for %d files' % (len(blobs), len(files))
    now = collections.defaultdict(list)
    for l in git('ls-tree', '-r', 'HEAD', '--', PACKETS): now[l.split('\t')[0].split()[2]].append(l.split('\t')[1])
    out, bad = [], []
    for f, blob in zip(files, blobs):
        e = {'file': f, 'sha256': hashlib.sha256(open(os.path.join(HERE, f), 'rb').read()).hexdigest()}
        if blob in now: e['origin'] = min(now[blob], key=lambda g: (not g.startswith(KEYART), len(g), g))
        elif f in made: e['made_by'] = made[f]
        else:
            log = [l for l in git('log', '--format=commit %h', '--name-only', '--find-object=' + blob, '--', PACKETS) if l]
            first = max([i for i, l in enumerate(log) if l.startswith('commit ')], default=-1)
            if first >= 0: e.update(origin=log[first + 1], commit=log[first].split()[1])
            else: bad.append(f)
        out.append(e)
    lost = [f for f in made if f not in files]
    count = {'copies': sum('origin' in e and 'commit' not in e for e in out), 'copies_of_an_earlier_version': sum('commit' in e for e in out), 'made_for_this_prototype': sum('made_by' in e for e in out)}
    about = 'Models and pictures of GAME-008. origin: the equal file in the repository at the commit named here at the top; an entry with its own commit: the original has changed since that one. made_by: made for this prototype, no packet holds it. Written by fixtures/build_manifest.py.'
    print(count, 'files', len(out))
    if bad or lost:
        print('no origin found:', bad, 'named in MADE but not there:', lost, 'not written')
        return 1
    text = '{\n"about": %s,\n"commit": "%s",\n"count": %s,\n"files": [\n%s\n]\n}\n' % (json.dumps(about), git('rev-parse', '--short', 'HEAD')[0], json.dumps(count), ',\n'.join(json.dumps(e) for e in out))
    open(os.path.join(HERE, 'fixtures', 'manifest.json'), 'w').write(text)
    print('written')
    return 0


sys.exit(main())
