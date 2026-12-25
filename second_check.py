#!/usr/bin/env python3
"""A second check of all four items of the paper

    Four short answers on chip-firing, parking functions and brushing

in other ways than in verify.py and the four programs that it runs. No code is shared. Python 3, no other packages, whole
numbers only. Run it with  python3 second_check.py . The last line is CONFIRMED, or the program stops with an error.

Section 2 (hypergraphs). Parking functions are found by burning: start with T = all vertices but the sink and take out, again
  and again, a vertex i of T with c_i < deg_T(i); c is a parking function exactly if T gets empty. The complete search on four
  vertices sums over the pairs (c_1, c_2) and the number of values of c_3 that go with them.
Section 3 (Tutte polynomials). T(x,y) is the sum of (x-1)^(r(E)-r(A)) (y-1)^(|A|-r(A)) over all sets A of edges, r = rank. Both
  sides of the formulas are compared at so many points (x,y) that they are equal as polynomials.
Section 4 (stable configurations). No matrices: a configuration is fired together with the burning configuration until it does
  not change any more. This gives the critical configuration of its class, and the numbers of firings give the script
  between any two configurations of a class.
Section 5 (brushing). Proposition 5.1: the least number of brushes for a given order is the width of a partial order on the
  arcs, found here by a matching (Dilworth's theorem). It is compared with a search through all positions of the game.
"""
import itertools
import random
import time


# ------------------------------------------------------------------ Section 2

def burns(c, edges, n):
    T = set(range(1, n + 1))
    moved = True
    while T and moved:
        moved = False
        for i in list(T):
            if c[i - 1] < sum(1 for e in edges if i in e and not T.issuperset(e)):
                T.discard(i)
                moved = True
    return not T


def degree_sequence(edges, n):
    ranges = [range(sum(1 for e in edges if i in e)) for i in range(1, n + 1)]
    sums = [sum(c) for c in itertools.product(*ranges) if burns(c, edges, n)]
    return [sums.count(k) for k in range(max(sums) + 1)]


def by_columns(a, b, m):
    """Degree sequence on four vertices. a = edges with the sink and i; b = (b_12, b_13, b_23); m = edges {1,2,3}."""
    a1, a2, a3 = a
    b12, b13, b23 = b
    top = a3 + b13 + b23 + m
    change = [0] * (2 * sum(a) + 4 * sum(b) + 6 * m + 2)
    for c1 in range(a1 + b12 + b13 + m):
        for c2 in range(a2 + b12 + b23 + m):
            height = top                                    # number of values of c_3 for this pair
            if c1 >= a1 + b12 + m:
                height = min(height, a3 + b23 + m)
            if c2 >= a2 + b12 + m:
                height = min(height, a3 + b13 + m)
            if c1 >= a1 and c2 >= a2:
                height = min(height, a3)
                if c1 >= a1 + b13 + m and c2 >= a2 + b23 + m:
                    height = 0
            change[c1 + c2] += 1
            change[c1 + c2 + height] -= 1
    total, out = 0, []
    for x in change:
        total += x
        out.append(total)
    while out and not out[-1]:
        out.pop()
    return out


def log_concave(a):
    return all(q * q >= p * r for p, q, r in zip(a, a[1:], a[2:]))


def section_2():
    kinds = [((0, 3), 4), ((1, 3), 3), ((2, 3), 3), ((1, 2, 3), 2), ((0, 1, 2, 3), 1)]
    edges = [e for e, k in kinds for _ in range(k)]
    a = degree_sequence(edges, 3)
    assert a == by_columns((1, 1, 5), (0, 3, 3), 2) and not log_concave(a) and a[10:13] == [26, 21, 17]
    new = itertools.count(4)
    simple = [e if j == 0 else e + (next(new),) for e, k in kinds for j in range(k)]
    n = max(map(max, simple))
    assert n == 11 and len(set(simple)) == 13 and degree_sequence(simple, n) == a
    # the other hypergraph with the same numbers
    assert degree_sequence([(0, 3)] * 3 + [(0, 1, 3), (0, 2, 3)] + [(1, 3)] * 3 + [(2, 3)] * 3 + [(1, 2, 3)] * 2, 3) == a
    print('Section 2: the sequence of both examples is', a, flush=True)
    number, bad = 0, []
    for largest in range(1, 14):
        for a2, a3 in itertools.combinations_with_replacement(range(largest + 1), 2):
            for b in itertools.product(range(14 - largest), repeat=3):
                for m in range(14 - largest - sum(b)):
                    s = by_columns((largest, a2, a3), b, m)
                    if s:
                        number += 1
                        if not log_concave(s):
                            bad.append((largest + sum(b) + m, (largest, a2, a3), b, m))
    assert bad == [(13, (5, 1, 1), (3, 3, 0), 2)]
    print('Section 2: complete search on four vertices with at most 13 edges, %d cases, one failure: %s' % (number, bad[0]), flush=True)


# ------------------------------------------------------------------ Section 3

def rank_table(vertices, edges):
    """How many sets of edges have rank r and r + k edges, for all r and k; also the rank of all edges"""
    table = {}
    for size in range(len(edges) + 1):
        for A in itertools.combinations(edges, size):
            root = {v: v for v in vertices}
            r = 0
            for u, v in A:
                while root[u] != u:
                    u = root[u]
                while root[v] != v:
                    v = root[v]
                if u != v:
                    root[u] = v
                    r += 1
            table[r, size - r] = table.get((r, size - r), 0) + 1
    return table, max(r for r, _ in table)


def value(tabled, x, y):
    table, full = tabled
    return sum(k * (x - 1) ** (full - r) * (y - 1) ** z for (r, z), k in table.items())


def geometric(y, d):
    return sum(y ** i for i in range(d))


def section_3(samples):
    done = terms = 0
    while done < samples:
        n = random.randint(3, 6)
        edges = [tuple(random.randrange(n) for _ in range(2)) for _ in range(random.randint(n - 1, 8))]
        table = rank_table(range(n), edges)
        if table[1] < n - 1:                                       # not connected
            continue
        s = random.randrange(n)
        loops = sum(u == v for u, v in edges)
        plain = [e for e in edges if e[0] != e[1]]
        d = {v: sum(set(e) == {s, v} for e in plain) for v in range(n)}
        N = [v for v in range(n) if d[v]]
        merged = {}
        for r in range(len(N) + 1):
            for W in itertools.combinations(N, r):
                new = [tuple(s if v in W else v for v in e) for e in plain]
                merged[frozenset(W)] = (rank_table(range(n), [e for e in new if e[0] != e[1]]),
                                        sum(u in W and v in W for u, v in plain))
        away = [e for e in plain if s not in e]
        part = {v: {v} for v in range(n) if v != s}
        for u, v in away:
            if part[u] is not part[v]:
                part[u] |= part[v]
                for w in part[v]:
                    part[w] = part[u]
        parts = {frozenset(p) for p in part.values()}
        rest = rank_table(range(n), away)
        for x in range(-1, n + 1):                                 # degree in x at most n - 1, in y at most the number of edges
            for y in range(-2, len(edges) + 1):
                T = {W: value(t, x, y) for W, (t, _) in merged.items()}
                f = {v: geometric(y, d[v]) for v in N}
                total = 0
                for W, (_, inside) in merged.items():
                    product = 1
                    for v in W:
                        product *= f[v]
                    total += (-1) ** len(W) * y ** inside * product * T[W]
                assert total == (x - 1) ** len(parts) * value(rest, x, y)
                whole = value(table, x, y)
                for C in parts:
                    for z in C & set(N):
                        total = 0
                        for W, (_, inside) in merged.items():
                            if W and W <= C:
                                full = other = 1
                                for v in W:
                                    full *= f[v]
                                    other *= f[v] if v != z else x - 1
                                total -= (-1) ** len(W) * y ** inside * (full + (other if z in W else 0)) * T[W]
                        assert whole == y ** loops * total
                        terms += 1
        done += 1
    print('Section 3: %d random connected graphs with 3 to 6 vertices, both formulas right (%d values compared)' % (done, terms), flush=True)


# ------------------------------------------------------------------ Section 4

def to_critical(a, nbrs, sink, inner):
    """Fires a together with the burning configuration until nothing changes. Returns the critical configuration and the
    script x with critical = a + x D (one round of the burning configuration is the script 1, ..., 1)."""
    a, x = dict(a), dict.fromkeys(inner, 0)
    while True:
        before = dict(a)
        for v in inner:
            a[v] += nbrs[v].count(sink)
            x[v] += 1
        active = [v for v in inner if a[v] >= len(nbrs[v])]
        while active:
            v = active.pop()
            while a[v] >= len(nbrs[v]):
                a[v] -= len(nbrs[v])
                x[v] -= 1
                for w in nbrs[v]:
                    if w != sink:
                        a[w] += 1
                        if a[w] >= len(nbrs[w]):
                            active.append(w)
        if a == before:
            return tuple(a[v] for v in inner), x


def linear_by_firing(n, edges, sink):
    nbrs = {v: [w for e in edges for w in ((e[1],) if e[0] == v else (e[0],) if e[1] == v else ())] for v in range(n)}
    inner = [v for v in range(n) if v != sink]
    classes = {}
    for chips in itertools.product(*(range(len(nbrs[v])) for v in inner)):
        critical, x = to_critical(zip(inner, chips), nbrs, sink, inner)
        classes.setdefault(critical, []).append([x[v] for v in inner])
    for scripts in classes.values():                               # b - a = (script of a) - (script of b)
        for p, q in itertools.combinations(scripts, 2):
            if min(i - j for i, j in zip(p, q)) < 0 < max(i - j for i, j in zip(p, q)):
                return False
    return True


def sets_exist(n, edges, sink):
    """Theorem 4.3 for an undirected graph"""
    inner = [v for v in range(n) if v != sink]
    count = lambda v, X: sum((u == v and w in X) + (w == v and u in X) for u, w in edges)
    degree = {v: count(v, range(n)) for v in inner}
    subsets = [set(X) for r in range(2, len(inner) - 1) for X in itertools.combinations(inner, r)]
    good = [P for P in subsets if all(count(v, P) > 0 for v in P)]
    for P, N in itertools.combinations(good, 2):
        if not P & N and all(count(v, P) > count(v, N) for v in P) and all(count(v, N) > count(v, P) for v in N):
            if all(degree[v] not in (count(v, P), count(v, N)) for v in inner if v not in P | N):
                return True
    return False


def section_4(samples):
    assert not linear_by_firing(5, [(0, 1), (1, 2), (2, 3), (3, 4)], 2)
    for n in range(3, 9):
        ring = [(i, (i + 1) % n) for i in range(n)]
        assert linear_by_firing(n, ring, 0) == (n <= 5) == (not sets_exist(n, ring, 0))
    for n in range(3, 6):
        assert linear_by_firing(n, list(itertools.combinations(range(n), 2)), 0)
    done = bad = 0
    while done < samples:
        n = random.randint(4, 7)
        edges = [tuple(random.sample(range(n), 2)) for _ in range(random.randint(n - 1, n + 3))]
        if rank_table(range(n), edges)[1] < n - 1:
            continue
        linear = linear_by_firing(n, edges, 0)
        assert linear == (not sets_exist(n, edges, 0))
        done, bad = done + 1, bad + (not linear)
    print('Section 4: examples right; criterion right for %d random graphs with 4 to 7 vertices, parallel edges allowed (%d not linear)'
          % (done, bad), flush=True)


# ------------------------------------------------------------------ Section 5

def width_for_order(order, arcs):
    """Width of the partial order on the arcs in which (u,v) is followed by (v,w) if u comes before v in this order"""
    place = {v: i for i, v in enumerate(order)}
    below = {a: set() for a in arcs}                               # all arcs that can come later on the route of a brush
    for a in sorted(arcs, key=lambda a: -place[a[0]]):
        if place[a[0]] < place[a[1]]:
            for b in arcs:
                if b[0] == a[1]:
                    below[a] |= {b} | below[b]
    partner = {}

    def augment(a, tried):
        for b in below[a]:
            if b not in tried:
                tried.add(b)
                if b not in partner or augment(partner[b], tried):
                    partner[b] = a
                    return True
        return False
    return len(arcs) - sum(augment(a, set()) for a in arcs)        # Dilworth: least number of chains


def least_width(n, arcs):
    return min(width_for_order(p, arcs) for p in itertools.permutations(range(n)))


def least_brushes(n, arcs):
    """Search through all positions of the game, from the start positions with 0, 1, 2, ... brushes. A position is the set of
    vertices that have not fired, with their brushes."""
    heads = {v: [b for a, b in arcs if a == v] for v in range(n)}
    known = {}

    def wins(left):
        if not left:
            return True
        if left not in known:
            known[left] = False
            position = dict(left)
            for v, k in left:
                if k >= len(heads[v]):
                    rest = {w: x for w, x in position.items() if w != v}
                    for way in itertools.combinations_with_replacement(heads[v] + [None], k - len(heads[v])):
                        after = dict(rest)
                        for w in list(way) + heads[v]:
                            if w in after:
                                after[w] += 1
                        if wins(tuple(sorted(after.items()))):
                            known[left] = True
                            return True
        return known[left]
    total = 0
    while True:
        for bars in itertools.combinations(range(total + n - 1), n - 1):
            ends = (-1,) + bars + (total + n - 1,)
            if wins(tuple((v, ends[v + 1] - ends[v] - 1) for v in range(n))):
                return total
        total += 1


def backward(order, arcs):
    place = {v: i for i, v in enumerate(order)}
    return sum(place[v] < place[u] for u, v in arcs)


def section_5(samples):
    done = 0
    while done < samples:
        n = random.randint(2, 4)
        arcs = [(u, v) for u in range(n) for v in range(n) if u != v and random.random() < 0.55]
        if {v for a in arcs for v in a} == set(range(n)):
            assert least_brushes(n, arcs) == least_width(n, arcs)
            done += 1
    print('Section 5: Proposition 5.1 right for %d random digraphs with at most 4 vertices' % done, flush=True)
    for _ in range(60):                                            # acyclic digraphs: the order 0, 1, 2, ... is a best one
        n = random.randint(4, 6)
        arcs = [a for a in itertools.combinations(range(n), 2) if random.random() < 0.6]
        if {v for a in arcs for v in a} == set(range(n)) and n < 6:
            assert width_for_order(range(n), arcs) == least_width(n, arcs) == width_for_order(range(n)[::-1], [a[::-1] for a in arcs])
        assert width_for_order(range(n), list(itertools.combinations(range(n), 2))) == n * n // 4
    for n, symbols, expected in ((5, (1, 2), 3), (7, (1, 2, 3), 6), (7, (1, 2, 4), 7)):
        arcs = [(x, (x + s) % n) for x in range(n) for s in symbols]
        orders = [(0,) + p for p in itertools.permutations(range(1, n))]      # the vertices are alike: let 0 fire first
        best = min(orders, key=lambda p: backward(p, arcs))
        assert backward(best, arcs) == width_for_order(best, arcs) == expected
        for p in random.sample(orders, min(len(orders), 200)):
            assert backward(p, arcs) == width_for_order(p, arcs) >= expected
        # play the game with this order: the start position is the number of backward arcs into every vertex, one brush per arc
        place = {v: i for i, v in enumerate(best)}
        brushes = {v: sum(b == v and place[v] < place[a] for a, b in arcs) for v in range(n)}
        assert sum(brushes.values()) == expected
        for v in best:
            assert brushes[v] == len(symbols)
            brushes[v] = 0
            for s in symbols:
                brushes[(v + s) % n] += 1
    arcs = {(x, (x + s) % 7) for x in range(7) for s in (1, 2, 4)}
    triangles = [{(a, b), (b, c), (c, a)} for a, b, c in itertools.permutations(range(7), 3) if a < min(b, c)]
    triangles = [t for t in triangles if t <= arcs]
    assert len(triangles) == 14 and all(sum(a in t for t in triangles) == 2 for a in arcs)
    print('Section 5: arcs x -> x + s modulo 7: 6 brushes for s in {1,2,3}, 7 for s in {1,2,4} (14 cyclic triangles, every arc in 2)')


def main():
    start = time.time()
    random.seed(5)
    section_2()
    section_3(60)
    section_4(150)
    section_5(150)
    print('%.0f seconds' % (time.time() - start))
    print('CONFIRMED')


if __name__ == '__main__':
    main()
