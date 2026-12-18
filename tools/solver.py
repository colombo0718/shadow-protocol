"""獨立的規則實作（Python）：算每關的最短解與動作序列。

用途：和遊戲引擎（game.html）交叉驗證——規則寫了兩份、各自獨立實作，regress.py 會抓出不一致。
規則來源：docs/SP遊戲設計_攻防全循環.md（§11 光區、§16 鑰匙／鎖／惡意封包）。改規則時兩邊都要改。
"""
import json, math, heapq, re, os

PACKET_RANGE = 5
DV = {0: (1, 0), 2: (0, 1), 4: (-1, 0), 6: (0, -1)}   # 面向值 0/2/4/6 → 向量（y 向下）
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_campaign(path=None):
    path = path or os.path.join(ROOT, "campaign.js")
    src = open(path, encoding="utf-8").read()
    i = src.rindex("const CAMPAIGN = {"); j = src.index("if (typeof module", i)
    levels = {}
    for line in src[i:j].split("\n"):
        m = re.match(r'\s*"(\d+-\d+)": (\{.*\}),\s*$', line)
        if m: levels[m.group(1)] = json.loads(m.group(2))
    expected = len(re.findall(r'^\s*"\d+-\d+":', src[i:j], re.M))
    assert levels and len(levels) == expected, f"campaign.js 有 {expected} 關，但只解析出 {len(levels)} 關（每關要在同一行、以逗號結尾）"
    return levels


def line_cells(x0, y0, x1, y1):
    """Bresenham，不含起點與終點（與 game.html 的 lineCells 相同）。"""
    c = []; dx = abs(x1 - x0); sx = 1 if x0 < x1 else -1; dy = -abs(y1 - y0); sy = 1 if y0 < y1 else -1
    e = dx + dy; x, y = x0, y0
    while True:
        if not (x == x0 and y == y0) and not (x == x1 and y == y1): c.append((x, y))
        if x == x1 and y == y1: break
        e2 = 2 * e
        if e2 >= dy: e += dy; x += sx
        if e2 <= dx: e += dx; y += sy
    return c


def solve(L):
    """回傳 (最短步數, 動作序列)；步數＝前進＋破壞（轉向不算）。無解回傳 (None, [])。"""
    C, R = L["grid"]["cols"], L["grid"]["rows"]
    W = {tuple(w) for w in L["walls"]}
    locks = {(l["x"], l["y"]): l["id"] for l in L.get("locks", [])}
    keys = {(k["x"], k["y"]): k["id"] for k in L.get("keys", [])}
    bulbs = L["bulbs"]; P = L.get("tools", {}).get("packet", 0)
    cache = {}

    def lit(off):
        if off in cache: return cache[off]
        s = set()
        for i, b in enumerate(bulbs):
            if off >> i & 1: continue
            for y in range(R):
                for x in range(C):
                    if (x, y) in W: continue
                    if math.hypot(x - b["x"], y - b["y"]) - 0.3 > b["r"]: continue
                    if any(c in W for c in line_cells(b["x"], b["y"], x, y)): continue
                    s.add((x, y))
        cache[off] = s
        return s

    n = L["ninja"]; t = (L["data"][0]["x"], L["data"][0]["y"])
    start = (n["x"], n["y"], n.get("dir", 0), 0, 0, 0)          # x, y, 面向, 已取鑰匙, 癱瘓燈泡, 已用封包
    dist = {start: 0}; parent = {}; pq = [(0, start)]
    while pq:
        d, s = heapq.heappop(pq)
        if dist.get(s, 1e9) < d: continue
        x, y, dr, pk, off, used = s
        if (x, y) == t:
            acts = []; c = s
            while c in parent: c, a = parent[c]; acts.append(a)
            return d, acts[::-1]

        def push(ns, nd, act):
            if nd < dist.get(ns, 1e9): dist[ns] = nd; parent[ns] = (s, act); heapq.heappush(pq, (nd, ns))

        push((x, y, (dr + 2) % 8, pk, off, used), d, "right")
        push((x, y, (dr - 2) % 8, pk, off, used), d, "left")
        vx, vy = DV[dr]; tx, ty = x + vx, y + vy
        if 0 <= tx < C and 0 <= ty < R and (tx, ty) not in W:
            ok = not ((tx, ty) in locks and not (pk >> locks[(tx, ty)] & 1))
            if ok and (tx, ty) not in lit(off):                  # 踩到亮格＝失敗，不是合法的下一步
                npk = pk | (1 << keys[(tx, ty)]) if (tx, ty) in keys else pk
                push((tx, ty, dr, npk, off, used), d + 1, "forward")
        if used < P:
            for i in range(1, PACKET_RANGE + 1):
                cx, cy = x + vx * i, y + vy * i
                if not (0 <= cx < C and 0 <= cy < R) or (cx, cy) in W: break
                if (cx, cy) in locks and not (pk >> locks[(cx, cy)] & 1): break
                hit = next((bi for bi, b in enumerate(bulbs) if (b["x"], b["y"]) == (cx, cy) and not (off >> bi & 1)), None)
                if hit is not None:
                    push((x, y, dr, pk, off | (1 << hit), used + 1), d + 1, "shoot"); break
    return None, []


if __name__ == "__main__":
    for k, L in load_campaign().items():
        steps, acts = solve(L)
        print(k, L["name"], "最短", steps, "（關卡資料 minSteps＝%s）" % L.get("minSteps"), "" if steps == L.get("minSteps") else "  <-- 不一致")
