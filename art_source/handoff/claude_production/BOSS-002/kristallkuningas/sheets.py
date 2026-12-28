#!/usr/bin/env python3
"""Draws the sheets of Kristallkuningas with Godot. usage: GODOT=... python3 sheets.py [views] [clips] [face] [round]"""
import json
import os
import subprocess
import sys
import tempfile
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.environ.get('KING', 'out'))
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
W, P, J_, R_ = 'eyes_open', 'brows_grumpy', 'mouth_jagged', 'mouth_round'
SHUT, SOFT, SMILE = 'eyes_closed', 'brows_soft', 'mouth_smile'
FACES = dict(sleep=(SHUT, SOFT, R_), wake=(W, P, R_), rain_warn=(W, P, R_), hurt=(SHUT, SOFT, R_), tired=(W, SOFT, R_), cool=(SHUT, SOFT, R_), sit=(W, SOFT, SMILE), give=(W, SOFT, SMILE))


def job(clip, t, face=None, **k):
    e, b, m = face or FACES.get(clip, (W, P, J_))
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
        J.append(job('idle', 0.0, yaw=y, high=3.8, aim=[0, 1.30, 0]))
        N.append(n)
    draw(J, N, (440, 440), 4, os.path.join(HERE, 'sheet_views.png'))


GIVE = [0, 0.15, 1.12]
CLIP_T = [('sleep', 1.2, 0), ('wake', 1.45, 0), ('idle', 0.6, 0), ('walk', 0.75, 0), ('fan_warn', 1.3, 0), ('fan_hit', 0.12, 0), ('stomp_warn', 1.6, 0), ('stomp_hit', 0.14, 0), ('spring_warn', 1.4, 0), ('spring_hit', 0.14, 0),
          ('rain_warn', 1.6, 0), ('rain_hit', 0.16, 0), ('hurt', 0.1, 0), ('tired', 1.2, 0), ('cool', 1.4, 0.62), ('sit', 0.75, 1), ('give', 0.95, 1)]


def frame(c):
    return dict(high=5.0, aim=[0.25, 1.15, 0.45] if c in ('spring_hit', 'fan_hit') else [0.25, 1.25, 0.1])


def clips():
    J = [job(c, t, cool=k, **frame(c), **(dict(give=GIVE) if c == 'give' else {})) for c, t, k in CLIP_T]
    draw(J, [f'{c}  {t:g} s' for c, t, k in CLIP_T], (400, 400), 5, os.path.join(HERE, 'sheet_clips.png'))


def strips(names=None):
    import king_clips as A
    J, N = [], []
    for c, (secs, fn, loop) in A.CLIPS.items():
        if names and c not in names:
            continue
        for i in range(10):
            t = secs * i / (10 if loop else 9)
            J.append(job(c, t, cool=1.0 if c in ('sit', 'give') else t / secs if c == 'cool' else 0.0, **frame(c)))
            N.append(f'{c} {t:.2f}')
    draw(J, N, (200, 200), 10, os.path.join(HERE, 'pics', 'strips.png'))


def close():
    J = [job('idle', 0, yaw=160, high=3.0, aim=[0, 1.4, 0]), job('idle', 0, high=1.6, aim=[1.2, 2.0, 0.4]), job('give', 0.95, high=2.4, aim=[0, 0.7, 0.4], cool=1.0, give=GIVE),
         job('sleep', 1.5, high=2.6, aim=[0.2, 0.8, 0.3]), job('tired', 0.6, high=2.4, aim=[0.2, 0.9, 0.5]), job('sit', 0, yaw=-25, high=2.6, aim=[0.2, 0.9, 0.3], cool=1.0)]
    draw(J, ['back', 'weapon', 'give', 'sleep', 'tired', 'sit'], (600, 600), 3, os.path.join(HERE, 'pics', 'close.png'))


def warn():
    J, N = [], []
    for c, t in (('fan_warn', 1.3), ('stomp_warn', 1.6), ('spring_warn', 1.4), ('rain_warn', 1.6)):
        for y in (0, 45, 90, -45, -90, 180):
            J.append(job(c, t, yaw=y, high=5.0, aim=[0, 1.35, 0]))
            N.append(f'{c} {y}')
    draw(J, N, (300, 300), 6, os.path.join(HERE, 'pics', 'warn.png'))


def heads():
    """The face in every clip from the camera of the game."""
    import king_clips as A
    J, N = [], []
    for c, t, k in CLIP_T:
        for q in ([t] if c != 'walk' else [0.25, t]):
            R, X = A.solve(A.CLIPS[c][1](q))
            h = X['head'] + R['head'] @ A.V([0, 0.295, 0.01])
            J.append(job(c, q, high=1.25, aim=[float(v) for v in h], cool=k))
            N.append(f'{c} {q:g}')
    for y in (-40, 40):
        for c in ('idle', 'fan_warn', 'spring_warn'):
            J.append(job(c, 0.0 if c == 'idle' else 1.3, yaw=y, high=1.25, aim=[0.0, 2.33, 0.0] if c == 'idle' else [0.0, 2.2, 0.0]))
            N.append(f'{c} turned {y}')
    draw(J, N, (300, 300), 6, os.path.join(HERE, 'pics', 'heads.png'))


def face():
    L = [('proud', 'idle', 0, (W, P, J_), {}), ('surprised', 'idle', 0, (W, SOFT, R_), {}), ('friendly', 'sit', 0, (W, SOFT, SMILE), {}), ('asleep', 'sit', 0, (SHUT, SOFT, R_), {}),
         ('friendly king, happy', 'sit', 0, (W, SOFT, SMILE), dict(cool=1.0)), ('friendly king, content', 'sit', 0, (SHUT, SOFT, SMILE), dict(cool=1.0)), ('proud, dim light', 'idle', 0, (W, P, J_), dict(dim=0.35)), ('proud, eye height', 'idle', 0, (W, P, J_), dict(pitch=5))]
    J = [job(cl, t, f, high=1.05, aim=[0, 1.52 if cl == 'sit' else 2.32, 0.1], **k) for _, cl, t, f, k in L]
    draw(J, [n[0] for n in L], (440, 440), 4, os.path.join(HERE, 'sheet_face.png'))


if __name__ == '__main__':
    for w in sys.argv[1:] or ['views', 'clips', 'face']:
        globals()[w]()
