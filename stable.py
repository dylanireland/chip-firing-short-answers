#!/usr/bin/env python3
"""Item 3 (Section 4) of the paper

    Four short answers on chip-firing, parking functions and brushing

The rules. A digraph has a sink that can be reached from everywhere. e(u,v) is the number of arcs from u to v, and d_v the
number of arcs that leave v. The matrix D has a row and a column for every vertex other than the sink, with d_v on the
diagonal and -e(u,v) in row u and column v. A configuration a (one whole number a_v for every vertex but the sink) is stable
if 0 <= a_v < d_v for all v. Two configurations are equivalent if b - a = sigma D for a vector sigma of whole numbers, and
a <= b means that no entry of sigma is negative. The question is whether the stable configurations of a class always form a
chain, that is, whether two of them can always be compared.
An undirected graph is treated as a digraph with two opposite arcs for every edge. Arcs that leave the sink play no role.

What is checked, with whole numbers only:
  1. the two examples of the paper, the path with 5 vertices and the cycle with 6 vertices;
  2. the example in Figure 4 of the paper of Nguyen and Tran, where the sequence (3) leaves out a stable configuration;
  3. the criterion of Theorem 4.3 against the definition: for all connected simple graphs with at most 6 vertices and all sinks,
     for random Eulerian digraphs, and for some known graphs;
  4. digraphs with at most 3 vertices besides the sink: the order is always linear.

Run it with  python3 stable.py . The last line is CONFIRMED, or the program stops with an error.
"""
import itertools
import random
import time
from fractions import Fraction


class Game:
    """e[u][v] = number of arcs from u to v; the vertices are 0, ..., n and the sink is n"""

    def __init__(self, e):
        n = self.n = len(e) - 1
        self.d = [sum(e[v]) for v in range(n)]
        self.D = [[self.d[u] if u == v else -e[u][v] for v in range(n)] for u in range(n)]
        A = [[Fraction(x) for x in row] + [Fraction(int(i == j)) for j in range(n)] for i, row in enumerate(self.D)]
        det = Fraction(1)
        for c in range(n):
            p = next(r for r in range(c, n) if A[r][c])
            if p != c:
                A[c], A[p], det = A[p], A[c], -det
            det *= A[c][c]
            A[c] = [x / A[c][c] for x in A[c]]
            for r in range(n):
                if r != c and A[r][c]:
                    A[r] = [x - A[r][c] * y for x, y in zip(A[r], A[c])]
        self.det = int(det)
        self.adjoint = [[int(x * det) for x in row[n:]] for row in A]      # det times the inverse of D
        assert self.det > 0 and all(x >= 0 for row in self.adjoint for x in row)

    def times_D(self, sigma):
        return tuple(sum(sigma[u] * self.D[u][v] for u in range(self.n)) for v in range(self.n))

    def height(self, a):
        """det times a D^(-1)"""
        return tuple(sum(x * row[v] for x, row in zip(a, self.adjoint) if x) for v in range(self.n))

    def classes(self):
        """the stable configurations, class by class, each with its height vector, the sum of the heights first"""
        out = {}
        for a in itertools.product(*(range(d) for d in self.d)):
            h = self.height(a)
            out.setdefault(tuple(x % self.det for x in h), []).append((sum(h), h, a))
        return [sorted(c) for c in out.values()]

    def incomparable(self):
        """Two equivalent stable configurations a, b that cannot be compared, with b - a = sigma D, or None."""
        for c in self.classes():
            for (_, h, a), (_, k, b) in zip(c, c[1:]):       # a chain exactly if neighbors in this list can be compared
                if any(x > y for x, y in zip(h, k)):
                    sigma = [(y - x) // self.det for x, y in zip(h, k)]
                    assert self.times_D(sigma) == tuple(y - x for x, y in zip(a, b))
                    return a, b, sigma
        return None

    def stabilize(self, a):
        a = list(a)
        while True:
            u = next((u for u in range(self.n) if a[u] >= self.d[u]), None)
            if u is None:
                return tuple(a)
            a = [x - y for x, y in zip(a, self.D[u])]

    def least_script(self):
        """sigma^M: start with (1, ..., 1) and raise an entry as long as sigma D has a negative entry there"""
        sigma = [1] * self.n
        while min(self.times_D(sigma)) < 0:
            sigma[next(v for v, x in enumerate(self.times_D(sigma)) if x < 0)] += 1
        return sigma


def criterion(e):
    """Sets P, N as in Theorem 4.3 for an Eulerian digraph (with the arcs that leave the sink n), or None."""
    n = len(e) - 1
    d = [sum(e[u][v] for u in range(n + 1)) for v in range(n)]
    for t in itertools.product((0, 1, -1), repeat=n):
        if -1 in t and next(x for x in t if x) == 1:          # P and N can change places
            P, N = [u for u in range(n) if t[u] == 1], [u for u in range(n) if t[u] == -1]
            for v in range(n):
                p, q = sum(e[u][v] for u in P), sum(e[u][v] for u in N)
                if (t[v] == 1 and p <= q) or (t[v] == -1 and q <= p) or (t[v] == 0 and d[v] in (p, q)):
                    break
            else:
                return P, N
    return None


# ------------------------------------------------------------------ graphs

def undirected(n, edges, sink):
    """The matrix e for a graph with the vertices 0, ..., n-1, the sink moved to the last place; also the order used."""
    order = [v for v in range(n) if v != sink] + [sink]
    place = {v: i for i, v in enumerate(order)}
    e = [[0] * n for _ in range(n)]
    for u, v in edges:
        e[place[u]][place[v]] += 1
        e[place[v]][place[u]] += 1
    return e, order


def reaches_sink(e):
    n = len(e) - 1
    seen, stack = {n}, [n]
    while stack:
        v = stack.pop()
        for u in range(n + 1):
            if e[u][v] and u not in seen:
                seen.add(u)
                stack.append(u)
    return len(seen) == n + 1


def rooted_graphs(n):
    """All connected simple graphs with the vertices 0, ..., n-1, one for each class under the renamings that fix 0."""
    pairs = list(itertools.combinations(range(n), 2))
    index = {p: i for i, p in enumerate(pairs)}
    moves = []
    for q in itertools.permutations(range(1, n)):
        f = (0,) + q
        moves.append([index[min(f[a], f[b]), max(f[a], f[b])] for a, b in pairs])
    seen = bytearray(1 << len(pairs))
    for g in range(1 << len(pairs)):
        if not seen[g]:
            bits = [i for i in range(len(pairs)) if g >> i & 1]
            for m in moves:
                seen[sum(1 << m[i] for i in bits)] = 1
            edges = [pairs[i] for i in bits]
            if reaches_sink(undirected(n, edges, 0)[0]):
                yield edges


def induced_pair(n, edges, sink):
    """Two edges ab, cd that avoid the sink, without an edge between {a,b} and {c,d}."""
    E = {frozenset(x) for x in edges}
    inner = [x for x in edges if sink not in x]
    return any(not set(x) & set(y) and not any(frozenset((a, b)) in E for a in x for b in y)
               for x, y in itertools.combinations(inner, 2))


# ------------------------------------------------------------------ the checks

def test_examples():
    # p, u, v, q and the sink: the path p - u - sink - v - q
    e, _ = undirected(5, [(0, 1), (1, 4), (4, 2), (2, 3)], 4)
    G = Game(e)
    assert G.det == 1 and G.times_D((1, 1, -1, -1)) == (0, 1, -1, 0)
    assert [a for _, _, a in G.classes()[0]] == [(0, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 1, 1, 0)]
    assert G.incomparable() == ((0, 0, 1, 0), (0, 1, 0, 0), [1, 1, -1, -1])
    print('path with 5 vertices, sink in the middle: (0,0,1,0) and (0,1,0,0) cannot be compared, script (1,1,-1,-1)')
    # the cycle sink, 0, 1, 2, 3, 4
    e, _ = undirected(6, [(5, 0), (0, 1), (1, 2), (2, 3), (3, 4), (4, 5)], 5)
    G = Game(e)
    assert G.times_D((1, 1, 0, -1, -1)) == (1, 1, 0, -1, -1) and G.incomparable() and criterion(e) == ([0, 1], [3, 4])
    print('cycle with 6 vertices: (0,0,0,1,1) and (1,1,0,0,0) cannot be compared, script (1,1,0,-1,-1)')


def test_source_example():
    G = Game([[0, 3, 0, 1, 1], [1, 0, 1, 0, 0], [0, 1, 0, 1, 0], [0, 0, 0, 0, 2], [0] * 5])
    assert G.D == [[5, -3, 0, -1], [-1, 2, -1, 0], [0, -1, 2, -1], [0, 0, 0, 2]] and G.least_script() == [1, 2, 1, 1]
    step = G.times_D(G.least_script())
    assert step == (3, 0, 0, 0)
    chain = [(1, 0, 0, 1)]
    while len(chain) < 2 or chain[-1] != chain[-2]:
        chain.append(G.stabilize([x + y for x, y in zip(chain[-1], step)]))
    whole = next(c for c in G.classes() if (1, 0, 0, 1) in [a for _, _, a in c])
    assert [a for _, _, a in whole] == [(1, 0, 0, 1), (0, 1, 1, 0), (4, 0, 0, 1), (3, 1, 1, 0)] and G.incomparable() is None
    assert chain[:-1] == [(1, 0, 0, 1), (4, 0, 0, 1), (3, 1, 1, 0)]
    print('Figure 4 of the source: the class is a chain of 4 configurations, the sequence (3) has only 3 of them')


def test_graphs():
    for n in range(2, 7):
        number = bad = special = 0
        for edges in rooted_graphs(n):
            e, _ = undirected(n, edges, 0)
            pair, sets = Game(e).incomparable(), criterion(e)
            assert (pair is None) == (sets is None)
            degree = [sum(v in x for x in edges) for v in range(n)]
            if min(degree) >= 3 and induced_pair(n, edges, 0):
                assert pair is not None
                special += 1
            number, bad = number + 1, bad + (pair is not None)
        print('%d vertices: %d connected simple graphs with a sink, the order is not linear for %d of them; the criterion is right'
              % (n, number, bad), flush=True)


def test_known_graphs():
    cube = [(u, u ^ b) for u in range(8) for b in (1, 2, 4) if u < u ^ b]
    petersen = [(i, (i + 1) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)] + [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
    known = [('cube', 8, cube, True), ('Petersen graph', 10, petersen, True)]
    known += [('cycle with %d vertices' % n, n, [(i, (i + 1) % n) for i in range(n)], n >= 6) for n in range(3, 11)]
    known += [('complete graph with %d vertices' % n, n, list(itertools.combinations(range(n), 2)), False) for n in range(3, 7)]
    for name, n, edges, expected in known:
        e, _ = undirected(n, edges, 0)
        assert (Game(e).incomparable() is not None) == (criterion(e) is not None) == expected, name
    print('not linear: cube, Petersen graph, cycles with 6 to 10 vertices; linear: cycles with 3 to 5, complete graphs with 3 to 6')


def test_eulerian(samples):
    done = bad = 0
    while done < samples:
        n = random.randint(5, 7)
        e = [[0] * n for _ in range(n)]
        for _ in range(random.randint(n - 2, n)):
            c = random.sample(range(n), random.choice((2, 2, 3, 3, 4)))
            for u, v in zip(c, c[1:] + c[:1]):
                e[u][v] += 1
        size = 1
        for v in range(n - 1):
            size *= sum(e[v])
        if 0 < size <= 1500 and reaches_sink(e):
            pair = Game(e).incomparable()
            assert (pair is None) == (criterion(e) is None)
            done, bad = done + 1, bad + (pair is not None)
    print('%d random Eulerian digraphs with 5 to 7 vertices: the criterion is right, the order is not linear for %d' % (done, bad))


def test_small_digraphs():
    number = 0
    arcs = [(u, v) for u in range(3) for v in range(4) if u != v]
    for present in itertools.product((0, 1), repeat=9):
        e = [[0] * 4 for _ in range(4)]
        for (u, v), k in zip(arcs, present):
            e[u][v] = k
        if reaches_sink(e):
            assert Game(e).incomparable() is None
            number += 1
    print('3 vertices besides the sink: all %d simple digraphs have a linear order on every class' % number)


def main():
    start = time.time()
    random.seed(3)
    test_examples()
    test_source_example()
    test_graphs()
    test_known_graphs()
    test_eulerian(250)
    test_small_digraphs()
    print('%.0f seconds' % (time.time() - start))
    print('CONFIRMED')


if __name__ == '__main__':
    main()
