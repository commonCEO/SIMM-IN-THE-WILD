#!/usr/bin/env python3
"""Draws the sheets of Lavatron with Godot. usage: GODOT=... python3 sheets.py [views] [clips] [face] [round]"""
import json
import os
import subprocess
import sys
import tempfile
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.environ.get('LAVA', 'out'))
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FACES = dict(sleep=('eyes_closed', 'brows_soft', 'mouth_round'), wake=('eyes_open', 'brows_grumpy', 'mouth_round'), hurt=('eyes_closed', 'brows_soft', 'mouth_round'), drops_warn=('eyes_open', 'brows_grumpy', 'mouth_round'),
             drops_hit=('eyes_open', 'brows_grumpy', 'mouth_round'), tired=('eyes_open', 'brows_soft', 'mouth_round'), cool=('eyes_closed', 'brows_soft', 'mouth_round'), sit=('eyes_open', 'brows_soft', 'mouth_smile'), give=('eyes_open', 'brows_soft', 'mouth_smile'))


def job(clip, t, face=None, **k):
    e, b, m = face or FACES.get(clip, ('eyes_open', 'brows_grumpy', 'mouth_jagged'))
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
        font = ImageFont.truetype(FONT, max(13, size[1] // 20))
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
        J.append(job('idle', 0.0, yaw=y, high=3.5, aim=[0, 1.12, 0]))
        N.append(n)
    draw(J, N, (440, 440), 4, os.path.join(HERE, 'sheet_views.png'))


CLIP_T = [('sleep', 1.2, 0), ('wake', 1.45, 0), ('idle', 0.6, 0), ('walk', 0.75, 0), ('slam_warn', 1.2, 0), ('slam_hit', 0.2, 0), ('spin_warn', 1.6, 0), ('spin_hit', 0.2, 0), ('line_warn', 1.2, 0), ('line_hit', 0.2, 0),
          ('drops_warn', 1.8, 0), ('drops_hit', 0.12, 0), ('hurt', 0.1, 0), ('tired', 1.2, 0), ('cool', 1.5, 0.62), ('sit', 0.75, 1), ('give', 0.95, 1)]


def clips():
    J = [job(c, t, cool=k, high=4.4, aim=[0, 1.0, 0.1], **(dict(give=GIVE) if c == 'give' else {})) for c, t, k in CLIP_T]
    draw(J, [f'{c}  {t:g} s' for c, t, k in CLIP_T], (400, 400), 5, os.path.join(HERE, 'sheet_clips.png'))


def strips(names=None):
    import lava_clips as A
    J, N = [], []
    for c, (secs, fn, loop) in A.CLIPS.items():
        if names and c not in names:
            continue
        for i in range(10):
            t = secs * i / (10 if loop else 9)
            J.append(job(c, t, high=4.2, aim=[0, 1.0, 0.1], cool=1.0 if c in ('sit', 'give') else t / secs if c == 'cool' else 0.0))
            N.append(f'{c} {t:.2f}')
    draw(J, N, (190, 190), 10, os.path.join(HERE, 'pics', 'strips.png'))


def close():
    J = [job('idle', 0, yaw=160, high=2.8, aim=[0, 1.1, 0]), job('slam_hit', 0.2, high=2.6, aim=[0, 0.6, 0.5]), job('give', 0.95, high=2.4, aim=[0, 0.7, 0.4], cool=1.0, give=GIVE)] + [job('sleep', 1.5, high=2.2, aim=[0, 0.8, 0.3]), job('tired', 0.6, high=2.2, aim=[0, 0.9, 0.5]), job('sit', 0, yaw=-25, high=2.2, aim=[0, 0.9, 0.3], cool=1.0)]
    draw(J, ['back', 'slam_hit', 'give', 'sleep', 'tired', 'sit'], (600, 600), 3, os.path.join(HERE, 'pics', 'close.png'))


def cute():
    g = ('eyes_open', 'brows_grumpy', 'mouth_jagged')
    J, N = [], []
    for c, t, a in (('idle', 0.0, [0, 1.95, 0]), ('slam_warn', 1.2, [0, 2.0, -0.2]), ('line_warn', 1.2, [-0.3, 1.95, -0.2]), ('drops_warn', 1.8, [0, 2.0, -0.4])):
        for y in (0, -40, 40):
            f = g if c != 'drops_warn' or y != 40 else FACES['drops_warn']
            J.append(job(c, t, f, yaw=y, high=1.5, aim=a))
            N.append(f'{c} {y}')
    draw(J, N, (330, 330), 6, os.path.join(HERE, 'pics', 'cute.png'))


GIVE = [0, 0.50, 0.98]


def face():
    o, c, g, s, j, r, m = 'eyes_open', 'eyes_closed', 'brows_grumpy', 'brows_soft', 'mouth_jagged', 'mouth_round', 'mouth_smile'
    L = [('grumpy', 'idle', 0, (o, g, j), {}), ('surprised', 'idle', 0, (o, s, r), {}), ('friendly', 'sit', 0, (o, s, m), {}), ('asleep', 'sit', 0, (c, s, r), {}),
         ('cooled, happy', 'sit', 0, (o, s, m), dict(cool=1.0)), ('cooled, content', 'sit', 0, (c, s, m), dict(cool=1.0)), ('grumpy, dim light', 'idle', 0, (o, g, j), dict(dim=0.35)), ('grumpy, eye height', 'idle', 0, (o, g, j), dict(pitch=5))]
    J = [job(cl, t, f, high=1.05, aim=[0, 1.70 if cl == 'sit' else 2.06, 0.1], **k) for _, cl, t, f, k in L]
    draw(J, [n[0] for n in L], (440, 440), 4, os.path.join(HERE, 'sheet_face.png'))


if __name__ == '__main__':
    for w in sys.argv[1:] or ['views', 'clips', 'face']:
        globals()[w]()
