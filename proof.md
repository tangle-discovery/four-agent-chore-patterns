# S1

**PROVED.** More generally, any additive strictly positive chores instance with four agents, three of whom have the same cost function, admits EFX, for any number of chores and any pattern of copies.

Let the common cost be a. Sort the chores in nonincreasing a-cost, breaking ties arbitrarily. Starting with four empty bundles, assign each chore to a bundle of minimum current a-cost. For any final nonempty bundle B, let e be its last assigned chore. It is a cheapest chore in B. Immediately before e was assigned, B had cost a(B)-a(e), and this was at most the current cost of every other bundle. Those other costs only increase. Hence a(B)-a(e) <= a(C) for every other final bundle C. For every g in B, a(g) >= a(e), so a(B)-a(g) <= a(C). Empty bundles satisfy the definition vacuously. Thus every bundle in this partition is EFX under a, regardless of which of the common agents receives it.

Let agent 4 choose a bundle of minimum cost according to her own cost function, and give the remaining three bundles to agents 1, 2 and 3. Agent 4 has no envy, and removing any positive-cost chore can only reduce her cost. Each common agent satisfies the inequalities already proved for the partition. This is an EFX allocation.

No assumptions about kind order or absence of ties were made. S1's specified multiplicities are a special case. The proof is mathematical; finite numerical testing is not its justification.

The optional [construction implementation](artifacts/root/s1.py) uses exact rational arithmetic and checks all EFX inequalities in 729 deterministic fixtures, including ties. Executed output:

```text
S1 construction checks passed: 729 fixtures
```

Root review independently checked the critical inequality: before the final insertion into B, every other bundle already cost at least a(B minus e); their later insertions preserve that inequality.

# Exact finite-cover proof

The following computation proves S2, S3, S4, S5 and S6 over **all strictly positive real profiles, with every kind order and every tie**.

For multiplicities m[k], introduce positive real costs x[t,k], one for each type t and kind k. Scale each type's row so that sum_k m[k]*x[t,k] = 1. Every strictly positive profile admits this normalization, which preserves EFX and the required shared-agent equalities.

For a listed allocation A, its failure of EFX is exactly the finite disjunction

    F_A(x) = OR over i, g in A_i, j != i:
             c_i(A_i minus g) > c_i(A_j).

Let C be a finite list of complete allocations. The normalized positive domain together with AND_{A in C} F_A(x) is an exact linear-real formula. An UNSAT answer proves that every allowed profile has an EFX allocation among C. This argument needs no claim that C contains every allocation.

The finitely many linear forms partition the real domain by their signs. Exact QF_LRA solving rules out all sign cells on which every listed allocation fails. This is a finite comparison cover of all cost profiles, without a cost grid, numerical tolerance, kind sorting, or distinctness assumption. A tie in an EFX comparison is covered because failure uses strict >.

The [count-table generator](artifacts/root/full-count-cover.py) distributes each kind's copies as weak compositions among the four agents and emits complete labelled allocations. Its filters merely reduce the allocation list: omitting a candidate cannot make the UNSAT cover argument unsound. The independent checker validates every listed partition.

The first [encoder](artifacts/root/check-cover.py) expresses each comparison by kind counts and calls both Z3 and cvc5. Removing any copy of one kind gives the same comparison, so one removal per represented kind suffices in this encoding. The [independent encoder](artifacts/root/recheck-cover-cvc5.py) imports no discovery or first-checker code. It instead introduces one variable per agent type and labelled copy, asserts kind equalities explicitly, and builds every individual i,g,j comparison directly through cvc5's API. No pin, imported cut, or insertion lemma is used.

Both encodings passed a known-good eight-identical-chore control and rejected a degraded empty certificate as SAT. The certificate allocation counts and solver outputs follow; [complete output](artifacts/root/cover-output.log) and the [packet reproducer](artifacts/root/reproduce.py) are included. Dependencies: Python 3, z3-solver 5.5.0.0, cvc5 1.5.0, and g++ for the refutations.

## S2

**PROVED.** Multiplicities 4,2,2,2; agent type sizes 2,1,1. The [certificate](certificates/S2.clauses) has 3,362 complete allocations. First encoding: Z3 and cvc5 UNSAT. Independent per-copy encoding: cvc5 UNSAT.

## S3

**PROVED.** Multiplicities 5,2,1,1,1; agent type sizes 2,1,1. The [certificate](certificates/S3.clauses) has 4,869 complete allocations. The per-kind encoding is UNSAT in Z3 (378.071 seconds) and cvc5 (404.211 seconds). The independently written per-copy encoding is UNSAT in cvc5 (418.111 seconds).

## S4

**PROVED.** Multiplicities 6,1,1,1; four independent agents. The [certificate](certificates/S4.clauses) has 880 complete allocations. First encoding: Z3 and cvc5 UNSAT. Independent per-copy encoding: cvc5 UNSAT.

## S5

**PROVED.** Multiplicities 6,1,1,1,1; agent type sizes 2,2. The [certificate](certificates/S5.clauses) has 1,454 complete allocations. First encoding: Z3 and cvc5 UNSAT. Independent per-copy encoding: cvc5 UNSAT.

## S6

**PROVED.** Multiplicities 5,2,1,1; four independent agents. The [certificate](certificates/S6.clauses) has 1,596 complete allocations. First encoding: Z3 and cvc5 UNSAT. Independent per-copy encoding: cvc5 UNSAT.

To check any certificate after placing its allocation file and both Python scripts in the same directory, run (substitute the shape label as needed):

~~~sh
python check-cover.py S2 S2.clauses
python recheck-cover-cvc5.py S2 S2.clauses
~~~

To rerun the entire delivered packet from the repository root, run the [reproducer](artifacts/root/reproduce.py). It regenerates every cover byte for byte, checks both encodings, reruns the S1 construction fixtures, and exhaustively rechecks both refutations.

The certificates also give an allocation procedure for any particular instance: scan the listed allocations and return the first satisfying all EFX comparisons. The cover proof guarantees that this scan succeeds. No solver is needed to allocate a supplied instance once its certificate is available.

The [full verification log](artifacts/root/reproduce-final.log) records the controls, regeneration, solver outcomes and exhaustive checks.
