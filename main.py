import os
import sys


def solve_graph(n, edges):
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    full = (1 << n) - 1

    # initial upper bound: greedy maximal matching based cover
    best = [n]

    # greedy upper bound: repeatedly take a max-degree vertex
    def greedy_cover(mask):
        cnt = 0
        m = mask
        while True:
            # find max degree vertex
            bestv = -1
            bestd = 0
            mm = m
            while mm:
                v = (mm & -mm).bit_length() - 1
                mm &= mm - 1
                d = (adj[v] & m).bit_count()
                if d > bestd:
                    bestd = d
                    bestv = v
            if bestd == 0:
                return cnt
            cnt += 1
            m &= ~(1 << bestv)

    best[0] = greedy_cover(full)

    def matching_lb(mask):
        m = mask
        k = 0
        while m:
            v = (m & -m).bit_length() - 1
            nb = adj[v] & m
            if nb:
                u = (nb & -nb).bit_length() - 1
                m &= ~(1 << v)
                m &= ~(1 << u)
                k += 1
            else:
                m &= ~(1 << v)
        return k

    sys.setrecursionlimit(10000)

    def rec(mask, cur):
        # reductions, one at a time: isolated vertices drop out, a leaf forces
        # its neighbour into the cover (never both ends of one edge at once)
        while True:
            changed = False
            m = mask
            while m:
                v = (m & -m).bit_length() - 1
                m &= m - 1
                nb = adj[v] & mask
                d = nb.bit_count()
                if d == 0:
                    mask &= ~(1 << v)
                    changed = True
                elif d == 1:
                    u = (nb & -nb).bit_length() - 1
                    mask &= ~(1 << u)
                    cur += 1
                    changed = True
                    break
            if not changed:
                break
        if cur >= best[0]:
            return
        if mask == 0:
            best[0] = cur
            return
        if cur + matching_lb(mask) >= best[0]:
            return
        # branch on max degree vertex
        bestv = -1
        bestd = -1
        mm = mask
        while mm:
            v = (mm & -mm).bit_length() - 1
            mm &= mm - 1
            d = (adj[v] & mask).bit_count()
            if d > bestd:
                bestd = d
                bestv = v
                if d == 1:
                    break
        v = bestv
        nb = adj[v] & mask
        # branch 1: v in cover
        rec(mask & ~(1 << v), cur + 1)
        # branch 2: v not in cover -> all neighbours in cover
        rec(mask & ~nb & ~(1 << v), cur + nb.bit_count())

    rec(full, 0)
    return best[0]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = sorted(os.listdir(in_dir))[0]
    data = open(os.path.join(in_dir, name)).read().split()
    pos = 0
    t = int(data[pos])
    pos += 1
    out = []
    for _ in range(t):
        n = int(data[pos])
        m = int(data[pos + 1])
        pos += 2
        edges = []
        for _ in range(m):
            u = int(data[pos])
            v = int(data[pos + 1])
            pos += 2
            if u != v:
                edges.append((u, v))
        out.append(str(solve_graph(n, edges)))
    open(os.path.join(out_dir, name[:-3] + ".out"), "w").write("\n".join(out) + "\n")


main()
