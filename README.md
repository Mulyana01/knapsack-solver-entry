# Knapsack Blitz Solver

Entry for the make.fun bounty **[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)**.

[![Bounty](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Mulyana01/knapsack-solver-entry/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/Mulyana01/knapsack-solver-entry/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

## How it works

A single Python program (`main.py`, Python 3.13, standard library only, no
dependencies, no network) that solves a batch of exact 0/1 knapsack cases.
It reads the batch from `/input/<id>.in` and writes one answer per case to
`/output/<id>.out`. Every case is guaranteed to meet at least one of four
bounds, so the solver picks the cheapest exact method per case:

1. **All-fit shortcut** — if every usable item fits, the answer is their
   total value. No DP at all.
2. **Exact filtering only** — items heavier than `W` and zero-value items
   are dropped (they can never help). No dominance reduction: dropping an
   item just because a lighter item has at least its value is invalid for
   0/1 knapsack, since the optimum may need both.
3. **DP over capacity** (`n x W <= 2,000,000`) — classic 0/1 DP, with the
   inner loop written as a slice list-comprehension so the per-cell work runs
   in C.
4. **DP over value** (`n x total-value <= 2,000,000`) — `dp[v]` is the
   minimum weight achieving exactly value `v`; same slice-comprehension
   shape.
5. **Meet-in-the-middle** (`n <= 30`) — split the items in half, enumerate
   subset sums with doubling list comprehensions, prune dominated pairs, and
   combine with binary search.

The method is chosen per case by estimated cost, so small-W cases use the
capacity DP, small-value cases use the value DP, and huge-W/huge-value
cases with few items use meet-in-the-middle. Parsing is a single
`read().split()` + `map(int, ...)` pass, and only `os`, `sys` and `bisect`
are imported, keeping Python startup cheap — the hidden tests cap each run
at 1.5–1.6 seconds including startup.

## Run

```sh
mkdir -p out
MAKEFUN_INPUT_DIR=<input-dir> MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Without the environment variables it uses `/input` and `/output`, as the
bounty harness does. Each output line holds the maximum achievable total
value for one case.

## License

MIT — see [LICENSE](LICENSE).
