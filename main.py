from os import listdir, _exit
from _heapq import heappop, heappush, heapify
from itertools import islice
import _json

INF = 1 << 62


class _Ctx:
    object_hook = None
    object_pairs_hook = None
    parse_int = int
    parse_float = float
    parse_constant = float
    strict = True
    memo = {}


_scan = _json.make_scanner(_Ctx())
_tr = str.maketrans(" \n", ",,")


def main():
    name = listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read()
    try:
        # Fast path: the C JSON scanner parses the whole integer stream.
        # Any format it rejects (tabs, repeated spaces, leading zeros)
        # falls back to the plain split parser below.
        nums = _scan("[" + data.decode().rstrip().translate(_tr) + "]", 0)[0]
    except Exception:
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
        # Packed adjacency: one int per edge, (weight << 15) | head.
        # Node ids stay below 2**15 (at most 25,000 nodes), so a heap
        # entry (distance << 15) | node orders by distance then node,
        # and exact big-integer distances survive untouched.
        adj = [[] for _ in range(n)]
        for u, v, w in islice(zip(it, it, it), m):
            if u != v:
                adj[u].append((w << 15) | v)

        # Group queries by source; each distinct target is settled once
        # per source no matter how many queries ask for it.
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
        maxw = max(nums[5:3 + 3 * m:3])
        if maxw <= 2 and len(by_src) * (maxw * n + 1) <= 400000:
            # Dial's buckets for tiny weights: a shortest simple path has
            # at most n-1 edges, so settled distances stay within
            # maxw*(n-1) and bucket indexes within maxw*n. Stale entries
            # from earlier sources are skipped via the seen stamp;
            # buckets are never cleared. The source-count guard keeps
            # the empty-bucket scan from dominating many-source cases,
            # which take the heap path instead.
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
                            if adj[v] or tgt[v] is not None:
                                buckets[nd].append(v)
                        elif nd < dist[v]:
                            dist[v] = nd
                            if adj[v] or tgt[v] is not None:
                                buckets[nd].append(v)
                for t in targets:
                    tgt[t] = None
        else:
            for s, targets in by_src.items():
                for t, idxs in targets.items():
                    tgt[t] = idxs
                dist[s] = 0
                touched = [s]
                remaining = len(targets)
                if len(adj[s]) > 32:
                    # Hub source: its packed edges already are heap
                    # entries at distance weight, so heapify in C
                    # instead of pushing each neighbour.
                    heap = list(adj[s])
                    heapify(heap)
                    for e in adj[s]:
                        v = e & 32767
                        d = e >> 15
                        if d < dist[v]:
                            if dist[v] == INF:
                                touched.append(v)
                            dist[v] = d
                else:
                    heap = [s]
                while heap:
                    e0 = heappop(heap)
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
                        # Inline single-out chains: a non-target node
                        # with one outgoing edge never needs the heap;
                        # walk through it, recording its distance so a
                        # later shorter entry re-walks and a worse one
                        # stops. Zero-weight cycles stop on the
                        # nd < dist test once distances repeat.
                        while nd < dist[v] and tgt[v] is None and len(adj[v]) == 1:
                            if dist[v] == INF:
                                touched.append(v)
                            dist[v] = nd
                            e = adj[v][0]
                            v = e & 32767
                            nd += e >> 15
                        if nd < dist[v]:
                            if dist[v] == INF:
                                touched.append(v)
                            dist[v] = nd
                            # Sinks that nobody asked for never need
                            # settling; their distance is final in dist.
                            if adj[v] or tgt[v] is not None:
                                heappush(heap, (nd << 15) | v)
                for v in touched:
                    dist[v] = INF
                for t in targets:
                    tgt[t] = None

    out = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out, "w") as f:
        f.write("\n".join(map(str, ans)))
    _exit(0)


main()
