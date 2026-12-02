# MIT checkers engine.
import json, os
from urllib.request import Request, urlopen
U = os.environ["MAKEFUN_ENV_URL"]
F = "abcdefgh"
D4 = ((1, 1), (1, -1), (-1, 1), (-1, -1))
TT = {}
ND = [0]
INF = 10 ** 9
PS = (5,5,5,5,6,6,6,6,12,16,16,12,18,22,22,18,24,28,28,24,30,34,34,30,36,36,36,36,42,42,42,42)
def post(p, b):
  r = Request(U + p, data=json.dumps(b).encode())
  with urlopen(r) as x:
    return json.load(x)
def rc(i):
  r = i // 4; return (i % 4) * 2 + r % 2, r
def ix(f, r):
  return r * 4 + f // 2 if 0 <= f < 8 and 0 <= r < 8 and (f + r) % 2 == 0 else -1
def nm(i):
  f, r = rc(i); return F[f] + str(r + 1)
def jmp(b, i, p, foe, last, path, caps, out):
  f, r = rc(i)
  hit = 0
  fw = 1 if p == "b" else -1
  for df, dr in (D4 if p.isupper() else ((1, fw), (-1, fw))):
    m, l = ix(f + df, r + dr), ix(f + 2 * df, r + 2 * dr)
    if m < 0 or l < 0 or b[m] not in foe or b[l] != ".":
      continue
    hit = 1
    nb = b[:]
    nb[i] = nb[m] = "."
    nb[l] = p
    if p.islower() and r + 2 * dr == last:
      out.append((path + (l,), caps + (m,), 1))
    else:
      jmp(nb, l, p, foe, last, path + (l,), caps + (m,), out)
  if not hit and caps:
    out.append((path, caps, 0))
def gen(b, s):
  mine, foe = ("bB", "wW") if s == "b" else ("wW", "bB")
  last = 7 if s == "b" else 0
  out = []
  for i, p in enumerate(b):
    if p in mine:
      jmp(b, i, p, foe, last, (i,), (), out)
  if out:
    return out
  fw = 1 if s == "b" else -1
  for i, p in enumerate(b):
    if p in mine:
      f, r = rc(i)
      for df, dr in (D4 if p.isupper() else ((1, fw), (-1, fw))):
        l = ix(f + df, r + dr)
        if l >= 0 and b[l] == ".":
          out.append(((i, l), (), 1 if p.islower() and r + dr == last else 0))
  return out
def apl(b, mv):
  path, caps, crown = mv
  nb = b[:]
  p = nb[path[0]]
  nb[path[0]] = "."
  for c in caps:
    nb[c] = "."
  nb[path[-1]] = p.upper() if crown else p
  return nb
def ev(b):
  s = t = 0
  for i, p in enumerate(b):
    if p == ".":
      continue
    t += 1
    if p == "b":
      s += 100 + PS[i]
    elif p == "w":
      s -= 100 + PS[31 - i]
    else:
      s += 292 + PS[i] // 6 if p == "B" else -292 - PS[31 - i] // 6
  if t <= 14:
    s += s * (14 - t) // 28
  return s
def sr(b, s, d, a, z, q, ply):
  ND[0] += 1
  if q >= 40:
    return 0
  mv = gen(b, s)
  if not mv:
    return -100000 + ply
  if d <= 0:
    if mv[0][1] and ply < 24:
      d = 1
    else:
      v = ev(b)
      return v if s == "b" else -v
  o = "w" if s == "b" else "b"
  key = ("".join(b), s, d)
  hit = TT.get(key)
  mv.sort(key=lambda m: (m != hit, -sum(300 if b[c].isupper() else 100 for c in m[1])))
  best, bm = -INF, None
  for n, m in enumerate(mv):
    nb = apl(b, m)
    qq = 0 if m[1] else q + 1
    if n == 0:
      v = -sr(nb, o, d - 1, -z, -a, qq, ply + 1)
    else:
      v = -sr(nb, o, d - 1, -a - 1, -a, qq, ply + 1)
      if a < v < z:
        v = -sr(nb, o, d - 1, -z, -a, qq, ply + 1)
    if v > best:
      best, bm = v, m
    a = max(a, v)
    if a >= z:
      break
  TT[key] = bm
  return best
CUR = [-1]
def choose(pos, legal, game):
  w = pos.split()
  b, s, q = list(w[0]), w[1], int(w[2])
  if len(legal) == 1:
    return legal[0]
  if game != CUR[0]:
    TT.clear()
    CUR[0] = game
  ND[0] = 0
  o = "w" if s == "b" else "b"
  cand = []
  for mv in gen(b, s):
    t = "".join(nm(i) for i in mv[0])
    if t in legal:
      cand.append((t, apl(b, mv), 0 if mv[1] else q + 1))
  if not cand:
    return legal[0]
  best = cand[0][0]
  for d in range(1, 15):
    cur, bv, a = None, -INF, -INF
    for t, nb, qq in cand:
      v = -sr(nb, o, d - 1, -INF, -a, qq, 1)
      if v > bv:
        bv, cur = v, t
      a = max(a, v)
    if cur:
      best = cur
      cand.sort(key=lambda t: t[0] != best)
    if ND[0] > 6500:
      break
  return best
while True:
  g = post("/game", {})
  if g["status"] == "done":
    break
  while g["status"] == "your_move":
    g = post("/move", {"game": g["game"], "move": choose(g["position"], g["legal_moves"], g["game"])})
print("done", g.get("wins"), g.get("draws"), g.get("losses"))
