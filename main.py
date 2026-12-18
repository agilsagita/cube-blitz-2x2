"""Exact optimal solver for 2x2x2 cube scrambles of up to 7 face turns.

Model.  U, R and F never move the DBL corner, so a state is the placement and
twist of the other seven corners.  Each corner is one value cubie*3 + twist
(five bits), and the seven are packed into one 35-bit integer: slot i sits at
bits 5*i..5*i+4.  Every move is a fixed table: SRC[m] tells which slot each
destination reads from, TV[m][d] translates that value's twist.  The packed
DBL slot never twists, so the model is closed over the nine moves.

Rank.  rank = permutation rank of the seven cubies (ids 0..5 and 7, mapped to
0..6) * 729 + six twists in base 3 (the seventh twist is forced to make the
sum 0 mod 3).

Table.  table.b64 is 62,360 rows of little-endian uint32 sorted by rank, each
row rank << 3 | dist: the exact distance of every state within 6 turns of
solved (1, 9, 54, 321, 1847, 9992, 50136 states by distance).  A scramble of
at most 7 turns reaches a state at distance at most 7, so a state absent from
the table is at distance exactly 7.
"""
import base64
import os

HERE = os.path.dirname(os.path.abspath(__file__))

ID = tuple(range(24))
TW1 = tuple((v // 3) * 3 + (v % 3 + 1) % 3 for v in range(24))
TW2 = tuple((v // 3) * 3 + (v % 3 + 2) % 3 for v in range(24))

SRC = (
    (3, 0, 1, 2, 4, 5, 6),  # U
    (1, 2, 3, 0, 4, 5, 6),  # U'
    (2, 3, 0, 1, 4, 5, 6),  # U2
    (4, 1, 2, 0, 6, 5, 3),  # R
    (3, 1, 2, 6, 0, 5, 4),  # R'
    (6, 1, 2, 4, 3, 5, 0),  # R2
    (1, 5, 2, 3, 0, 4, 6),  # F
    (4, 0, 2, 3, 5, 1, 6),  # F'
    (5, 4, 2, 3, 1, 0, 6),  # F2
)
TV = (
    (ID,  ID,  ID,  ID,  ID,  ID,  ID),    # U
    (ID,  ID,  ID,  ID,  ID,  ID,  ID),    # U'
    (ID,  ID,  ID,  ID,  ID,  ID,  ID),    # U2
    (TW2, ID,  ID,  TW1, TW1, ID,  TW2),   # R
    (TW2, ID,  ID,  TW1, TW1, ID,  TW2),   # R'
    (ID,  ID,  ID,  ID,  ID,  ID,  ID),    # R2
    (TW1, TW2, ID,  ID,  TW2, TW1, ID),    # F
    (TW1, TW2, ID,  ID,  TW2, TW1, ID),    # F'
    (ID,  ID,  ID,  ID,  ID,  ID,  ID),    # F2
)

TOK = {b"U": 0, b"U'": 1, b"U2": 2, b"R": 3, b"R'": 4, b"R2": 5,
       b"F": 6, b"F'": 7, b"F2": 8}

SH = (0, 5, 10, 15, 20, 25, 30)
SOLVED = sum(v << (5 * i) for i, v in enumerate((0, 3, 6, 9, 12, 15, 18)))


def apply(s, m):
    """one move: unpack the seven slots, translate by TV[m], repack"""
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
    """permutation rank * 729 + twist rank of a packed state"""
    p = [(s >> SH[i]) & 31 for i in range(7)]
    q = [c // 3 if c < 18 else 6 for c in p]
    r = 0
    for i in range(7):
        qi = q[i]
        c = 0
        for j in range(i + 1, 7):
            if q[j] < qi:
                c += 1
        r = r * (7 - i) + c
    tw = 0
    for i in range(6):
        tw = tw * 3 + p[i] % 3
    return r * 729 + tw


def load_table(path):
    with open(path, "rb") as f:
        raw = base64.b64decode(f.read())
    return memoryview(raw).cast("I")


def solve_case(line, tab):
    """one scramble line -> the exact minimum turn count"""
    fields = line.split()
    s = SOLVED
    for t in fields[1:]:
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
        return tab[lo] & 7
    return 7


def main():
    ind = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    outd = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    tab = load_table(os.path.join(HERE, "table.b64"))
    os.makedirs(outd, exist_ok=True)
    for n in sorted(x for x in os.listdir(ind) if x.endswith(".in")):
        with open(os.path.join(ind, n), "rb") as f:
            data = f.read().split(b"\n")
        T = int(data[0])
        out = [str(solve_case(line, tab)) for line in data[1:T + 1]]
        with open(os.path.join(outd, n[:-3] + ".out"), "w") as f:
            f.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
