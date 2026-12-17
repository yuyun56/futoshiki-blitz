import os
import sys
sys.setrecursionlimit(10000)

def solve(n, grid, cons):
    # cons: list of (a, b) cell indices with grid[a] < grid[b].
    # Domains are bitmasks (bit v set = value v still possible).
    # Propagation: singleton values leave row/column peers, and
    # inequalities trim domains against the neighbour's min/max,
    # so chains of < tighten every cell they touch. Branching is
    # MRV over the propagated domains.
    size = n * n
    less = [[] for _ in range(size)]     # cells that must exceed i
    greater = [[] for _ in range(size)]  # cells that must be below i
    for a, b in cons:
        less[a].append(b)
        greater[b].append(a)
    peers = []
    for i in range(size):
        r, c = divmod(i, n)
        peers.append([r * n + cc for cc in range(n) if cc != c]
                     + [rr * n + c for rr in range(n) if rr != r])
    full = (1 << (n + 1)) - 2  # bits 1..n
    # below[m]: values < m; above[m]: values > m
    below = [(1 << m) - 2 for m in range(n + 2)]
    above = [full & ~((1 << (m + 1)) - 2) for m in range(n + 2)]

    def propagate(dom, queue):
        while queue:
            i = queue.pop()
            di = dom[i]
            if not di:
                return False
            if di & (di - 1) == 0:  # singleton: clear peers
                for p in peers[i]:
                    if dom[p] & di:
                        dom[p] &= ~di
                        if not dom[p]:
                            return False
                        queue.append(p)
            for b in less[i]:  # i < b
                nd = dom[i] & below[dom[b].bit_length() - 1]
                if nd != dom[i]:
                    if not nd:
                        return False
                    dom[i] = nd
                    queue.append(i)
                nd = dom[b] & above[(dom[i] & -dom[i]).bit_length() - 1]
                if nd != dom[b]:
                    if not nd:
                        return False
                    dom[b] = nd
                    queue.append(b)
            for a in greater[i]:  # a < i
                nd = dom[i] & above[(dom[a] & -dom[a]).bit_length() - 1]
                if nd != dom[i]:
                    if not nd:
                        return False
                    dom[i] = nd
                    queue.append(i)
                nd = dom[a] & below[dom[i].bit_length() - 1]
                if nd != dom[a]:
                    if not nd:
                        return False
                    dom[a] = nd
                    queue.append(a)
        return True

    def search(dom):
        # MRV: branch on the smallest domain larger than one.
        best = -1
        best_cnt = n + 1
        for i in range(size):
            cnt = dom[i].bit_count()
            if cnt == 0:
                return None
            if 1 < cnt < best_cnt:
                best, best_cnt = i, cnt
                if cnt == 2:
                    break
        if best < 0:
            return dom
        cand = dom[best]
        while cand:
            bit = cand & -cand
            cand ^= bit
            child = dom[:]
            child[best] = bit
            if propagate(child, [best]):
                solved = search(child)
                if solved is not None:
                    return solved
        return None

    dom = [(1 << v) if v else full for v in grid]
    if not propagate(dom, list(range(size))):
        return grid
    solved = search(dom)
    if solved is None:
        return grid
    return [d.bit_length() - 1 for d in solved]

def main():
    data = sys.stdin.buffer.read()
    from_file = ''
    if not data.strip():
        try:
            names = sorted(x for x in os.listdir('/input') if x.endswith('.in'))
        except OSError:
            names = []
        if names:
            from_file = names[0]
            with open('/input/' + from_file, 'rb') as f:
                data = f.read()
    nums = list(map(int, data.split()))
    if not nums:
        return
    t = nums[0]
    p = 1
    out_lines = []
    for _ in range(t):
        n, k = nums[p], nums[p + 1]
        p += 2
        grid = nums[p:p + n * n]
        p += n * n
        cons = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[p:p + 4]
            p += 4
            cons.append((r1 * n + c1, r2 * n + c2))
        sol = solve(n, grid, cons)
        for r in range(n):
            out_lines.append(' '.join(map(str, sol[r * n:(r + 1) * n])))
    text = '\n'.join(out_lines) + '\n'
    if from_file:
        try:
            os.makedirs('/output', exist_ok=True)
            with open('/output/' + from_file[:-3] + '.out', 'w') as f:
                f.write(text)
        except OSError:
            pass
    sys.stdout.write(text)

if __name__ == '__main__':
    main()
