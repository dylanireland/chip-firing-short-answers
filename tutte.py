#!/usr/bin/env python3
"""Item 2 (Section 3) of the paper

    Four short answers on chip-firing, parking functions and brushing

The rules. The Tutte polynomial T(x,y) of a graph is 1 if there are no edges. Otherwise take an edge e: if e is a loop, then
T(G) = y T(G - e); if e is a bridge, then T(G) = x T(G / e); in all other cases T(G) = T(G - e) + T(G / e).
Let s be a vertex of a connected graph G without loops, N the set of its neighbors, and W a subset of N. G_W is the graph in
which s and the vertices of W are one vertex, without the loops that arise.

What is checked, as an identity between polynomials with whole coefficients:
  1. the eight Tutte polynomials printed in Figure 12 of the arXiv version of the paper of Perrot and Pham, so that G_W is
     understood here as it is there;
  2. Theorem 3.2: for every component of G - s, with Z = the neighbors of s in it, and every z in Z,
         T(G) = sum over nonempty W in Z of (-1)^(|W|-1) y^e(W) ([d]_W + (x-1) [z in W] [d]_(W-z)) T(G_W),
     where e(W) is the number of edges inside W, d_v the number of edges between s and v, and [d]_W is the product of
     1 + y + ... + y^(d_v - 1) over all v in W;
  3. Corollary 3.6: the sum over all W in N of (-1)^|W| y^e(W) [d]_W T(G_W) is (x-1)^c T(G - s), c the number of components
     of G - s;
  4. graphs with loops: T(G) = y^(number of loops) times the same sum.

Run it with  python3 tutte.py . The last line is CONFIRMED, or the program stops with an error.
"""
import functools
import itertools
import random
import time

ONE = {(0, 0): 1}                       # a polynomial is a dictionary: (power of x, power of y) -> coefficient


def add(p, q, factor=1):
    r = dict(p)
    for k, c in q.items():
        r[k] = r.get(k, 0) + factor * c
    return {k: c for k, c in r.items() if c}


def times(p, q):
    r = {}
    for (a, b), c in p.items():
        for (a2, b2), c2 in q.items():
            r[a + a2, b + b2] = r.get((a + a2, b + b2), 0) + c * c2
    return {k: c for k, c in r.items() if c}


def y_power(k):
    return {(0, k): 1}


X_MINUS_1 = {(1, 0): 1, (0, 0): -1}


# ------------------------------------------------------------------ graphs and Tutte polynomials
# A graph is a list of edges (u,v). Isolated vertices do not change the Tutte polynomial.

def normal(edges):
    """The same sorted list for lists that differ by the order of the edges; the vertices get the names 0, 1, 2, ..."""
    name = {}
    return tuple(sorted(tuple(sorted((name.setdefault(u, len(name)), name.setdefault(v, len(name)))))
                        for u, v in sorted((min(e), max(e)) for e in edges)))


def reach(edges, start):
    seen, stack = {start}, [start]
    while stack:
        a = stack.pop()
        for u, v in edges:
            for p, q in ((u, v), (v, u)):
                if p == a and q not in seen:
                    seen.add(q)
                    stack.append(q)
    return seen


@functools.lru_cache(maxsize=None)
def tutte(edges):
    if not edges:
        return ONE
    (u, v), rest = edges[0], edges[1:]
    if u == v:
        return times(y_power(1), tutte(normal(rest)))
    contracted = tutte(normal([(u if a == v else a, u if b == v else b) for a, b in rest]))
    if v in reach(rest, u):
        return add(tutte(normal(rest)), contracted)
    return times({(1, 0): 1}, contracted)


def T(edges):
    return tutte(normal(edges))


def contraction(edges, s, W):
    """G_W for a graph without loops"""
    name = {v: s for v in W}
    return [(p, q) for p, q in ((name.get(u, u), name.get(v, v)) for u, v in edges) if p != q]


# ------------------------------------------------------------------ the two formulas

def bracket(d, W):
    p = ONE
    for v in W:
        p = times(p, {(0, i): 1 for i in range(d[v])})
    return p


def subsets(Z):
    return itertools.chain.from_iterable(itertools.combinations(Z, r) for r in range(len(Z) + 1))


def check(vertices, all_edges, s):
    """All statements for the connected graph with these edges and the vertex s."""
    loops = sum(1 for u, v in all_edges if u == v)
    edges = [e for e in all_edges if e[0] != e[1]]
    ends = [u if v == s else v for u, v in edges if s in (u, v)]
    N = sorted(set(ends))
    d = {v: ends.count(v) for v in N}
    inside = {W: sum(1 for u, v in edges if u in W and v in W) for W in subsets(N)}
    gen = {W: T(contraction(edges, s, W)) for W in inside}
    rest = [e for e in edges if s not in e]
    parts, left = [], set(vertices) - {s}
    while left:
        parts.append(reach(rest, min(left)))
        left -= parts[-1]
    whole = T(all_edges)
    for C in parts:
        Z = [v for v in N if v in C]
        assert Z
        for z in Z:
            total = {}
            for W in subsets(Z):
                if W:
                    p = bracket(d, W)
                    if z in W:
                        p = add(p, times(X_MINUS_1, bracket(d, [v for v in W if v != z])))
                    p = times(p, y_power(inside[W]))
                    assert all(a <= 1 for a, b in p)
                    total = add(total, times(p, gen[W]), (-1) ** (len(W) - 1))
            assert times(y_power(loops), total) == whole, (all_edges, s, C, z)
    left_side = {}
    for W in gen:
        left_side = add(left_side, times(times(y_power(inside[W]), bracket(d, W)), gen[W]), (-1) ** len(W))
    right_side = T(rest)
    for _ in parts:
        right_side = times(X_MINUS_1, right_side)
    assert left_side == right_side, (all_edges, s)
    return sum(len([v for v in N if v in C]) for C in parts)


# ------------------------------------------------------------------ the example of the source

FIGURE_12_EDGES = ['sa', 'sd', 'se', 'ab', 'ac', 'ad', 'ae', 'bc', 'bd', 'be', 'cd', 'cf', 'de', 'df', 'ef']
FIGURE_12 = ['''x6 + 9x5 + 12x4y + 33x4 + 3x3y3 + 22x3y2 + 67x3y + 61x3 + 2x2y5 + 15x2y4 + 50x2y3 + 108x2y2 + 132x2y + 56x2 + 2xy7
 + 12xy6 + 39xy5 + 85xy4 + 138xy3 + 159xy2 + 101xy + 20x + y9 + 6y8 + 19y7 + 42y6 + 71y5 + 95y4 + 97y3 + 65y2 + 20y''',
             '''x5 + 2x4y + 7x4 + x3y3 + 5x3y2 + 18x3y + 19x3 + x2y5 + 5x2y4 + 16x2y3 + 38x2y2 + 49x2y + 23x2 + xy7 + 6xy6 + 18xy5
 + 38xy4 + 63xy3 + 73xy2 + 47xy + 10x + y9 + 5y8 + 14y7 + 28y6 + 44y5 + 56y4 + 54y3 + 34y2 + 10y''',
             '''x5 + 2x4y + 7x4 + x3y3 + 5x3y2 + 18x3y + 19x3 + x2y5 + 6x2y4 + 16x2y3 + 36x2y2 + 50x2y + 23x2 + xy7 + 6xy6 + 18xy5
 + 37xy4 + 61xy3 + 74xy2 + 48xy + 10x + y9 + 5y8 + 14y7 + 28y6 + 44y5 + 56y4 + 55y3 + 35y2 + 10y''',
             '''x5 + 2x4y + 7x4 + x3y3 + 6x3y2 + 17x3y + 19x3 + x2y5 + 6x2y4 + 18x2y3 + 36x2y2 + 47x2y + 23x2 + xy7 + 6xy6 + 19xy5
 + 39xy4 + 60xy3 + 69xy2 + 46xy + 10x + y9 + 5y8 + 14y7 + 28y6 + 43y5 + 53y4 + 51y3 + 33y2 + 10y''',
             '''x4 + x3y2 + 2x3y + 5x3 + x2y4 + 4x2y3 + 7x2y2 + 12x2y + 8x2 + xy6 + 5xy5 + 11xy4 + 16xy3 + 20xy2 + 16xy + 4x + y8
 + 4y7 + 9y6 + 14y5 + 17y4 + 17y3 + 12y2 + 4y''',
             '''x4 + x3y2 + 3x3y + 4x3 + x2y4 + 4x2y3 + 9x2y2 + 12x2y + 5x2 + xy6 + 5xy5 + 12xy4 + 18xy3 + 19xy2 + 11xy + 2x + y8
 + 4y7 + 9y6 + 14y5 + 16y4 + 14y3 + 8y2 + 2y''',
             '''x4 + x3y2 + 3x3y + 4x3 + x2y4 + 5x2y3 + 9x2y2 + 10x2y + 6x2 + xy6 + 5xy5 + 12xy4 + 17xy3 + 17xy2 + 12xy + 3x + y8
 + 4y7 + 9y6 + 14y5 + 16y4 + 14y3 + 9y2 + 3y''',
             'x3 + x2y2 + 3x2y + 2x2 + xy4 + 4xy3 + 6xy2 + 4xy + x + y6 + 3y5 + 5y4 + 5y3 + 3y2 + y']


def read(text):
    p = {}
    for term in text.replace('\n', '').replace(' ', '').split('+'):
        power, y_part = {'x': 0, 'y': 0}, term
        for letter in 'xy':
            head, found, tail = y_part.partition(letter)
            if found:
                digits = ''.join(itertools.takewhile(str.isdigit, tail))
                power[letter] = int(digits or 1)
                y_part = head + '*' + tail[len(digits):]
        p[power['x'], power['y']] = int(y_part.partition('*')[0] or 1)
    return p


def test_figure_12():
    printed = [read(t) for t in FIGURE_12]
    edges = [tuple(e) for e in FIGURE_12_EDGES]
    assert T(edges) == printed[0]
    computed = [T(contraction(edges, 's', W)) for W in subsets('ade') if W]
    assert sorted(sorted(p.items()) for p in computed) == sorted(sorted(p.items()) for p in printed[1:])
    check('sabcdef', edges, 's')


def connected(n, edges):
    return len(reach(edges, 0)) == n


def main():
    start = time.time()
    test_figure_12()
    print('Figure 12 of the source: all eight polynomials and both formulas are right')
    graphs = choices = 0
    for n, most in ((2, 6), (3, 3), (4, 2), (5, 1)):
        pairs = list(itertools.combinations(range(n), 2))
        for multiplicity in itertools.product(range(most + 1), repeat=len(pairs)):
            edges = [e for e, k in zip(pairs, multiplicity) for _ in range(k)]
            if connected(n, edges):
                graphs, choices = graphs + 1, choices + check(range(n), edges, 0)
        print('%d vertices, at most %d parallel edges, all labeled graphs: right, together %d graphs and %d choices of z'
              % (n, most, graphs, choices), flush=True)
    random.seed(2)
    graphs = 0
    while graphs < 150:
        n = random.randint(5, 6)
        edges = [(random.randrange(n), random.randrange(n)) for _ in range(random.randint(n, 12))]
        if connected(n, edges):
            check(range(n), edges, random.randrange(n))
            graphs += 1
    print('%d random connected graphs with 5 or 6 vertices, at most 12 edges, loops allowed: right' % graphs)
    print('%.0f seconds' % (time.time() - start))
    print('CONFIRMED')


if __name__ == '__main__':
    main()
