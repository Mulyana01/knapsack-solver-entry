"""0/1 Knapsack Blitz — exact solver, Python 3.13 standard library only.

Reads one batch of cases from /input/<id>.in (the only file in /input, or
MAKEFUN_INPUT_DIR when set) and writes one answer per case to
/output/<id>.out (or MAKEFUN_OUTPUT_DIR when set). Each answer is the
maximum total value of a subset of items whose total weight is at most W.
Exact only: no heuristics, no randomness, no wall-clock cutoffs, so two runs
write byte-identical outputs.
"""

import os
from bisect import bisect_right

INF = 1 << 62


def dp_capacity(items, W):
    """Max value by DP over capacity. items: list of (weight, value)."""
    dp = [0] * (W + 1)
    for wi, vi in items:
        # dp[w] = max(dp[w], dp[w - wi] + vi) for w in wi..W. The slice on
        # the right is a copy made before the assignment, and the new tail
        # is built by one list comprehension, so the inner loop runs in C.
        base = dp[:W + 1 - wi]
        dp[wi:] = [a if a >= b else b for a, b in
                   zip(dp[wi:], [d + vi for d in base])]
    return dp[W]


def dp_value(items, W, V):
    """Max value by DP over value: dp[v] = min weight for exactly value v."""
    dp = [INF] * (V + 1)
    dp[0] = 0
    for wi, vi in items:
        base = dp[:V + 1 - vi]
        dp[vi:] = [a if a <= b else b for a, b in
                   zip(dp[vi:], [d + wi for d in base])]
    for v in range(V, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def mitm(items, W):
    """Exact meet-in-the-middle for few items (n <= 30)."""
    n = len(items)
    half = n // 2
    left = [(0, 0)]
    for w, v in items[:half]:
        left += [(sw + w, sv + v) for sw, sv in left]
    right = [(0, 0)]
    for w, v in items[half:]:
        right += [(sw + w, sv + v) for sw, sv in right]
    # Prune the right half: sort by weight, keep only pairs whose value is
    # strictly larger than every lighter pair's value.
    right.sort()
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in left:
        if w > W:
            continue
        i = bisect_right(rw, W - w) - 1
        if i >= 0:
            t = v + rv[i]
            if t > ans:
                ans = t
    return ans


def dp_sparse(items, W):
    """Exact fallback when no bounded method applies (the bounty guarantees
    this never happens: every case meets one of the four bounds). Keeps a
    Pareto frontier of (weight -> best value) states; a state is dropped
    only when a lighter state holds at least its value, which is valid for
    states because the lighter state can take the same completion with
    capacity to spare."""
    states = {0: 0}
    for wi, vi in items:
        add = {}
        for w, v in states.items():
            nw = w + wi
            if nw <= W:
                nv = v + vi
                if nv > states.get(nw, -1) and nv > add.get(nw, -1):
                    add[nw] = nv
        for w, v in add.items():
            if v > states.get(w, -1):
                states[w] = v
        if len(states) > 1:
            best = -1
            keep = {}
            for w in sorted(states):
                v = states[w]
                if v > best:
                    best = v
                    keep[w] = v
            states = keep
    return max(states.values())


def solve_case(pairs, W):
    """pairs: raw list of (weight, value) for one case. Returns max value.

    NOTE: no dominance reduction. Single-item dominance (drop B when some
    A has w_A <= w_B and v_A >= v_B) is INVALID for 0/1 knapsack: with
    W = 10, A = (4, 40) dominates B = (6, 30), yet the optimum 70 needs
    BOTH. An item may only be dropped when it can never help: weight > W,
    or value 0. The all-fit shortcut below is exact for the same reason.
    """
    usable = []
    sum_w = 0
    sum_v = 0
    for w, v in pairs:
        if w <= W and v > 0:
            usable.append((w, v))
            sum_w += w
            sum_v += v
    if not usable:
        return 0
    if sum_w <= W:
        return sum_v
    n = len(usable)
    V = sum_v
    cost_cap = n * (W + 1)
    cost_val = n * (V + 1)
    if n <= 30:
        cost_mitm = (1 << (n // 2)) + (1 << (n - n // 2))
        if cost_mitm <= cost_cap and cost_mitm <= cost_val:
            return mitm(usable, W)
    # Cheapest bounded method first. The array-size guards only matter if
    # a case broke the bounty's bounds (then the DP arrays would explode);
    # under the guarantee one of these always fires.
    if cost_cap <= cost_val:
        if W + 1 <= 4_000_000:
            return dp_capacity(usable, W)
        if V + 1 <= 4_000_000:
            return dp_value(usable, W, V)
    else:
        if V + 1 <= 4_000_000:
            return dp_value(usable, W, V)
        if W + 1 <= 4_000_000:
            return dp_capacity(usable, W)
    if n <= 40:
        return mitm(usable, W)
    return dp_sparse(usable, W)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = os.listdir(in_dir)
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as f:
        nums = list(map(int, f.read().split()))
    case_id = name[:-3] if name.endswith(".in") else name
    pos = 0
    t = nums[pos]
    pos += 1
    answers = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        pairs = []
        for _ in range(n):
            pairs.append((nums[pos], nums[pos + 1]))
            pos += 2
        answers.append(str(solve_case(pairs, W)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, case_id + ".out"), "w") as f:
        f.write("\n".join(answers))
        f.write("\n")


if __name__ == "__main__":
    main()
