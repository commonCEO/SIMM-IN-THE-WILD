"""The blueberry bush after picking: the same leaves, flowers and twigs, no berries. Run: python3 build_bare_bush.py <out folder>
It runs the berry section of build_shrubs.py with the berries part left out, so both bushes keep the same shape."""
import os
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'build_shrubs.py')).read()
head, body = src[:src.index('def want(')], src[src.index('# ---- the blueberry bush'):src.rindex('# end berry')]
a = "parts = [Part('berries', berries_f, lo, hi, 0.0095 * size, 3300, berries_p, texel=1.0),\n             Part('flowers'"
assert body.count(a) == 1
__file__ = os.path.join(here, 'build_shrubs.py')
exec(head + body.replace(a, "parts = [Part('flowers'") + "\nberry('berry_bush_bare', 21)\n")
