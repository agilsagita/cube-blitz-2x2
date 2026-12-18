# cube-blitz-2x2

[![make.fun · u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b](https://make.fun/badge/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b.svg)](https://make.fun/bounty/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b)
[![rank](https://make.fun/badge/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b/agilsagita/cube-blitz-2x2/rank.svg)](https://make.fun/bounty/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b)
[![reward](https://make.fun/badge/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b/agilsagita/cube-blitz-2x2/reward.svg)](https://make.fun/bounty/u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-2x2-cube-blitz-fastest-optimal-solver-0964da1b)

Exact optimal turn count for any 2×2×2 cube scramble of up to 7 moves over the
`U`, `R` and `F` faces, in Python 3.13 with no dependencies.

## Approach

`U`, `R` and `F` never move the `DBL` corner, so a state is the placement and
twist of the other seven corners. Each is one value `cubie*3 + twist`, five
bits, seven of them packed into a single 35-bit integer. Each of the nine moves
is a fixed table: which slot every destination reads from, and the twist it
adds. A scramble is applied with bit shifts and table lookups.

`table.b64` lists every state within 6 turns of solved — 62,360 rows
(1, 9, 54, 321, 1847, 9992, 50136 by distance), sorted by the canonical rank
(place-permutation rank × 3⁶ + twist rank), each row `rank << 3 | dist`.
A scramble of at most 7 turns lands at distance ≤ 7, so a state not in the
table is at distance exactly 7; a state in it is answered by binary search.

## Run

```sh
MAKEFUN_INPUT_DIR=examples MAKEFUN_OUTPUT_DIR=out python3 main.py
```
