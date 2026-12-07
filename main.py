# MIT
import json, os
import urllib.request as R
U = os.getenv("MAKEFUN_ENV_URL")
TT = {}; ND = [0]
INF = 999999; BUD = 20000
PS = "(((())))/33/5995;??;CGGCKKKKMMMM"
def post(p, b):
  with R.urlopen(R.Request(U + p, data=json.dumps(b).encode())) as x:
    return json.load(x)
ST = [[] for _ in range(32)]
JP = [[] for _ in range(32)]
for i in range(32):
  r = i // 4
  f = (i % 4) * 2 + r % 2
  for df, dr in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
    f2, r2, f3, r3 = f + df, r + dr, f + 2 * df, r + 2 * dr
    if 0 <= f2 < 8 and 0 <= r2 < 8:
      m = r2 * 4 + f2 // 2
      ST[i].append((dr, m))
      if 0 <= f3 < 8 and 0 <= r3 < 8:
        JP[i].append((dr, m, r3 * 4 + f3 // 2))
def jmp(b, i, p, path, caps, out):
  fw = 1 if p == "b" else -1; mark = len(out)
  for dr, m, l in JP[i]:
    if (p.islower() and dr != fw) or b[m] not in ("wW" if p in "bB" else "bB") or b[l] != ".":
      continue
    nb = b[:]
    nb[i] = nb[m] = "."
    nb[l] = p
    if p.islower() and l // 4 == (7 if p in "bB" else 0):
      out.append((path + (l,), caps + (m,), 1))
    else:
      jmp(nb, l, p, path + (l,), caps + (m,), out)
  if len(out) == mark and caps:
    out.append((path, caps, 0))
def gen(b, s):
  mine = "bB" if s == "b" else "wW"; last = 7 if s == "b" else 0
  fw = 1 if s == "b" else -1
  out, qui = [], []
  for i, p in enumerate(b):
    if p in mine:
      jmp(b, i, p, (i,), (), out)
      for dr, l in ST[i]:
        if (p.isupper() or dr == fw) and b[l] == ".":
          qui.append(((i, l), (), 1 if p.islower() and l // 4 == last else 0))
  return out or qui
def apl(b, mv):
  path, caps, crown = mv
  nb = b[:]; p = nb[path[0]]; nb[path[0]] = "."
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
    g = 1 if p in "bB" else -1
    v = ord(PS[i if g > 0 else 31 - i]) - 35
    s += g * (310 + v // 4) if p.isupper() else g * (100 + v)
  if t <= 14: s += s * (14 - t) // 20
  return s
def sr(b, s, d, a, z, q, ply):
  ND[0] += 1
  if ND[0] > BUD: raise StopIteration
  if q >= 40: return 0
  mv = gen(b, s)
  if not mv: return -100000 + ply
  if d <= 0:
    if mv[0][1] and ply < 24:
      d = 1
    else:
      v = ev(b)
      return v if s == "b" else -v
  o = "w" if s == "b" else "b"
  key = "".join(b) + s + chr(d)
  hit = TT.get(key)
  bm = hit[3] if hit else None
  if hit and hit[0] >= d:
    hv, hf = hit[1], hit[2]
    if hf == 0: return hv
    if hf == 1: a = max(a, hv)
    if hf == 2: z = min(z, hv)
    if a >= z: return hv
  mv.sort(key=lambda m: (m != bm, -sum(300 if b[c] in "BW" else 100 for c in m[1])))
  a0, best = a, -INF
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
    if a >= z: break
  TT[key] = (d, best, 2 if best <= a0 else 1 if best >= z else 0, bm)
  return best
def choose(pos, L):
  w = pos.split()
  b, s, q = list(w[0]), w[1], int(w[2])
  if len(L) == 1: return L[0]
  if len(TT) > 1000000: TT.clear()
  ND[0] = 0
  o = "w" if s == "b" else "b"
  cand = []
  for mv in gen(b, s):
    t = "".join("abcdefgh"[(i % 4) * 2 + (i // 4) % 2] + str(i // 4 + 1) for i in mv[0])
    if t in L:
      cand.append((t, apl(b, mv), 0 if mv[1] else q + 1))
  if not cand: return L[0]
  best = cand[0][0]
  for d in range(1, 17):
    cur, bv, a = None, -INF, -INF
    try:
      for t, nb, qq in cand:
        v = -sr(nb, o, d - 1, -INF, -a, qq, 1)
        if v > bv:
          bv, cur = v, t
        a = max(a, v)
    except StopIteration:
      break
    if cur:
      best = cur
      cand.sort(key=lambda t: t[0] != best)
  return best
while True:
  g = post("/game", {})
  if g["status"] == "done": break
  while g["status"] == "your_move":
    g = post("/move", {"game": g["game"], "move": choose(g["position"], g["legal_moves"])})
