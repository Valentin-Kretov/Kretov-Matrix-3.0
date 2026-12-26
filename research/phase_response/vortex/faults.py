from check import *


def localtest(L):
    G, s, loc = setup(L)
    s = start(s, loc)
    for _ in range(4 * L):
        s = tick(G, s)
    frame = [s]
    for _ in range(4):
        frame.append(tick(G, frame[-1]))
    assert frame[4] == s
    H = Counter()
    for u in G:
        for v in "-0+":
            if v == s[u]:
                continue
            diff = {u: v}
            for t in range(1, 13):
                p, q = frame[(t - 1) % 4], frame[t % 4]
                new = {}
                for k in set().union(*(G[x] for x in diff)):
                    d = sg(diff.get(j, p[j]) for j in G[k])
                    if k[1] not in axis:
                        d = negate(d)
                    if d != q[k]:
                        new[k] = d
                diff = new
                if t == 4:
                    at4 = dict(diff)
                if not diff:
                    break
            if diff:
                assert (
                    u[1] == CENTER
                    and v == negate(s[u])
                    and diff == at4
                    and u[0][0] in (0, 1, L // 2, L // 2 + 1)
                )
            else:
                assert t <= 5
            H[u[1][0], t if not diff else "miss"] += 1
    assert sum(H.values()) == 48 * L**3 and H[CENTER, "miss"] == 4 * L**2
    print(L, H, flush=True)


for L in (4, 6):
    localtest(L)
