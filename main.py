"""Exact optimal solver for 2x2x2 cube scrambles of up to 7 face turns.

Model.  U, R and F never move the DBL corner, so a state is the placement and
twist of the other seven corners: seven values cubie*3 + twist, five bits each,
packed into one 35-bit integer.  Each of the nine moves is a fixed table: which
slot each destination reads from, and the twist it adds.  Slot 6 (packed) never
twists, and the sum of all twists is 0 mod 3, so six twists are free.

Rank.  rank = place-permutation lexicographic rank * 729 + (six twists, base 3)
over the seven cubies (ids 0..5 and 7, mapped to 0..6).

Table.  table.b64: 62,360 uint32 rows sorted by rank, each rank << 3 | dist;
it gives the exact distance of every state within 6 turns of solved (counts by
distance: 1, 9, 54, 321, 1847, 9992, 50136).  A scramble of at most 7 turns
reaches a state at distance at most 7, so a state absent from the table is at
distance exactly 7.
"""
import base64
import os

HERE = os.path.dirname(os.path.abspath(__file__))

ID = tuple(range(24))
TW1 = tuple((v // 3) * 3 + (v % 3 + 1) % 3 for v in range(24))
TW2 = tuple((v // 3) * 3 + (v % 3 + 2) % 3 for v in range(24))

SRC = (
    (3, 0, 1, 2, 4, 5, 6),
    (1, 2, 3, 0, 4, 5, 6),
    (2, 3, 0, 1, 4, 5, 6),
    (4, 1, 2, 0, 6, 5, 3),
    (3, 1, 2, 6, 0, 5, 4),
    (6, 1, 2, 4, 3, 5, 0),
    (1, 5, 2, 3, 0, 4, 6),
    (4, 0, 2, 3, 5, 1, 6),
    (5, 4, 2, 3, 1, 0, 6),
)
TV = (
    (
        ID,
        ID,
        ID,
        ID,
        ID,
        ID,
        ID,
    ),
    (
        ID,
        ID,
        ID,
        ID,
        ID,
        ID,
        ID,
    ),
    (
        ID,
        ID,
        ID,
        ID,
        ID,
        ID,
        ID,
    ),
    (
        TW2,
        ID,
        ID,
        TW1,
        TW1,
        ID,
        TW2,
    ),
    (
        TW2,
        ID,
        ID,
        TW1,
        TW1,
        ID,
        TW2,
    ),
    (
        ID,
        ID,
        ID,
        ID,
        ID,
        ID,
        ID,
    ),
    (
        TW1,
        TW2,
        ID,
        ID,
        TW2,
        TW1,
        ID,
    ),
    (
        TW1,
        TW2,
        ID,
        ID,
        TW2,
        TW1,
        ID,
    ),
    (
        ID,
        ID,
        ID,
        ID,
        ID,
        ID,
        ID,
    ),
)

TOK = {b"U": 0, b"U'": 1, b"U2": 2, b"R": 3, b"R'": 4, b"R2": 5,
       b"F": 6, b"F'": 7, b"F2": 8}

SH = (0, 5, 10, 15, 20, 25, 30)
SOLVED = sum(v << (5 * i) for i, v in enumerate((0, 3, 6, 9, 12, 15, 18)))


def apply(s, m):
    src = SRC[m]
    tv = TV[m]
    return (tv[0][(s >> SH[src[0]]) & 31] |
            tv[1][(s >> SH[src[1]]) & 31] << 5 |
            tv[2][(s >> SH[src[2]]) & 31] << 10 |
            tv[3][(s >> SH[src[3]]) & 31] << 15 |
            tv[4][(s >> SH[src[4]]) & 31] << 20 |
            tv[5][(s >> SH[src[5]]) & 31] << 25 |
            tv[6][(s >> SH[src[6]]) & 31] << 30)


def rank_of(s):
    p0 = (s & 31) // 3
    p1 = ((s >> 5) & 31) // 3
    p2 = ((s >> 10) & 31) // 3
    p3 = ((s >> 15) & 31) // 3
    p4 = ((s >> 20) & 31) // 3
    p5 = ((s >> 25) & 31) // 3
    p6 = ((s >> 30) & 31) // 3
    # cubie ids 0..5 and 7 -> indices 0..6
    q = [c if c < 6 else 6 for c in (p0, p1, p2, p3, p4, p5, p6)]
    r = 0
    n = 0
    for i in range(7):
        c = 0
        for j in range(i + 1, 7):
            if q[j] < q[i]:
                c += 1
        r = r * (7 - i) + c
    tw = 0
    for i in range(6):
        tw = tw * 3 + ((s >> (5 * i)) & 31) % 3
    return r * 729 + tw


def solve_one(data, tab):
    T = int(data[0])
    out = []
    for line in data[1:T + 1]:
        s = SOLVED
        for t in line.split()[1:]:
            s = apply(s, TOK[t])
        key = rank_of(s)
        k2 = key << 3
        lo, hi = 0, len(tab)
        while lo < hi:
            mid = (lo + hi) >> 1
            if tab[mid] < k2:
                lo = mid + 1
            else:
                hi = mid
        if lo < len(tab) and tab[lo] >> 3 == key:
            out.append(str(tab[lo] & 7))
        else:
            out.append("7")
    return out


def load_table(path):
    with open(path, "rb") as f:
        raw = base64.b64decode(f.read())
    return memoryview(raw).cast("I")


def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    tab = load_table(os.path.join(HERE, "table.b64"))
    os.makedirs(outd, exist_ok=True)
    for n in sorted(x for x in os.listdir(ind) if x.endswith(".in")):
        with open(os.path.join(ind, n), "rb") as f:
            data = f.read().split(b"\n")
        with open(os.path.join(outd, n[:-3] + ".out"), "w") as f:
            f.write("\n".join(solve_one(data, tab)) + "\n")


if __name__ == "__main__":
    main()
