#!/usr/bin/env python3
"""Runs the four programs that belong to the paper

    Four short answers on chip-firing, parking functions and brushing

one after the other: hypergraph.py (Section 2), tutte.py (Section 3), stable.py (Section 4), brushing.py (Section 5). Each of
them can also be run alone, and its first lines say what it checks. Python 3, no other packages, whole numbers only.
second_check.py checks the same statements in another way and shares no code with these programs.

Run it with  python3 verify.py . The last line is CONFIRMED, or the program stops with an error.
"""
import brushing
import hypergraph
import stable
import tutte


def main():
    for section, program in enumerate((hypergraph, tutte, stable, brushing), 2):
        print('--- Section %d: %s.py' % (section, program.__name__), flush=True)
        program.main()
    print('--- all four programs')
    print('CONFIRMED')


if __name__ == '__main__':
    main()
