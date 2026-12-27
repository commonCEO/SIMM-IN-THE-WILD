"""The three blueberry bushes after picking: the same leaves, flowers and twigs, no berries. Run: python3 build_bare_bush.py <out folder> [names]
It runs the berry section of build_shrubs.py with the berries left out, so each bush keeps its shape. Writes berry_bush_bare.glb, berry_bush_b_bare.glb and berry_small_bare.glb."""
import os
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'build_shrubs.py')).read()
head, body = src[:src.index('def want(')], src[src.index('# ---- the blueberry bush'):src.rindex('# end berry')]
__file__ = os.path.join(here, 'build_shrubs.py')
exec(head + body)
for bush in BERRY:
    if not BERRY[bush]['berries']:
        continue
    if len(sys.argv) < 3 or bush in sys.argv[2:] or bush + '_bare' in sys.argv[2:]:
        berry(bush, bare=True)
