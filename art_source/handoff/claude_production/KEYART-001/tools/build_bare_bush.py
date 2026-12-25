"""The blueberry bush after picking: the same leaves, flowers and twigs, no berries. Run: python3 build_bare_bush.py <out folder>
It runs the berry section of build_shrubs.py with the berries part left out, so both bushes keep the same shape."""
import os
here = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(here, 'build_shrubs.py')).read()
head, body = src[:src.index('HEDGE = ')], src[src.index('def berry('):src.rindex('# end berry')]
a = "parts = [Part('berries', berries_f, lo, hi, 0.0095 * size, 4300, berries_p, texel=1.0),\n             Part('flowers'"
assert a in body
__file__ = os.path.join(here, 'build_shrubs.py')
exec(head + body.replace(a, "parts = [Part('flowers'").replace("section(__file__, 'def berry(', '# end berry')", "'bare' + name") + "\nberry('berry_bush_bare', 21)\n")
