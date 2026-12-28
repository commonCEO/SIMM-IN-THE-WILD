#!/usr/bin/env python3
"""Draws the sheets of the tree boss with Godot. usage: GODOT=... python3 sheets.py [views] [clips] [face] [strips] [warn] [heads] [close] [game] [first]"""
import json
import os
import subprocess
import sys
import tempfile
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.environ.get('TREE', 'out'))
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
W, SHUT, SOFT = 'eyes_open', 'eyes_closed', 'brows_soft'
J_, R_, SMILE = 'mouth_jagged', 'mouth_round', 'mouth_smile'
FACES = dict(sleep=(SHUT, SOFT, R_), wake=(W, SOFT, R_), hurt=(SHUT, SOFT, R_), tired=(W, SOFT, R_), cool=(SHUT, SOFT, R_), sit=(W, SOFT, SMILE), give=(W, SOFT, SMILE))


def job(clip, t, face=None, **k):
    e, b, m = face or FACES.get(clip, (W, SOFT, R_ if clip.endswith('_warn') else J_))
    return dict(clip=clip, t=t, eyes=e, brows=b, mouth=m, **k)


def draw(jobs, labels, size, cols, path):
    with tempfile.TemporaryDirectory() as tmp:
        for i, j in enumerate(jobs):
            j['out'] = os.path.join(tmp, f'{i:03d}.png')
        json.dump(dict(dir=OUT, jobs=jobs), open(os.path.join(tmp, 'jobs.json'), 'w'))
        env = dict(os.environ)
        env.setdefault('VK_ICD_FILENAMES', '/usr/share/vulkan/icd.d/lvp_icd.json')
        r = subprocess.run(['xvfb-run', '-a', '-s', '-screen 0 2560x1600x24', env.get('GODOT', '/opt/godot/godot'), '--path', os.path.join(HERE, 'view'), '--rendering-driver', 'vulkan', '--rendering-method', 'forward_plus',
                            '--resolution', f'{size[0]}x{size[1]}', '--audio-driver', 'Dummy', '--fixed-fps', '30', '--', os.path.join(tmp, 'jobs.json')], capture_output=True, text=True, env=env, timeout=500)
        for line in (r.stdout + r.stderr).splitlines():
            if line.startswith(('CLIPS', 'BONES', 'PARTS')) or 'ERROR' in line.upper():
                print(line)
        rows = (len(jobs) + cols - 1) // cols
        sheet = Image.new('RGB', (size[0] * cols, size[1] * rows), (91, 75, 66))
        font = ImageFont.truetype(FONT, max(13, size[1] // 24))
        for i, j in enumerate(jobs):
            im = Image.open(j['out']).convert('RGB')
            if im.size != tuple(size):
                im = im.resize(size, Image.LANCZOS)
            d = ImageDraw.Draw(im)
            d.text((8, 5), labels[i], font=font, fill=(255, 240, 214), stroke_width=2, stroke_fill=(40, 26, 20))
            sheet.paste(im, ((i % cols) * size[0], (i // cols) * size[1]))
        sheet.save(path)
        print(path, sheet.size)


def views():
    J, N = [], []
    for y, n in ((0, 'front'), (45, '45'), (90, '90'), (135, '135'), (180, 'back'), (225, '225'), (270, '270'), (315, '315')):
        J.append(job('idle', 0.0, yaw=y, high=3.6, aim=[0, 1.45, 0]))
        N.append(n)
    draw(J, N, (440, 440), 4, os.path.join(HERE, 'sheet_views.png'))


GIVE = [0, 0.24, 1.16]
CLIP_T = [('sleep', 1.2, 0), ('wake', 1.30, 0), ('idle', 0.6, 0), ('walk', 0.75, 0), ('roots_warn', 1.3, 0), ('roots_hit', 0.14, 0), ('sweep_warn', 1.4, 0), ('sweep_hit', 0.20, 0), ('vine_warn', 1.3, 0), ('vine_hit', 0.14, 0),
          ('acorns_warn', 1.6, 0), ('acorns_hit', 0.14, 0), ('hurt', 0.1, 0), ('tired', 1.2, 0), ('cool', 1.4, 0.62), ('sit', 0.75, 1), ('give', 0.95, 1)]


def frame(c):
    return dict(high=5.0, aim=[0.1, 1.15, 0.75] if c == 'vine_hit' else [0.1, 1.40, 0.1])


def clips():
    J = [job(c, t, cool=k, **frame(c), **(dict(give=GIVE) if c == 'give' else {})) for c, t, k in CLIP_T]
    draw(J, [f'{c}  {t:g} s' for c, t, k in CLIP_T], (400, 400), 5, os.path.join(HERE, 'sheet_clips.png'))


def strips(names=None):
    import tree_clips as A
    J, N = [], []
    for c, (secs, fn, loop) in A.CLIPS.items():
        if names and c not in names:
            continue
        for i in range(10):
            t = secs * i / (10 if loop else 9)
            J.append(job(c, t, cool=1.0 if c in ('sit', 'give') else t / secs if c == 'cool' else 0.0, **frame(c)))
            N.append(f'{c} {t:.2f}')
    draw(J, N, (200, 200), 10, os.path.join(HERE, 'pics', 'strips.png'))


def first():
    """The face before anything else: game camera, turned, from the side, at eye height, in dim light."""
    a = [0, 1.60, 0.1]
    J = [job('idle', 0, high=1.5, aim=a), job('idle', 0, high=1.5, aim=a, dim=0.35), job('idle', 0, high=1.5, aim=a, pitch=5), job('idle', 0, high=3.6, aim=[0, 1.45, 0]),
         job('idle', 0, yaw=45, high=1.5, aim=a), job('idle', 0, yaw=-45, high=1.5, aim=a), job('idle', 0, yaw=80, high=1.5, aim=a), job('sit', 0, high=1.5, aim=[0, 0.85, 0.1], cool=1.0)]
    draw(J, ['awake', 'dim', 'eye height', 'all', '45', '-45', '80', 'friend'], (480, 480), 4, os.path.join(HERE, 'pics', 'first.png'))


def close():
    J = [job('idle', 0, yaw=160, high=3.0, aim=[0, 1.6, 0]), job('idle', 0, high=1.7, aim=[1.0, 1.5, 0.3]), job('give', 0.95, high=2.6, aim=[0, 0.9, 0.4], cool=1.0, give=GIVE),
         job('sleep', 1.5, high=2.8, aim=[0.0, 1.15, 0.0]), job('tired', 0.6, high=2.6, aim=[0.1, 1.2, 0.4]), job('sit', 0, yaw=-25, high=2.8, aim=[0.1, 1.1, 0.2], cool=1.0)]
    draw(J, ['back', 'weapon', 'give', 'sleep', 'tired', 'sit'], (600, 600), 3, os.path.join(HERE, 'pics', 'close.png'))


WARN = (('roots_warn', 1.3), ('sweep_warn', 1.4), ('vine_warn', 1.3), ('acorns_warn', 1.6))


def warn():
    J, N = [], []
    for c, t in WARN:
        for y in (0, 45, 90, -45, -90, 180):
            J.append(job(c, t, yaw=y, high=4.8, aim=[0, 1.45, 0]))
            N.append(f'{c} {y}')
    draw(J, N, (300, 300), 6, os.path.join(HERE, 'pics', 'warn.png'))


def heads():
    """The face in every clip from the camera of the game."""
    import tree_clips as A
    J, N = [], []
    for c, t, k in CLIP_T:
        for q in ([t] if c != 'walk' else [0.25, t]):
            R, X = A.solve(A.CLIPS[c][1](q))
            h = X['head'] + R['head'] @ A.FACE
            J.append(job(c, q, high=1.35, aim=[float(v) for v in h], cool=k))
            N.append(f'{c} {q:g}')
    for y in (-40, 40):
        for c in ('idle', 'sweep_warn', 'vine_warn'):
            J.append(job(c, 0.0 if c == 'idle' else 1.3, yaw=y, high=1.35, aim=[0.0, 1.55, 0.1]))
            N.append(f'{c} turned {y}')
    draw(J, N, (300, 300), 6, os.path.join(HERE, 'pics', 'heads.png'))


def game():
    """At the size of the fight: 8.0 m of height at 900 pixels, cut out around the boss."""
    k = dict(high=8.0 * 360 / 900, aim=[0.1, 1.25, 0.1])
    L = [('idle', 0.6, 0), ('walk', 0.75, 0), ('roots_warn', 1.3, 0), ('sweep_warn', 1.4, 0), ('vine_warn', 1.3, 0), ('acorns_warn', 1.6, 0), ('tired', 1.2, 0), ('sit', 0.75, 1)]
    draw([job(c, t, cool=q, yaw=y, **k) for y in (0, 40, -40) for c, t, q in L], [f'{c} {y}' for y in (0, 40, -40) for c, t, q in L], (360, 360), 4, os.path.join(HERE, 'pics', 'game.png'))


def face():
    L = [('awake', 'idle', 0, (W, SOFT, J_), {}), ('during a warning', 'idle', 0, (W, SOFT, R_), {}), ('asleep', 'idle', 0, (SHUT, SOFT, R_), {}), ('smile', 'idle', 0, (W, SOFT, SMILE), {}),
         ('friend, happy', 'sit', 0, (W, SOFT, SMILE), dict(cool=1.0)), ('friend, content', 'sit', 0, (SHUT, SOFT, SMILE), dict(cool=1.0)), ('awake, dim light', 'idle', 0, (W, SOFT, J_), dict(dim=0.35)), ('awake, eye height', 'idle', 0, (W, SOFT, J_), dict(pitch=5))]
    J = [job(cl, t, f, high=1.25, aim=[0, 0.86 if cl == 'sit' else 1.60, 0.15], **k) for _, cl, t, f, k in L]
    draw(J, [n[0] for n in L], (440, 440), 4, os.path.join(HERE, 'sheet_face.png'))


if __name__ == '__main__':
    for w in sys.argv[1:] or ['views', 'clips', 'face']:
        globals()[w]()
