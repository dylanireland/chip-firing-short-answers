#!/usr/bin/env python3
"""Item 1 (Section 2) of the paper

    Four short answers on chip-firing, parking functions and brushing

The rules. A hypergraph has the vertices 0 (the sink), 1, ..., n and a list of edges, each a set of at least two vertices.
For a set T of vertices other than 0, and i in T, let deg_T(i) be the number of edges that contain i and are not contained
in T. A vector c of whole numbers >= 0 is a parking function if every nonempty T contains an i with c_i < deg_T(i). The
degree sequence counts the parking functions by the sum c_1 + ... + c_n.

What is checked, from these rules and with whole numbers only:
  1. the example with 4 vertices and 13 edges, and the example with 12 vertices and 13 different edges, have the same degree
     sequence, and this sequence is not log-concave; the 12 vertices are not a clutter (an edge contains another one), but an
     example with 16 vertices and 13 edges is one, again with the same sequence;
  2. more copies of the edge {0,3} do not repair it;
  3. on 4 vertices, no hypergraph with at most 12 edges (counted with multiplicity) has a sequence that is not log-concave,
     and up to the names of the vertices the numbers of the example are the only ones with 13 edges.

Run it with  python3 hypergraph.py . The last line is CONFIRMED, or the program stops with an error.
"""
import itertools
import random
import time


def conditions(n, edges):
    """For every nonempty T the list of all pairs (i, deg_T(i)) with i in T."""
    out = []
    for r in range(1, n + 1):
        for T in itertools.combinations(range(1, n + 1), r):
            S = set(T)
            out.append([(i, sum(1 for e in edges if i in e and not e <= S)) for i in T])
    return out


def sequence(n, edges):
    """The degree sequence, straight from the definition."""
    all_T = conditions(n, edges)
    bound = {t[0][0]: t[0][1] for t in all_T if len(t) == 1}        # T = {i} says c_i < deg_{i}(i)
    count = {}
    for c in itertools.product(*(range(bound[i]) for i in range(1, n + 1))):
        if all(any(c[i - 1] < d for i, d in t) for t in all_T):
            count[sum(c)] = count.get(sum(c), 0) + 1
    return [count.get(k, 0) for k in range(max(count) + 1)] if count else []


def failures(a):
    """The places where the sequence is not log-concave."""
    return [k for k in range(1, len(a) - 1) if a[k] ** 2 < a[k - 1] * a[k + 1]]


def unimodal(a):
    top = a.index(max(a))
    return all(a[k] <= a[k + 1] for k in range(top)) and all(a[k] >= a[k + 1] for k in range(top, len(a) - 1))


# ------------------------------------------------------------------ the two examples

EXPECTED = [1, 3, 6, 10, 15, 21, 26, 29, 30, 29, 26, 21, 17, 11, 5]


def example(extra=0):
    s = frozenset
    return [s({0, 3})] * (4 + extra) + [s({1, 3})] * 3 + [s({2, 3})] * 3 + [s({1, 2, 3})] * 2 + [s({0, 1, 2, 3})]


def separate(edges, first_new):
    """All copies of an edge except the first one get a new vertex of their own."""
    seen, out = set(), []
    for e in edges:
        if e in seen:
            e, first_new = e | {first_new}, first_new + 1
        seen.add(e)
        out.append(e)
    return out, first_new - 1


def clutter(edges, first_new):
    """Every edge that is contained in another one, or repeated, gets a new vertex of its own."""
    out = []
    for i, e in enumerate(edges):
        if any(e <= f for j, f in enumerate(edges) if j != i):
            e, first_new = e | {first_new}, first_new + 1
        out.append(e)
    return out, first_new - 1


def is_clutter(edges):
    return not any(e <= f for i, e in enumerate(edges) for j, f in enumerate(edges) if i != j)


def test_examples():
    a = sequence(3, example())
    print('4 vertices, 13 edges:', a)
    assert a == EXPECTED and sum(a) == 250 and failures(a) == [11] and unimodal(a)
    print('  a_11^2 = %d < %d = a_10 a_12' % (a[11] ** 2, a[10] * a[12]))
    edges, n = separate(example(), 4)
    assert len(edges) == len(set(edges)) == 13 and n == 11
    b = sequence(n, edges)
    assert b == a
    print('12 vertices, 13 different edges: the same sequence')
    assert not is_clutter(edges)
    edges, n = clutter(example(), 4)
    assert len(edges) == 13 and n == 15 and is_clutter(edges) and sequence(n, edges) == a
    print('16 vertices, 13 edges, no edge contains another one: the same sequence')
    for extra in range(1, 21):
        a = sequence(3, example(extra))
        assert a[-5:] == [26, 21, 17, 11, 5] and len(a) - 4 in failures(a)
    print('with 1 to 20 more copies of {0,3} the sequence still ends with 26, 21, 17, 11, 5')


# ------------------------------------------------------------------ complete search on 4 vertices
# An edge that contains 0 counts for deg_T(i) in the same way as the edges {0,i}, i in the edge. So the degree sequence depends
# only on a_i = number of edges that contain 0 and i, b_ij = number of edges {i,j}, and m = number of edges {1,2,3}. The least
# number of edges that gives these numbers is max(a_1,a_2,a_3) + b_12 + b_13 + b_23 + m.

def tent(p, q):
    """How many pairs (x,y) with 0 <= x < p, 0 <= y < q have the sum 0, 1, 2, ..."""
    return [min(s, p - 1, q - 1, p + q - 2 - s) + 1 for s in range(p + q - 1)] if p > 0 and q > 0 else []


def fast_sequence(a1, a2, a3, b12, b13, b23, m):
    """The degree sequence from the numbers a_i, b_ij, m. For a fixed c_3 the pairs (c_1,c_2) fill a rectangle without a corner."""
    d1, d2, d3 = a1 + b12 + b13 + m, a2 + b12 + b23 + m, a3 + b13 + b23 + m
    g, h = a3 + b23 + m, a3 + b13 + m                 # deg of 3 in {1,3} and in {2,3}
    pieces = [(0, a3, d1, d2, a1 + b13 + m, a2 + b23 + m), (a3, min(g, h), d1, d2, a1, a2)]
    if g < h:
        pieces.append((g, h, a1 + b12 + m, d2, a1, a2))
    if h < g:
        pieces.append((h, g, d1, a2 + b12 + m, a1, a2))
    pieces.append((max(g, h), d3, a1 + b12 + m, a2 + b12 + m, a1, a2))
    diff = [0] * (d1 + d2 + d3 + 2)
    for low, high, p, q, x, y in pieces:              # low <= c_3 < high; c_1 < p, c_2 < q; not both c_1 >= x and c_2 >= y
        if low < high:
            for s, k in enumerate(tent(p, q)):
                diff[low + s] += k
                diff[high + s] -= k
            for s, k in enumerate(tent(p - x, q - y), x + y):
                diff[low + s] -= k
                diff[high + s] += k
    out = list(itertools.accumulate(diff))
    while out and out[-1] == 0:
        out.pop()
    return out


def test_fast_sequence(samples):
    kinds = [frozenset(e) for r in (2, 3, 4) for e in itertools.combinations(range(4), r)]
    for _ in range(samples):
        edges = [random.choice(kinds) for _ in range(random.randint(3, 11))]
        a = [sum(1 for e in edges if 0 in e and i in e) for i in (1, 2, 3)]
        b = [edges.count(frozenset(e)) for e in ((1, 2), (1, 3), (2, 3))]
        assert fast_sequence(*a, *b, edges.count(frozenset((1, 2, 3)))) == sequence(3, edges)


def renamed(x):
    """The largest of the six lists of numbers that differ only by the names of the vertices 1, 2, 3."""
    a, b, m = x[:3], {frozenset((1, 2)): x[3], frozenset((1, 3)): x[4], frozenset((2, 3)): x[5]}, x[6]
    return max(tuple(a[i - 1] for i in p) + tuple(b[frozenset((p[i], p[j]))] for i, j in ((0, 1), (0, 2), (1, 2))) + (m,)
               for p in itertools.permutations((1, 2, 3)))


def search(size):
    """All cases with this number of edges; returns how many were tested and those that are not log-concave."""
    tested, bad = 0, set()
    for a1 in range(1, size + 1):
        for a2 in range(a1 + 1):
            for a3 in range(a2 + 1):
                for b12 in range(size - a1 + 1):
                    for b13 in range(size - a1 - b12 + 1):
                        for b23 in range(size - a1 - b12 - b13 + 1):
                            x = (a1, a2, a3, b12, b13, b23, size - a1 - b12 - b13 - b23)
                            a = fast_sequence(*x)
                            if a:                     # otherwise the hypergraph is not connected
                                tested += 1
                                if failures(a):
                                    bad.add(renamed(x))
                                assert unimodal(a)
    return tested, sorted(bad)


def main():
    start = time.time()
    random.seed(1)
    test_examples()
    test_fast_sequence(400)
    print('complete search on 4 vertices, numbers a1 a2 a3 b12 b13 b23 m as explained in the program')
    total = 0
    for size in range(1, 13):
        tested, bad = search(size)
        total += tested
        assert not bad
    print('  at most 12 edges: %d cases, all log-concave and unimodal' % total)
    tested, bad = search(13)
    assert bad == [(5, 1, 1, 3, 3, 0, 2)]             # the example, with the vertex 3 renamed to 1
    print('  13 edges: %d cases, all unimodal; up to the names of 1, 2, 3 only %s is not log-concave' % (tested, bad[0]))
    print('%.0f seconds' % (time.time() - start))
    print('CONFIRMED')


if __name__ == '__main__':
    main()
