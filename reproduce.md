# Reproduce the eight decisions

Prerequisites: Python 3, g++, z3-solver 5.5.0.0 and cvc5 1.5.0.

From the repository root, install dependencies in a local virtual environment:

```sh
python3 -m venv .venv
.venv/bin/pip install z3-solver==5.5.0.0 cvc5==1.5.0
```

Run the complete check from the same directory.

```sh
.venv/bin/python artifacts/root/reproduce.py
```

The reproducer validates the eight verdicts and final line, extracts files to a temporary directory, runs valid/degraded/malformed certificate controls, checks the S1 construction, regenerates each S2–S6 certificate byte for byte, runs the per-kind formula in Z3 and cvc5, independently re-encodes every labelled chore in cvc5, and exhaustively checks S7/S8 with two programs sharing no code. It exits with a nonzero status on failure. The successful final line is:

```text
ALL EIGHT SHAPES INDEPENDENTLY VERIFIED
```

All arithmetic in the proof checks is exact linear-real arithmetic. Each solver check has a 1,800-second default limit; timeouts fail verification. The longest initial S3 checks took about seven minutes each; the full packet can take tens of minutes. Runtime depends on the machine and solver build.

For one certificate with the two checkers and the certificate in one directory:

```sh
python check-cover.py S3 S3.clauses
python recheck-cover-cvc5.py S3 S3.clauses
```

The direct proof of S1 is in [proof.md](proof.md). Positive counterexample matrices, shape validation, and exhaustive enumeration outputs are in [refutations.md](refutations.md).
