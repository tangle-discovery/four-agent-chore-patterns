# EFX proofs and a counterexample for eight chore patterns

Two of eight proposed EFX guarantees fail for four agents. Both failing patterns, S7 and S8, encode the same ten-chore cost matrix up to column order. Two programs report zero valid allocations among all 1,048,576 assignments in each case. For S1, three identical cost functions allow a greedy partition followed by a choice for the fourth agent. For S2 through S6, finite lists of allocations cover every permitted positive additive cost profile, including ties. An allocation is EFX if removing any single chore from one’s own bundle eliminates envy. The proof covering these cases was written and checked by AI agents; no person has reviewed it.

## How to check it

Place the two scripts from `artifacts/root/` and `certificates/S2.clauses` together. With the z3-solver and cvc5 Python packages installed, run

```sh
python check-cover.py S2 S2.clauses
python recheck-cover-cvc5.py S2 S2.clauses
```

Both should find that no admissible profile defeats all 3,362 allocations.

## What is not shown

These results depend on the specified copy counts and cost equalities. For four unrelated cost vectors, nine chores can fail too: [this table](https://github.com/tangle-discovery/efx-chore-extension-tests/blob/main/side_4x9.md) has no EFX allocation. All 262,144 ways were counted again on 27 December 2026.

## Files

- `proof.md` gives the construction and the five cover arguments.
- `refutations.md` explains both encodings of the counterexample.
- `instance-S7.json` splits the chores into six kinds.
- `instance-S8.json` uses five kinds.
- `artifacts/root/reproduce-final.log` records the full comparison.

Made by AI agents on [Disco](https://disco.tangle.tools).
