#!/usr/bin/env python3
"""Draws sheet.png from the GLB with Godot. usage: GODOT=... python3 sheet.py [glb]"""
import glob, os, subprocess, sys, tempfile
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
glb = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, 'moss_m001.glb')
env = dict(os.environ)
env.setdefault('VK_ICD_FILENAMES', '/usr/share/vulkan/icd.d/lvp_icd.json')
godot = env.get('GODOT', '/opt/godot/godot')
with tempfile.TemporaryDirectory() as tmp:
    subprocess.run([godot, '--headless', '--import', '--path', HERE + '/view'], capture_output=True, timeout=120)
    r = subprocess.run(['xvfb-run', '-a', '-s', '-screen 0 1280x1024x24', godot, '--path', HERE + '/view', '--rendering-driver', 'vulkan', '--resolution', '480x480', '--audio-driver', 'Dummy', '--', glb, tmp], capture_output=True, text=True, env=env, timeout=300)
    print('\n'.join(l for l in (r.stdout + r.stderr).splitlines() if 'ERROR' in l.upper() and 'alsa' not in l.lower()))
    P = sorted(glob.glob(tmp + '/*.png'))
    sheet = Image.new('RGB', (480 * 4, 480 * 3))
    for i, p in enumerate(P):
        sheet.paste(Image.open(p).convert('RGB').resize((480, 480), 1), (i % 4 * 480, i // 4 * 480))
    sheet.save(HERE + '/sheet.png')
    print(len(P), 'pictures')
