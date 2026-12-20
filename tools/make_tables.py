"""Emit tests/tables.h to scratch, then compare after successful exit.

From the repository root on WSL run
python3 tools/make_tables.py > "$scratch/tables.h" && cmp "$scratch/tables.h" tests/tables.h
Only replace the fixture after checking a deliberate design change.
"""
import math
from pathlib import Path
import random
import re
import sys

# Guard the independent translations below against changes in the page.
SOURCE = (
    'let seed=12345\nconst rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296),particles=Array.from({length:2800},()=>[rand(),rand(),rand(),rand(),rand(),rand()])',
    'float h1(vec2 p){uvec2 q=uvec2(ivec2(p))*uvec2(1597334677u,3812015801u);uint n=(q.x^q.y)*1597334677u;n^=n>>15;n*=2246822519u;n^=n>>13;return float(n>>8)/16777216.;}\nfloat vn(vec2 p){vec2 i=floor(p),f=p-i;f=f*f*f*(f*(f*6.-15.)+10.);\n return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}\nfloat fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p+17.3;a*=.5;}return s;}',
    ' uvec3 hs(ivec3 p){uvec3 v=uvec3(p)*uvec3(1664525u)+1013904223u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;v^=v>>16u;v.x+=v.y*v.z;v.y+=v.z*v.x;v.z+=v.x*v.y;return v;}\n vec3 h3(ivec3 p,int m,int s){p=((p%m)+m)%m;return vec3(hs(p+s)>>8u)/16777216.;}',
    ' uint mixer(uint n){n^=n>>15;n*=2246822519u;n^=n>>13;n*=3266489917u;n^=n>>16;return n;}\n vec4 h4(vec2 p){uvec2 q=uvec2(ivec2(p));uint n=mixer(q.x*1597334677u^mixer(q.y*3812015801u));return vec4(uvec4(n,mixer(n+1u),mixer(n+2u),mixer(n+3u))>>8)/16777216.;}',
)
MASK = 2**32 - 1
Q = 65536


def mixer(n):
    n &= MASK
    n = (n ^ (n >> 15)) * 2246822519 & MASK
    n = (n ^ (n >> 13)) * 3266489917 & MASK
    return n ^ (n >> 16)


def h1(x, y):
    n = ((x * 1597334677) ^ (y * 3812015801)) * 1597334677 & MASK
    n = (n ^ (n >> 15)) * 2246822519 & MASK
    return (n ^ (n >> 13)) >> 8


def h3(x, y, z, period, salt):
    a, b, c = [((i % period + salt) * 1664525 + 1013904223) & MASK for i in (x, y, z)]
    for step in range(2):
        if step:
            a, b, c = [i ^ (i >> 16) for i in (a, b, c)]
        a = (a + b * c) & MASK
        b = (b + c * a) & MASK
        c = (c + a * b) & MASK
    return a >> 8, b >> 8, c >> 8


def h4(x, y):
    n = mixer(x * 1597334677 ^ mixer(y * 3812015801))
    return n >> 8, *(mixer(n+i) >> 8 for i in (1, 2, 3))


def vn(x, y):
    i, j = math.floor(x), math.floor(y)
    u, v = [t**3 * (t * (6*t - 15) + 10) for t in (x-i, y-j)]
    a, b = [(1-u)*h1(i, k) + u*h1(i+1, k) for k in (j, j+1)]
    return ((1-v)*a + v*b) / 2**24


def fbm(x, y):
    total = 0
    for octave in range(5):
        total += vn(x, y) / 2**(octave+1)
        x, y = 1.6*x - 1.2*y + 17.3, 1.2*x + 1.6*y + 17.3
    return total


def row(*values):
    print('    {' + ','.join(map(str, values)) + '},')


def check_formulas(page):
    # The page has one inline script containing JS and GLSL template literals.
    # Both languages use the same line and block comment delimiters.
    if page.count('<script>') != 1 or page.count('</script>') != 1:
        sys.exit('Expected a single design script')
    script = page.split('<script>')[1].split('</script>')[0]
    active = re.sub(r'/\*.*?(?:\*/|\Z)|//[^\n]*', ' ', script, flags=re.S)
    if any(active.count('\n' + fragment + '\n') != 1 for fragment in SOURCE):
        sys.exit('Design formulas changed. Review tools/make_tables.py before regeneration.')


def reference(value):
    # Integral answers within four units of a noninteger must be within
    # four units of BOTH adjacent integers. Encode their midpoint doubled.
    scaled = Q * value
    return math.floor(scaled) + math.ceil(scaled)


def main():
    page = (Path(__file__).resolve().parents[1] / 'design/screensavers.html').read_text(encoding='utf8')
    check_formulas(page)
    rng = random.Random(1729)
    print('/* Regenerate with tools/make_tables.py. Test inputs and independent expectations. */')
    print('static const uint32_t words[][6] = {')
    state = 12345
    for _ in range(2800):
        values = []
        for _ in range(6):
            state = (state * 1664525 + 1013904223) & MASK
            values.append(str(state)+'u')
        row(*values)
    print('};')
    print('static const int64_t maths[][10] = {')
    for i in range(1025):
        angle = (2**32-1)*i//1024 - 2**31 if i in (0, 1024) else rng.randrange(-2**31, 2**31)
        root = (2**31-1)*i//1024
        e = 20*Q*i//1024 - 10*Q
        base = i*64
        power = rng.randint(Q, 8*Q) if i not in (0, 1024) else Q+448*i
        t = math.tau * angle / Q
        row(angle, root, e, base, power, *(reference(y) for y in (
            math.sin(t), math.cos(t), math.sqrt(root/Q), math.exp(e/Q), (base/Q)**(power/Q))))
    print('};')
    print('static const int32_t powers[][3] = {')
    for p in (1, round(Q/2.2), round(Q*.52), round(Q*.82), 9*Q, 11*Q, 12*Q,
              -1, -round(Q*1.72), -2*Q):
        bases = range(0, Q+1, 512) if p > 0 else [Q//4, Q, 2**31-1, *range(Q//4, 16*Q, 8192)]
        for b in bases:
            row(b, p, reference((b/Q)**(p/Q)))
    print('};')
    print('static const int32_t samples[][15] = {')
    edges = [-2**31, 2**31-1, -690*Q, 690*Q+123, -1, 0, 1, Q-1, Q, Q+1]
    for i in range(10000):
        x, y, z, salt = [rng.randrange(-2**31, 2**31) for _ in range(4)]
        if i < len(edges):
            x, y = edges[i], edges[-1-i]
        period = i % 193 + 1
        row(x, y, z, period, salt, h1(x, y), *h3(x, y, z, period, salt), *h4(x, y),
            round(vn(x/Q, y/Q)*2**30), round(fbm(x/Q, y/Q)*2**30))
    print('};')
    sys.stdout.flush()


if __name__ == '__main__':
    main()
