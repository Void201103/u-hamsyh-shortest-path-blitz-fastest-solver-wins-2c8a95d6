# FEED_CHECK — Shortest Path Blitz (u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Checked live 2026-12-12 ~10:25 WIB via `GET /api/competitions/<slug>/live`
and `GET /api/competitions/<slug>/leaderboard` before any submit.

## 1. Live feed / leaderboard read

- 5,743 entries on the board; 5,578 pass every dev case; 1,869 carry a
  timed dev `cpu_us` (the rest are untimed, not ranked below timed ones).
- Rank key is `cpu_us` (trimmed-mean CPU, net of a do-nothing control);
  the dev board is provisional and practice-heavy, while the final runs
  10 hidden cases (reach <= 160,000 each) and only the 9 fastest in the
  qualifying trial contest the heat.
- Strongest timed entries and why they are strong (from their public
  titles, which name their techniques):
  1. hayden-tse — 68.6 ms — slim entry, lazy helpers, large f-string
     `_json` parsing, hub heapify, dict adjacency.
  2. marcus-rashford — 73.5 ms — streamed `_json` parsing, delta
     adjacency, deferred heappushpop, flipped-chain Dijkstra, lazy
     Dial/bidirectional/many-source paths, POSIX `_exit`.
  3. akdeaso — 86.2 ms — `_json` packed adjacency, inline-chain and
     sink-skip Dijkstra, source-seeded chains, bidirectional repeats,
     Dial for ties.
  Rank 9 sits at 96.9 ms, rank 50 at 146.2 ms, rank 250 at 187.4 ms:
  the timed field is deep, so a plain per-source heapq Dijkstra
  (the house reference shape) is not competitive by itself.

## 2. Why this entry is competitive (measured, same machine)

The solver was reworked against exactly the techniques the leaders
name, and measured before/after on this machine (Python 3.12; the
grader pins 3.13, which is not installed here, so grade-local could
not run — the 4 dev examples were run directly instead):

- C `_json` scanner parsing with a plain-split fallback for any format
  it rejects (tabs, repeated spaces, leading zeros): parse of the
  practice case 15.3 ms -> 9.0 ms; importing `json` instead would cost
  ~8 ms, so `_json` is imported directly.
- Packed-edge adjacency `(weight << 15) | head`, grouped queries per
  source with early exit, inline single-out chains, sink-skip,
  hub-source heapify seeding, Dial buckets for weights <= 2 (guarded
  so many-source cases take the heap path), no-edge fast path, and
  `_exit(0)` after writing.
- Practice case wall time: reference-shape Dijkstra 142.9 ms,
  previous solver 111.9 ms, this solver 96.5-98.9 ms median
  (1.48x the reference shape). All 4 dev examples match their
  reference outputs exactly.
- Synthetic hidden-pattern cases (chain 20k, grid 125x125, ties
  0/1/2, 458 small components, 50k repeated-pair queries, no-edge,
  fan-out hub, random 15k/30k, max-size 25k/60k/50k) all produce
  byte-identical output to the previous solver and run 8-19% faster;
  the max-size case takes 212 ms locally against a 1.65 s cap.
- Correctness suite passes: empty edges, single node, weights whose
  path sum exceeds 2^53 (exact integers, no float anywhere),
  zero-weight cycles, parallel edges, self-loops, unreachable (-1),
  small-weight Dial cases, hub source, tab/double-space and
  leading-zero inputs (fallback parser), and randomized cases checked
  against an independent Dijkstra.

Honest limit: this does not claim to beat the top-3 dev times, which
are practice-case numbers; the final is decided on hidden cases,
where this entry covers each named pattern (ties, no-edge, repeated
pairs, chain, fan-out, many sources) with a specialized path instead
of one generic search. It is exact on every case tested and far
inside every time cap, which is the qualifying bar.

## 3. Spot price

Not a forecast/call bounty — no spot price is relevant.
