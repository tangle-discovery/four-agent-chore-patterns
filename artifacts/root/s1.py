from fractions import Fraction
from itertools import product

def construct(common, special):
    bundles = [[] for _ in range(4)]
    loads = [0] * 4
    for g in sorted(range(len(common)), key=lambda e: -common[e]):
        i = min(range(4), key=lambda j: (loads[j], j))
        bundles[i].append(g)
        loads[i] += common[g]
    chosen = min(range(4), key=lambda j: sum(special[g] for g in bundles[j]))
    return [bundles[j] for j in range(4) if j != chosen] + [bundles[chosen]]

def check(rows, bundles):
    assert sorted(g for b in bundles for g in b) == list(range(len(rows[0])))
    for i, row in enumerate(rows):
        for g in bundles[i]:
            for j in range(4):
                if j != i:
                    assert sum(row[e] for e in bundles[i] if e != g) <= sum(row[e] for e in bundles[j])

def main():
    mult = [3, 3, 2, 1, 1]
    tests = 0
    # Integer and rational fixtures, with ties; these check the implementation.
    # The universal proof is the load comparison in proof.md, not these tests.
    for costs in product((Fraction(1), Fraction(3, 2), Fraction(7)), repeat=5):
        a = [v for v, n in zip(costs, mult) for _ in range(n)]
        for bkind in (costs, tuple(reversed(costs)), tuple(Fraction(1, v) for v in costs)):
            b = [v for v, n in zip(bkind, mult) for _ in range(n)]
            check([a, a, a, b], construct(a, b))
            tests += 1
    print('S1 construction checks passed: %d fixtures' % tests)

if __name__ == '__main__':
    main()
