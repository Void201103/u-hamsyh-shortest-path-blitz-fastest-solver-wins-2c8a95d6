import os
from heapq import heappop, heappush
from itertools import islice

INF = 1 << 62


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    it = iter(nums)
    n = next(it)
    m = next(it)
    q = next(it)

    ans = [-1] * q

    if m == 0:
        # No edges: only s == t can be answered.
        for i, (s, t) in enumerate(islice(zip(it, it), q)):
            if s == t:
                ans[i] = 0
    else:
        adj = [[] for _ in range(n)]
        for u, v, w in islice(zip(it, it, it), m):
            if u != v:
                adj[u].append((w << 15) | v)

        by_src = {}
        for i, (s, t) in enumerate(islice(zip(it, it), q)):
            if s == t:
                ans[i] = 0
            else:
                d = by_src.get(s)
                if d is None:
                    by_src[s] = {t: [i]}
                else:
                    lst = d.get(t)
                    if lst is None:
                        d[t] = [i]
                    else:
                        lst.append(i)

        dist = [INF] * n
        tgt = [None] * n
        hpush = heappush
        hpop = heappop
        maxw = max(nums[5:3 + 3 * m:3]) if m else 0
        if maxw <= 2:
            # Dial's buckets: shortest simple path has <= n-1 edges, so every
            # settled distance is <= maxw*(n-1); a relaxation adds at most
            # maxw, hence bucket index <= maxw*n. Stale entries from earlier
            # sources are skipped via the seen stamp; buckets are never cleared.
            nb = maxw * n + 1
            buckets = [[] for _ in range(nb)]
            seen = [0] * n
            cur = 0
            for s, targets in by_src.items():
                cur += 1
                for t, idxs in targets.items():
                    tgt[t] = idxs
                seen[s] = cur
                dist[s] = 0
                buckets[0].append(s)
                remaining = len(targets)
                curd = 0
                while remaining:
                    while curd < nb and not buckets[curd]:
                        curd += 1
                    if curd >= nb:
                        break
                    u = buckets[curd].pop()
                    if seen[u] != cur or dist[u] != curd:
                        continue
                    lst = tgt[u]
                    if lst is not None:
                        tgt[u] = None
                        for i in lst:
                            ans[i] = curd
                        remaining -= 1
                        if remaining == 0:
                            break
                    for e in adj[u]:
                        v = e & 32767
                        nd = curd + (e >> 15)
                        if seen[v] != cur:
                            seen[v] = cur
                            dist[v] = nd
                            buckets[nd].append(v)
                        elif nd < dist[v]:
                            dist[v] = nd
                            buckets[nd].append(v)
                for t in targets:
                    tgt[t] = None
            out = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
            with open("/output/" + out, "w") as f:
                f.write("\n".join(map(str, ans)))
            return
        for s, targets in by_src.items():
            for t, idxs in targets.items():
                tgt[t] = idxs
            dist[s] = 0
            heap = [s]
            touched = [s]
            remaining = len(targets)
            while heap:
                e0 = hpop(heap)
                d = e0 >> 15
                u = e0 & 32767
                if d != dist[u]:
                    continue
                lst = tgt[u]
                if lst is not None:
                    tgt[u] = None
                    for i in lst:
                        ans[i] = d
                    remaining -= 1
                    if remaining == 0:
                        break
                for e in adj[u]:
                    v = e & 32767
                    nd = d + (e >> 15)
                    if nd < dist[v]:
                        touched.append(v)
                        dist[v] = nd
                        hpush(heap, (nd << 15) | v)
            for v in touched:
                dist[v] = INF
            for t in targets:
                tgt[t] = None

    out = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out, "w") as f:
        f.write("\n".join(map(str, ans)))


main()
