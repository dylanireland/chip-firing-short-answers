#!/usr/bin/env python3
"""Item 4 (Section 5) of the paper

    Four short answers on chip-firing, parking functions and brushing

The rules. Brushes lie on the vertices of a digraph. The vertices fire one after the other, each once. A vertex can fire if it
holds at least as many brushes as arcs leave it (a vertex without any arc needs one brush). It sends at least one brush along
every arc that leaves it; the other brushes go along these arcs too, or stay. B is the least number of brushes in a start
position from which all vertices can fire in some order.
For an order of the vertices, an arc is backward if its head comes before its tail. fas is the least number of backward arcs.

What is checked, with B found by a complete search in the game:
  1. B = fas for all digraphs with 2, 3 or 4 vertices in which every vertex has as many incoming as outgoing arcs (at least one);
  2. B = the largest number of arcs of which no two lie on a common directed path, for acyclic digraphs with at most 5 vertices;
  3. regular tournaments with 3, 5 and 7 vertices: all values of B, against (n^2-1)/8 and (n^2-4n+7)/4;
  4. the tournaments with a cyclic group as vertex set, 7 and 9 vertices: fas is not always (n^2-1)/8;
  5. the largest fas of all tournaments with at most 6 vertices, against the bound of Reid, and two larger tournaments.

Run it with  python3 brushing.py . The last line is CONFIRMED, or the program stops with an error.
"""
import functools
import itertools
import random
import time


def fas(n, out):
    """Least number of backward arcs; out[v] = set of heads of the arcs that leave v, as a bit pattern."""
    best = [0] + [n * n] * ((1 << n) - 1)
    for done in range(1 << n):                         # the vertices in done come first, in the best order
        for v in range(n):
            if not done >> v & 1:
                cost = best[done] + bin(out[v] & done).count('1')
                if cost < best[done | 1 << v]:
                    best[done | 1 << v] = cost
    return best[-1]


def placements(n, k):
    """All ways to put k brushes on n vertices"""
    if n == 1:
        yield (k,)
        return
    for first in range(k + 1):
        for rest in placements(n - 1, k - first):
            yield (first,) + rest


def brushing_number(n, out):
    into = [sum(1 << u for u in range(n) if out[u] >> v & 1) for v in range(n)]
    need = [bin(out[v]).count('1') if out[v] or into[v] else 1 for v in range(n)]
    all_fired = (1 << n) - 1

    @functools.lru_cache(maxsize=None)
    def clean(fired, brushes):
        """Can the other vertices fire, too? brushes[v] is set to 0 for the vertices that have fired."""
        if fired == all_fired:
            return True
        for v in range(n):
            if fired >> v & 1 or brushes[v] < need[v]:
                continue
            now = fired | 1 << v
            heads = [w for w in range(n) if out[v] >> w & 1 and not now >> w & 1]
            after = list(brushes)
            after[v] = 0
            for w in heads:
                after[w] += 1
            spare = brushes[v] - need[v] if heads else 0       # brushes that stay, or that go to fired vertices, are lost
            for used in range(spare + 1):
                for extra in placements(len(heads), used) if heads else [()]:
                    new = list(after)
                    for w, x in zip(heads, extra):
                        new[w] += x
                    if clean(now, tuple(new)):
                        return True
        return False

    k = 0
    while not any(clean(0, p) for p in placements(n, k)):
        k += 1
    return k


def digraph(n, arcs):
    out = [0] * n
    for u, v in arcs:
        out[u] |= 1 << v
    return tuple(out)


# ------------------------------------------------------------------ the checks

def test_balanced():
    for n in (2, 3, 4):
        arcs = [(u, v) for u in range(n) for v in range(n) if u != v]
        number = 0
        for bits in range(1 << len(arcs)):
            chosen = [a for i, a in enumerate(arcs) if bits >> i & 1]
            if all(0 < sum(a[0] == v for a in chosen) == sum(a[1] == v for a in chosen) for v in range(n)):
                out = digraph(n, chosen)
                assert brushing_number(n, out) == fas(n, out)
                number += 1
        print('%d vertices: B = fas for all %d digraphs with in-degree = out-degree > 0 everywhere' % (n, number), flush=True)


def width(n, chosen):
    """The largest number of arcs of an acyclic digraph with the arcs u -> v, u < v, no two of them on a common path."""
    path = [[u == v for v in range(n)] for u in range(n)]
    for u in reversed(range(n)):
        for a, b in chosen:
            if a == u:
                path[u] = [x or y for x, y in zip(path[u], path[b])]
    later = {a: {b for b in chosen if path[a[1]][b[0]]} for a in chosen}

    def largest(left):
        if not left:
            return 0
        a, rest = left[0], left[1:]
        return max(largest(rest), 1 + largest([b for b in rest if b not in later[a] and a not in later[b]]))
    return largest(chosen)


def test_acyclic(samples):
    number = 0
    for n in (2, 3, 4, 5):
        arcs = list(itertools.combinations(range(n), 2))
        for bits in range(1 << len(arcs)) if n < 5 else random.sample(range(1 << len(arcs)), samples):
            chosen = [a for i, a in enumerate(arcs) if bits >> i & 1]
            if all(any(v in a for a in chosen) for v in range(n)):
                w = width(n, chosen)
                assert brushing_number(n, digraph(n, chosen)) == w <= n * n // 4
                assert len(chosen) < len(arcs) or w == n * n // 4
                number += 1
    print('%d acyclic digraphs with at most 5 vertices, none isolated: B = width <= n^2/4, with equality for transitive tournaments'
          % number, flush=True)


def regular_tournaments(n):
    """All regular tournaments on 0, ..., n-1 in which 0 beats 1, ..., (n-1)/2"""
    m = (n - 1) // 2
    pairs = list(itertools.combinations(range(1, n), 2))

    def go(i, out, score):
        if i == len(pairs):
            if all(s == m for s in score[1:]):
                yield tuple(out)
            return
        for u, v in (pairs[i], pairs[i][::-1]):
            if score[u] < m:
                out[u] |= 1 << v
                score[u] += 1
                yield from go(i + 1, out, score)
                out[u] ^= 1 << v
                score[u] -= 1
    first = [sum(1 << v for v in range(1, m + 1))] + [0] * m + [1] * m
    yield from go(0, first, [m] + [0] * m + [1] * m)


def cyclic_triples(n, out):
    """How many vertices have an out-neighborhood that contains a cyclic triangle; tells the three types with n = 7 apart"""
    def cyclic(S):
        return any(out[a] >> b & 1 and out[b] >> c & 1 and out[c] >> a & 1 for a, b, c in itertools.permutations(S, 3))
    return sum(cyclic([w for w in range(n) if out[v] >> w & 1]) for v in range(n))


def rotational(n, S):
    return tuple(sum(1 << (v + s) % n for s in S) for v in range(n))


def symbol_sets(n):
    for signs in itertools.product((1, -1), repeat=(n - 1) // 2):
        yield tuple(sorted(s * x % n for s, x in zip(signs, range(1, n))))


def test_regular():
    for n, kinds in ((3, 1), (5, 1), (7, 3)):
        types = {}
        for out in regular_tournaments(n):
            types.setdefault(cyclic_triples(n, out), []).append(out)
        assert len(types) == kinds
        values = {}
        for t, members in sorted(types.items()):
            b = brushing_number(n, members[0])
            assert {fas(n, out) for out in members} == {b}
            values[t] = b
        assert min(values.values()) == (n * n - 1) // 8 and max(values.values()) == (n * n - 4 * n + 7) // 4
        print('%d vertices: %d regular tournament(s), B = %s; (n^2-1)/8 = %d, (n^2-4n+7)/4 = %d'
              % (n, kinds, sorted(values.values()), (n * n - 1) // 8, (n * n - 4 * n + 7) // 4), flush=True)
    paley = rotational(7, (1, 2, 4))
    assert brushing_number(7, paley) == fas(7, paley) == 7 and brushing_number(7, rotational(7, (1, 2, 3))) == 6
    print('7 vertices, arcs x -> x + s: B = 6 for s in {1,2,3}, but B = 7 for s in {1,2,4}')


def test_rotational():
    for n in (7, 9):
        values = {S: fas(n, rotational(n, S)) for S in symbol_sets(n)}
        value = (n * n - 1) // 8
        assert min(values.values()) == value == values[tuple(range(1, (n + 1) // 2))]
        others = sorted(S for S in values if values[S] != value)
        print('cyclic group of order %d: fas = %d for %d of the %d symbol sets, larger for %d, for example %s: %d'
              % (n, value, len(values) - len(others), len(values), len(others), others[0], values[others[0]]))


def test_tournaments():
    largest = {}
    for n in range(2, 7):
        pairs = list(itertools.combinations(range(n), 2))
        largest[n] = 0
        for bits in range(1 << len(pairs)):
            if n > 3 and bits & 3 != 3:                        # some vertex beats two others; let 0 beat 1 and 2
                continue
            out = digraph(n, [p if bits >> i & 1 else p[::-1] for i, p in enumerate(pairs)])
            largest[n] = max(largest[n], fas(n, out))
        m = n // 2
        assert largest[n] == ((m - 1) ** 2 if n % 2 == 0 else m * m - m + 1)
    print('largest fas of all tournaments with n vertices:', largest, '= the bound of Reid')
    c3c3 = digraph(9, [(u, v) for u in range(9) for v in range(9)
                       if (v // 3 - u // 3) % 3 == 1 or (u // 3 == v // 3 and (v - u) % 3 == 1)])
    paley = rotational(11, (1, 3, 4, 5, 9))
    assert all(bin(x).count('1') == 4 for x in c3c3) and fas(9, c3c3) == 12 and fas(11, paley) == 20
    print('9 vertices, three cyclic triangles in a cycle: 12; 11 vertices, quadratic residues: 20; both equal to (n-1)(n-3)/4')


def main():
    start = time.time()
    random.seed(4)
    test_balanced()
    test_acyclic(120)
    test_regular()
    test_rotational()
    test_tournaments()
    print('%.0f seconds' % (time.time() - start))
    print('CONFIRMED')


if __name__ == '__main__':
    main()
