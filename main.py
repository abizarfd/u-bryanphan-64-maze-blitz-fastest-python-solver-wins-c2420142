"""Fastest exact shortest-path solver for 64-Maze Blitz.

Reads one batch file /input/<id>.in, writes answers to /output/<id>.out.
Bidirectional BFS over a flat, wall-padded 1-D grid; no tuples, no dicts,
no sets. One int list doubles as grid + distance: 35 = wall, 46 = unvisited
open cell, anything else = signed distance with a +100/-100 offset
(S side: 101 + steps from S; E side: -101 - steps from E). The offset keeps
distance values clear of the wall (35) and unvisited (46) markers.

Correctness note: the two frontiers expand at different depths (smaller
frontier first), so the first touch is NOT necessarily optimal. We take the
minimum meeting over the whole layer in which the frontiers first touch,
then stop: any shorter path's crossing edge is detected in that same layer
(or earlier), so the layer minimum is the true shortest distance.
"""

import os


def solve_one(rows, r_count, c_count):
    """Shortest S->E steps in one maze, or -1. rows: list of bytes rows."""
    w = c_count + 2
    n = (r_count + 2) * w
    grid = bytearray(b'#' * n)
    start = -1
    end = -1
    base = w + 1
    for r in range(r_count):
        row = rows[r]
        off = base + r * w
        grid[off:off + c_count] = row
        s = row.find(b'S')
        if s >= 0:
            start = off + s
        e = row.find(b'E')
        if e >= 0:
            end = off + e
    grid[start] = 46  # 'S' behaves as open
    grid[end] = 46  # 'E' behaves as open
    d = list(grid)  # 35 wall, 46 unvisited open
    d[start] = 101  # S side: 101 + steps from S
    d[end] = -101  # E side: -101 - steps from E
    qs = [start]
    qe = [end]
    hs = 0
    he = 0
    ds = 0  # S layers fully expanded
    de = 0  # E layers fully expanded
    best = 1 << 30
    push_s = qs.append
    push_e = qe.append
    # Expand the smaller frontier, one full layer at a time.
    while hs < len(qs) and he < len(qe):
        if ds + de + 1 >= best:
            break
        if len(qs) - hs <= len(qe) - he:
            # Expand one S-side layer (nodes at distance ds from S).
            stop = len(qs)
            while hs < stop:
                u = qs[hs]
                hs += 1
                du = d[u] + 1
                v = u - 1
                dv = d[v]
                if dv == 46:
                    d[v] = du
                    push_s(v)
                elif dv < 0 and du - dv - 202 < best:
                    best = du - dv - 202
                v = u + 1
                dv = d[v]
                if dv == 46:
                    d[v] = du
                    push_s(v)
                elif dv < 0 and du - dv - 202 < best:
                    best = du - dv - 202
                v = u - w
                dv = d[v]
                if dv == 46:
                    d[v] = du
                    push_s(v)
                elif dv < 0 and du - dv - 202 < best:
                    best = du - dv - 202
                v = u + w
                dv = d[v]
                if dv == 46:
                    d[v] = du
                    push_s(v)
                elif dv < 0 and du - dv - 202 < best:
                    best = du - dv - 202
            ds += 1
        else:
            # Expand one E-side layer (nodes at distance de from E).
            stop = len(qe)
            while he < stop:
                u = qe[he]
                he += 1
                du = d[u] - 1
                v = u - 1
                dv = d[v]
                if dv == 46:
                    d[v] = du
                    push_e(v)
                elif dv > 100 and dv - du - 202 < best:
                    best = dv - du - 202
                v = u + 1
                dv = d[v]
                if dv == 46:
                    d[v] = du
                    push_e(v)
                elif dv > 100 and dv - du - 202 < best:
                    best = dv - du - 202
                v = u - w
                dv = d[v]
                if dv == 46:
                    d[v] = du
                    push_e(v)
                elif dv > 100 and dv - du - 202 < best:
                    best = dv - du - 202
                v = u + w
                dv = d[v]
                if dv == 46:
                    d[v] = du
                    push_e(v)
                elif dv > 100 and dv - du - 202 < best:
                    best = dv - du - 202
            de += 1
    return best if best != 1 << 30 else -1


def main():
    in_dir = '/input'
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), 'rb') as f:
        toks = f.read().split()
    t = int(toks[0])
    idx = 1
    out = []
    for _ in range(t):
        r = int(toks[idx])
        c = int(toks[idx + 1])
        idx += 2
        out.append(str(solve_one(toks[idx:idx + r], r, c)))
        idx += r
    out_id = name[:-3] if name.endswith('.in') else name
    with open('/output/' + out_id + '.out', 'wb') as f:
        f.write(('\n'.join(out) + '\n').encode())


if __name__ == '__main__':
    main()
