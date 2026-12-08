# 0/1 Knapsack Blitz — Fastest Exact Solver

[![Competition](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![Rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/m1651/makefun-knapsack-blitz/rank.svg)](https://make.fun/leaderboard)
[![Reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/m1651/makefun-knapsack-blitz/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

An exact 0/1 knapsack solver in pure Python 3.13 (standard library only, no
network). `main.py` reads the batch from `/input/<id>.in` and writes one
optimal total value per case to `/output/<id>.out` (standard input is closed,
standard output is not read).

Every case meets at least one of four bounds, and the solver picks the
cheapest exact method per case:

- **n × W ≤ 2,000,000** — DP over capacities.
- **n × total value ≤ 2,000,000** — DP over values (min weight per value).
- **n ≤ 30** — meet in the middle (both halves pruned to Pareto frontiers).
- **total usable weight ≤ W** — every usable item fits; the answer is the sum.

Speed tricks: whole-file integer parsing, unusable (overweight) and value-0
items dropped up front, a tight descending loop over reversed slices for
small capacities and slice list-comprehensions for large ones, and an exact
weight-class reduction (when many items share few weights, only the best
⌊W/w⌋ values of each weight w can ever be used).

## Layout

- `main.py` — the solver (single file, no imports beyond `os` and `bisect`).
- `LICENSE` — MIT.
