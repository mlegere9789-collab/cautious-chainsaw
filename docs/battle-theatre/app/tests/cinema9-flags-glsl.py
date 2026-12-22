# Native run of the flag cloth's GLSL (app/src/crowd/flag-shader.mjs: flagCloth, flagAlb, flagStar) on Mesa's llvmpipe (software; reached through Xvfb and GLX with the standard library only, as tests/crowd-lod-glsl.py does).
# Nothing here is a browser or a real-GPU result. What it settles, on the real shader text:
#   1. the national colour has 13 stripes (red first), a blue canton 42 percent of the fly and 7 stripes deep, and the statutory number of stars for the date: 34 before 4 July, 35 from it (blobs counted in the canton);
#   2. the battle flag has the saltire in the documented colours and 12 or 13 stars by the scenario (blobs counted inside the blue arms); the regimental colours, the Irish green and the ambulance flag stay the marked GAP: one flat colour (lilac or green) with the hatching and nothing else (at most two colours, no star);
#   3. the cloth hangs in a calm (the fly end well under the hoist, near the staff), streams downwind in a breeze (the fly end along the wind in the bearer's own frame, whatever his heading), does not move at the staff and moves more with the distance from it, waves with the clock, and the normal follows the ripple.
#   python3 -I docs/battle-theatre/app/tests/cinema9-flags-glsl.py [--out report.json]        Exit 0 when every check passed.
import os, sys, json, subprocess, tempfile, shutil, math, ctypes as C
HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.abspath(os.path.join(HERE, '..', '..'))
src = open(os.path.join(HERE, 'crowd-lod-glsl.py'), encoding='utf8').read()
exec(compile(src[:src.index('# ---- 2. the five programs')].replace("sys.path.insert(0, HERE); import crowd_lod_dither as D", "sys.path.insert(0, HERE)").replace("ref = D.load_ref(out)", "ref = None"), 'crowd-lod-glsl-head', 'exec'))   # the context and the helpers
dump = subprocess.run(['node', os.path.join(HERE, 'cinema9-flags-dump.mjs'), out], capture_output=True, text=True); assert dump.returncode == 0, dump.stderr
FL = rd('flag.glsl'); K = json.load(open(os.path.join(out, 'const.json')))
VS = '#version 300 es\nvoid main() { vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2); gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0); }'
PRE = '#version 300 es\nprecision highp float; precision highp int;\nvec3 rotY(float h, vec3 v) { float c = cos(h); float s = sin(h); return vec3(v.x * c + v.z * s, v.y, -v.x * s + v.z * c); }\nout vec4 o;\n'
FS_ALB = PRE + FL + 'uniform int uKind; uniform vec2 uWin;\nvoid main() { vec2 uv = gl_FragCoord.xy / uWin; vec3 c = flagAlb(uKind, vec2(uv.x, 1.0 - uv.y)); o = vec4(pow(c, vec3(1.0 / 2.2)), 1.0); }'
FS_CLOTH = PRE + FL + 'uniform vec4 uIn; uniform vec3 uAx; uniform vec3 uSp; uniform vec3 uFd; uniform int uOut;\nvoid main() { vec3 sp = uSp, sn = vec3(0.0, 0.0, 1.0); flagCloth(sp, sn, uAx, uFd, uIn.x, uIn.y); vec3 r = uOut == 0 ? sp - uAx : sn; o = vec4(clamp(r * 0.25 + 0.5, 0.0, 1.0), 1.0); }'
res = {'ok': False, 'errors': [], 'checks': {}}
def fail(m): res['errors'].append(m); print('FAIL', m)
def ok(name, cond, detail=''):
    res['checks'][name] = bool(cond)
    if not cond: fail(name + (': ' + str(detail) if detail else ''))
glUniform1i = F('glUniform1i', None, i32, i32); glUniform2f = F('glUniform2f', None, i32, C.c_float, C.c_float); glUniform3f = F('glUniform3f', None, i32, C.c_float, C.c_float, C.c_float); glUniform4f = F('glUniform4f', None, i32, C.c_float, C.c_float, C.c_float, C.c_float)
W, H = 256, 192
fb, rb = u32(), u32(); glGenFramebuffers(1, C.byref(fb)); glBindFramebuffer(0x8D40, fb.value); glGenRenderbuffers(1, C.byref(rb)); glBindRenderbuffer(0x8D41, rb.value); glRenderbufferStorage(0x8D41, 0x8058, 320, 240)
glFramebufferRenderbuffer(0x8D40, 0x8CE0, 0x8D41, rb.value); assert glCheckFramebufferStatus(0x8D40) == 0x8CD5; glViewport(0, 0, 320, 240)
LA = link(VS, FS_ALB); LC = link(VS, FS_CLOTH)
if not (LA['ok'] and LC['ok']): print(LA, LC); fail('the flag test programs did not compile'); sys.exit(1)
PA, PC = LA['prog'], LC['prog']
# uFlagA / uFlagB are declared by FLAG_GLSL: the cloth reads the wind and the clock from uFlagA, the stars from uFlagB
uA, uB = glGetUniformLocation(PA, b'uFlagA'), glGetUniformLocation(PA, b'uFlagB'); cA = glGetUniformLocation(PC, b'uFlagA')
def alb(kind, stars=34, anv=13):
    glUseProgram(PA); glUniform1i(glGetUniformLocation(PA, b'uKind'), kind); glUniform2f(glGetUniformLocation(PA, b'uWin'), W, H); glUniform4f(uB, stars, anv, 0, 0)
    glViewport(0, 0, W, H); glClearColor(0, 0, 0, 0); glClear(0x4000); glDrawArrays(4, 0, 3) if False else glDrawArrays(0x0004, 0, 3)
    b = (C.c_ubyte * (W * H * 4))(); glReadPixels(0, 0, W, H, 0x1908, 0x1401, b); d = bytes(b); return [[tuple(d[(y * W + x) * 4:(y * W + x) * 4 + 3]) for x in range(W)] for y in range(H)]     # row 0 = the bottom of the picture (GL): flip so that row 0 is the hoist's top
def flip(img): return img[::-1]
def blobs(img, test, x0, x1, y0, y1):          # 4-connected components of the pixels satisfying `test` inside the box, with their sizes
    seen, out = set(), []
    for y in range(y0, y1):
        for x in range(x0, x1):
            if (x, y) in seen or not test(img[y][x]): continue
            st, n = [(x, y)], 0; seen.add((x, y))
            while st:
                cx, cy = st.pop(); n += 1
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = cx + dx, cy + dy
                    if x0 <= nx < x1 and y0 <= ny < y1 and (nx, ny) not in seen and test(img[ny][nx]): seen.add((nx, ny)); st.append((nx, ny))
            out.append(n)
    return out
hexrgb = lambda lin3: tuple(round(255 * float(v) ** (1 / 2.2)) for v in lin3)
RED, WHITE, BLUE = hexrgb(K['red']), hexrgb(K['white']), hexrgb(K['blue']); near = lambda a, b, t=6: all(abs(a[i] - b[i]) <= t for i in range(3))
# 1. the national colour
for stars in (34, 35):
    img = flip(alb(1, stars)); stripes = [img[int((k + 0.5) / 13 * H)][W - 4] for k in range(13)]
    ok(f'national, {stars} stars: 13 stripes, red first, alternating, in the product colours', all(near(stripes[k], RED if k % 2 == 0 else WHITE) for k in range(13)), stripes)
    cw, ch = round(W * 0.42), round(H * 7 / 13); ok(f'national, {stars} stars: the canton is blue (42 percent of the fly, 7 stripes deep)', near(img[ch - 3][3], BLUE) and near(img[ch + 3][3], RED if 7 % 2 == 0 else WHITE) and near(img[3][cw - 3], BLUE) and not near(img[3][cw + 4], BLUE), (img[ch - 3][3], img[ch + 3][3]))
    n = blobs(img, lambda p: near(p, WHITE, 40), 0, cw - 1, 0, ch - 1); n = [b for b in n if b >= 4]
    ok(f'national: {stars} stars counted in the canton', len(n) == stars, len(n))
# the guidon is the national pattern
ok('the guidon (kind 5) is drawn with the national pattern', flip(alb(5, 34))[3][3] == flip(alb(1, 34))[3][3] and flip(alb(5, 34))[100][200] == flip(alb(1, 34))[100][200])
# 2. the battle flag and the gaps
ANVR, ANVB = hexrgb(K['anvRed']), hexrgb(K['anvBlue'])
for anv in (12, 13):
    img = flip(alb(4, 34, anv)); ok(f'battle flag: red field, blue arms with a white edge ({anv} stars)', near(img[5][128], ANVR) and near(img[42][56], ANVB, 40) and near(img[100][2], ANVR) and not near(img[42][56], ANVR, 40), (img[5][128], img[42][56]))
    n = [b for b in blobs(img, lambda p: near(p, WHITE, 40), 0, W, 0, H) if 6 <= b < 600]; ok(f'battle flag: {anv} stars (blobs of white inside the blue arms)', len(n) == anv, n)
for kind, name in ((2, 'Union regimental'), (3, 'Irish green'), (6, 'ambulance')):
    img = flip(alb(kind)); cols = {p for row in img for p in row}; ok(f'{name} colour: the marked gap, flat colour and hatching only (at most 2 colours)', len(cols) <= 2, len(cols))
    ok(f'{name} colour: no star, stripe or device (no white, red or blue of the product flags)', not any(near(p, c, 20) for p in cols for c in (RED, WHITE, BLUE, ANVR, ANVB)), cols)
g2 = sorted({p for row in flip(alb(2)) for p in row}); ok('the Union regimental colour is the marked gap colour, hatched: exactly two colours, the gap colour and 0.6 of it', len(g2) == 2 and near(max(g2, key=sum), hexrgb(K['gap'])) and near(min(g2, key=sum), tuple(round(255 * (0.6 * float(v) ** 1.0) ** (1 / 2.2)) for v in K['gap'])), g2)
for kind, name in ((3, 'Irish green'), (6, 'ambulance')): ok(f'the {name} cloth is hatched too (two colours, not one flat sheet)', len({p for row in flip(alb(kind)) for p in row}) == 2)
# 3. the cloth
def cloth(u, yaw, wind, speed, t, out=0, fd=(1, 0, 0), sp_y=-0.5):
    glUseProgram(PC); ax = (0.0, 1.9, 0.0); glUniform4f(cA, wind[0], wind[1], speed, t); glUniform4f(glGetUniformLocation(PC, b'uIn'), u, yaw, 0, 0); glUniform3f(glGetUniformLocation(PC, b'uAx'), *ax)
    glUniform3f(glGetUniformLocation(PC, b'uSp'), ax[0] + u * 1.9, ax[1] + sp_y, ax[2]); glUniform3f(glGetUniformLocation(PC, b'uFd'), *fd); glUniform1i(glGetUniformLocation(PC, b'uOut'), out)
    glViewport(0, 0, 4, 4); glClear(0x4000); glDrawArrays(0x0004, 0, 3); b = (C.c_ubyte * 16)(); glReadPixels(1, 1, 1, 1, 0x1908, 0x1401, b); return tuple((b[i] / 255 - 0.5) * 4 for i in range(3))
calm = cloth(1.0, 0.0, (0, 1), 0.0, 5.0); ok('calm: the fly end hangs under the hoist (more than 1.2 m under the staff top height of the cloth) and near the staff', calm[1] < -1.2 and abs(calm[0]) < 0.45, calm)
st0 = cloth(0.0, 0.0, (0, 1), 6.0, 5.0); ok('at the staff the cloth does not move, whatever the wind', abs(st0[0]) < 0.03 and abs(st0[1] + 0.5) < 0.03 and abs(st0[2]) < 0.03, st0)
for yaw in (0.0, 1.0, 2.5, -1.7):
    w = (0.0, 1.0); wl = (w[0] * math.cos(-yaw) + w[1] * math.sin(-yaw), -w[0] * math.sin(-yaw) + w[1] * math.cos(-yaw)); wl = (wl[0], wl[1])   # rotY(-yaw): x' = x c + z s, z' = -x s + z c with c = cos(-yaw)
    c, s = math.cos(-yaw), math.sin(-yaw); wl = (w[0] * c + w[1] * s, -w[0] * s + w[1] * c); r = cloth(1.0, yaw, w, 7.0, 5.0)
    dot = (r[0] * wl[0] + r[2] * wl[1]); ok(f'breeze, bearer heading {yaw:+.1f}: the fly end streams along the wind in the bearer\'s own frame (it is mostly along it and more than 1.2 m from the staff)', dot > 1.2 and abs(r[1] + 0.5) < 0.3, (r, wl))
ps = [cloth(1.0, 0.0, (0, 1), 6.0, t) for t in (5.0, 5.31, 5.7, 6.2)]; ok('the cloth waves with the clock: at four clocks within 1.2 s the fly end moves by more than 0.12 m between the extremes', max(math.dist(a, b) for a in ps for b in ps) > 0.12, ps)
amp = lambda u: max(abs(cloth(u, 0.0, (0, 1), 6.0, t)[0]) for t in (5.0, 5.31, 5.7, 6.2)); ok('the ripple grows with the distance from the staff (the largest sideways swing at u = 0.3 is under that at u = 1)', amp(0.3) < amp(1.0), (amp(0.3), amp(1.0)))
n0 = cloth(1.0, 0.0, (0, 1), 6.0, 5.0, out=1); n1 = cloth(1.0, 0.0, (0, 1), 6.0, 5.3, out=1); ok('the normal follows the ripple: it turns with the clock and stays a unit vector across the fly', math.dist(n0, n1) > 0.05 and abs(math.sqrt(sum(v * v for v in n0)) - 1) < 0.15, (n0, n1))
res['ok'] = not res['errors']; res['context'] = res.get('context')
if arg('--out'): json.dump(res, open(arg('--out'), 'w'), indent=1)
cleanup(); print('RESULT', 'ok' if res['ok'] else 'FAILED', f"({sum(res['checks'].values())} of {len(res['checks'])} checks)"); sys.exit(0 if res['ok'] else 1)
