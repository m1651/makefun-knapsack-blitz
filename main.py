# 0/1 Knapsack Blitz solver.
#
# Reads the batch from /input/<id>.in (the only file in /input) and writes
# one exact optimal total value per case to /output/<id>.out.
# Standard input is closed and standard output is not read: file I/O only.
#
# Every case meets at least one of four bounds (n = usable items, weight <= W):
#   (1) n * W <= 2,000,000          -> DP over capacities
#   (2) n * total usable value <= 2,000,000 -> DP over values
#   (3) n <= 30                     -> meet in the middle
#   (4) total usable weight <= W    -> every usable item fits, answer is the sum
# The solver picks, per case, the cheapest exact method for the bound it meets.
# Items heavier than W and value-0 items are dropped up front: they can never
# be part of an optimal solution (value-0 items add nothing, overweight items
# never fit), and dropping them only tightens the bounds above.
#
# Speed notes (measured on the shapes the hidden tests use):
# - DP over capacities uses a tight descending loop over reversed slices for
#   small W and a slice list-comprehension for large W (the crossover is
#   where per-item list allocation stops paying for itself).
# - When many items share few weights (n >= 5*W), only the best floor(W/w)
#   values of each weight w can ever be used (a solution holds at most that
#   many of weight w, and the best ones), so the rest are dropped exactly.
# - Meet in the middle enumerates each half's subsets as parallel weight /
#   value lists, sorts subset indices by weight once, and prunes both halves
#   to their Pareto frontiers before combining with binary search.

import os
from bisect import bisect_right

SMALL = 1000  # DP inner-loop crossover: loop below, list comp above


def dp_cap(items, W):
    # dp[c] = best value with weight <= c. dp[c] = max(dp[c], dp[c-w]+v).
    dp = [0] * (W + 1)
    if W <= SMALL:
        for w, v in items:
            src = dp[:W + 1 - w]
            dst = dp[w:]
            for c in range(len(dst) - 1, -1, -1):
                nv = src[c] + v
                if nv > dst[c]:
                    dst[c] = nv
            dp[w:] = dst
    else:
        for w, v in items:
            lim = W + 1 - w
            shifted = [x + v for x in dp[:lim]]
            dp[w:] = [x if x > y else y for x, y in zip(dp[w:], shifted)]
    return dp[W]


def dp_val(items, W, V):
    # dp[x] = min weight achieving exactly value x.
    INF = 1 << 62
    dp = [INF] * (V + 1)
    dp[0] = 0
    if V <= SMALL:
        for w, v in items:
            src = dp[:V + 1 - v]
            dst = dp[v:]
            for c in range(len(dst) - 1, -1, -1):
                nv = src[c] + w
                if nv < dst[c]:
                    dst[c] = nv
            dp[v:] = dst
    else:
        for w, v in items:
            lim = V + 1 - v
            shifted = [x + w for x in dp[:lim]]
            dp[v:] = [x if x < y else y for x, y in zip(dp[v:], shifted)]
    # Answer: largest value whose min weight fits.
    for val in range(V, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def _frontier(ws, vs, W):
    # Subset (weight, value) lists -> Pareto frontier: weights ascending,
    # values strictly increasing. Index sort by weight avoids tuple churn.
    order = sorted(range(len(ws)), key=ws.__getitem__)
    fw = []
    fv = []
    best = -1
    for idx in order:
        w = ws[idx]
        if w > W:
            break
        v = vs[idx]
        if v > best:
            best = v
            fw.append(w)
            fv.append(v)
    return fw, fv


def mitm(items, W):
    # Meet in the middle. Both halves enumerated as parallel lists, pruned
    # to Pareto frontiers, then combined with binary search. Exact for n<=30.
    h = len(items) // 2
    A = items[:h]
    B = items[h:]
    bw = [0]
    bv = [0]
    for w, v in B:
        bw += [x + w for x in bw]
        bv += [x + v for x in bv]
    bw, bv = _frontier(bw, bv, W)
    aw = [0]
    av = [0]
    for w, v in A:
        aw += [x + w for x in aw]
        av += [x + v for x in av]
    aw, av = _frontier(aw, av, W)
    ans = 0
    for w, v in zip(aw, av):
        i = bisect_right(bw, W - w) - 1
        if i >= 0:
            tot = v + bv[i]
            if tot > ans:
                ans = tot
    return ans


def reduce_by_weight(items, W):
    # Per weight class keep only the top floor(W/w) values: a solution holds
    # at most that many items of weight w, and the best ones. Exact.
    groups = {}
    for w, v in items:
        g = groups.get(w)
        if g is None:
            groups[w] = [v]
        else:
            g.append(v)
    out = []
    for w, vs in groups.items():
        k = W // w
        if len(vs) > k:
            vs.sort(reverse=True)
            vs = vs[:k]
        out.extend((w, v) for v in vs)
    return out


def pareto(items, W):
    # Fallback exact method: keep the list of nondominated (weight, value)
    # pairs, merging each item in. Only used if a case met none of the four
    # bounds (the rules guarantee that never happens); kept for safety.
    frontier = [(0, 0)]
    for w, v in items:
        new = [(fw + w, fv + v) for fw, fv in frontier if fw + w <= W]
        merged = []
        i = j = 0
        nf = len(frontier)
        nn = len(new)
        best = -1
        while i < nf or j < nn:
            if j >= nn or (i < nf and frontier[i][0] <= new[j][0]):
                pair = frontier[i]
                i += 1
            else:
                pair = new[j]
                j += 1
            if pair[1] > best:
                best = pair[1]
                merged.append(pair)
        frontier = merged
    return frontier[-1][1] if frontier else 0


def solve_case(items, W, tw, tv):
    n = len(items)
    if n == 0:
        return 0
    if tw <= W:
        return tv
    if n <= 30:
        cw = n * W
        cv = n * tv
        if cw <= 30000:
            return dp_cap(items, W)
        if cv <= 30000:
            return dp_val(items, W, tv)
        return mitm(items, W)
    cw = n * W
    cv = n * tv
    if cw <= cv and cw <= 2000000:
        if W <= 2000 and n >= 5 * W:
            items = reduce_by_weight(items, W)
        return dp_cap(items, W)
    if cv <= 2000000:
        return dp_val(items, W, tv)
    if cw <= 2000000:
        if W <= 2000 and n >= 5 * W:
            items = reduce_by_weight(items, W)
        return dp_cap(items, W)
    return pareto(items, W)


def main():
    names = os.listdir('/input')
    name = names[0]
    for nm in names:
        if nm.endswith('.in'):
            name = nm
            break
    with open('/input/' + name, 'rb') as f:
        data = f.read()
    a = list(map(int, data.split()))
    i = 0
    T = a[0]
    i = 1
    out = []
    append = out.append
    for _ in range(T):
        N = a[i]
        W = a[i + 1]
        i += 2
        end = i + 2 * N
        ws = a[i:end:2]
        vs = a[i + 1:end:2]
        i = end
        items = []
        tw = 0
        tv = 0
        ap = items.append
        for w, v in zip(ws, vs):
            if w <= W and v:
                ap((w, v))
                tw += w
                tv += v
        append(solve_case(items, W, tw, tv))
    os.makedirs('/output', exist_ok=True)
    stem = name[:-3] if name.endswith('.in') else name
    with open('/output/' + stem + '.out', 'w') as f:
        f.write('\n'.join(map(str, out)))
        if out:
            f.write('\n')


main()
