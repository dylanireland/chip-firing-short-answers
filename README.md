# Four short answers on chip-firing, parking functions and brushing

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

Put chips on the points of a network. A point that has at least as many chips as lines can fire: it sends
one chip along each of its lines. This game is called chip-firing. The paper in this repository,
[paper.tex](paper.tex), answers four questions about the game and its relatives that other authors left
open.

| Question | Asked in | Answer |
| --- | --- | --- |
| Are the counts of hypergraph parking functions always log-concave? | Blanton, Dochtermann, Hong, Oh and Zhan [1], Question 6.5 | no |
| Can the Tutte polynomial of a network be put together from those of its contractions at one point? | Perrot and Pham [2], Conjecture 2 | yes, with a formula |
| Can any two stable positions of the same class be compared? | Nguyen and Tran [3], end of the paper | no |
| Are (n^2 - 4n + 7)/4 brushes always enough for a regular tournament with n players? | Howell, Kavirathne and Pike [4], Conjecture 5.1 | yes |

The paper is on Hexagon: [hexagon:2612.10492](https://hexagonmath.org/2612.10492).

## 1. Fifteen numbers

The parking functions in question are lists of whole numbers c1, c2, c3 >= 0 that obey some rules. The rules
come from a set of points and edges, where an edge can join more than two points. Count the lists by their
sum. For ordinary networks these counts are always log-concave: each count, multiplied by itself, is at least
the product of its two neighbors. The question was whether this is also true when edges can be larger.

The example in the paper has four points and 13 edges. Its rules are

    c1 <= 5,  c2 <= 5,  c3 <= 12,
    c1 <= 2 or c3 <= 9,
    c2 <= 2 or c3 <= 9,
    c1 = 0 or c2 = 0 or c3 <= 4,

and for the sums 0, 1, 2, ... the counts are

    1, 3, 6, 10, 15, 21, 26, 29, 30, 29, 26, 21, 17, 11, 5.

Near the end, 21 * 21 = 441 is less than 26 * 17 = 442. So the answer is no. A complete search shows that on
four points 12 edges are never enough for an example. Anton Dochtermann asked whether there is also an example in which no
edge contains another one. There is: 16 points and 13 edges are enough, with the same fifteen numbers.

## 2. A formula for the Tutte polynomial

The Tutte polynomial of a network is a polynomial in x and y that contains a lot of information about it, for
example in how many ways its points can be colored. Choose a point s and glue it together with some of its
neighbors. This gives smaller networks. The conjecture said that the Tutte polynomial of the whole network is a
combination of those of the smaller ones, with polynomials as coefficients. This is true, and the paper has a
formula for the coefficients. For a triangle it says

    x^2 + x + y  =  (x + y)  +  x (x + y)  -  x y.

## 3. Two positions that cannot be compared

Take five points in a row, p - u - s - v - q. The point s in the middle is the sink, where chips disappear. In a
stable position no point can fire. Two positions belong to the same class if firing, forwards and backwards, leads
from one to the other. One position is above another one of its class if only backward firing is needed to get there.

The position with a single chip on u and the position with a single chip on v are in the same class. To get from
the second to the first, p and u have to fire backwards and v and q forwards, and there is no other way. So neither
is above the other. The conjecture said that this never happens. In fact it happens in almost all networks, but never in
complete ones, where every two points are joined. The paper has an exact criterion for all networks in which as many lines
lead into every point as out of it.

## 4. Brushes and tournaments

In brushing, the points hold brushes instead of chips. The points fire one after the other, each once, and at least one
brush has to go along every arrow that leaves the point. How many brushes are needed? The conjecture was about
regular tournaments: n players, every two play once, and everybody wins as often as they lose. An arrow leads from the
winner to the loser.

The answer comes from two older facts. The number of brushes is the least number of games whose result contradicts a
ranking of the players, for the best ranking. And K. B. Reid proved in 1969 that this number is at most
(n^2 - 4n + 7)/4 [5]. The paper contains short proofs of both. It also has a formula for networks without
directed cycles, which proves another conjecture, from the thesis of S. D. Kavirathne [6].

While checking this I found that Theorem 4.7 of [4] is not right for all tournaments that it names. Let seven players
sit in a circle, and let everybody beat the players 1, 2 and 4 seats further on. The theorem says that 6
brushes are enough, but 7 are needed.

## Check it

    python3 verify.py

This needs Python 3.8 or later and no other packages, and it takes less than half a minute. The last line has to be
CONFIRMED. It runs four programs, one for each section of the paper: [hypergraph.py](hypergraph.py),
[tutte.py](tutte.py), [stable.py](stable.py) and [brushing.py](brushing.py). Each of them can also be run alone and
says in its first lines what it checks.

    python3 second_check.py

This checks the same statements in other ways and shares no code with the first programs.

The programs only cover small cases. The statements for all networks rest on the proofs, which do not use the programs.
The one exception is the remark that 12 edges are never enough on four points: this is a result of the search.

## Earlier work

- For ordinary networks the counts in the first question are log-concave by theorems of C. Merino and J. Huh.
- The formula in the second part is known for x = 1: this is Proposition 9 of Perrot and Pham [2], who proved it for a larger
  class of networks. V. Brugidou found a related formula for complete networks [7].
- For chip-firing, the link with rankings goes back to A. Bjorner and L. Lovasz, with proofs by Perrot and Pham and by
  V. Kiss and L. Tothmeresz.
- That the brushes can be counted by paths is known for networks without directions, by D. Bryant, N. Francetic,
  P. Gordinowicz, D. A. Pike and P. Pralat [8].
- The bound for tournaments is a theorem of Reid [5]. For large n, H. A. Jung, J. Spencer and W. Fernandez de la Vega proved
  better ones.

How the work was made is stated in the Acknowledgments of the paper, which also has the full list of references.

1. T. Blanton, A. Dochtermann, I. Hong, S. Oh and J. Zhan, [Parking functions and chip-firing on
   hypergraphs](https://escholarship.org/uc/item/4904300w), *Combinatorial Theory* 6(4) (2026), #6.
2. K. Perrot and T. V. Pham, [Chip-firing game and a partial Tutte polynomial for Eulerian
   digraphs](https://arxiv.org/abs/1306.0294), *Electronic Journal of Combinatorics* 23(1) (2016), P1.57.
3. H. T. Nguyen and T. T. H. Tran, [A maximizing characteristic for critical configurations of chip-firing games on
   digraphs](https://arxiv.org/abs/1711.10805), *Discrete Applied Mathematics* 250 (2018), 38-46.
4. J. Howell, S. D. Kavirathne and D. A. Pike, [Brushing directed graphs](https://arxiv.org/abs/2410.04559), preprint, 2024.
5. K. B. Reid, [On sets of arcs containing no cycles in a tournament](https://doi.org/10.4153/CMB-1969-032-x), *Canadian
   Mathematical Bulletin* 12 (1969), 261-264.
6. S. D. Kavirathne, [Brushing directed graphs](https://doi.org/10.48336/69ca-0940), M.Sc. thesis, Memorial University of
   Newfoundland, 2024.
7. V. Brugidou, [A recurrence for certain Tutte polynomials](https://arxiv.org/abs/2509.20959), preprint, 2025.
8. D. Bryant, N. Francetic, P. Gordinowicz, D. A. Pike and P. Pralat, [Brushing without capacity
   restrictions](https://doi.org/10.1016/j.dam.2014.01.024), *Discrete Applied Mathematics* 170 (2014), 33-45, Lemma 2.4.

## License and citation

Programs: MIT License. Paper and text: CC BY 4.0. See [LICENSE](LICENSE) and [LICENSE-TEXT.md](LICENSE-TEXT.md). To cite this
work, use [CITATION.cff](CITATION.cff) or the "Cite this repository" button on GitHub.
