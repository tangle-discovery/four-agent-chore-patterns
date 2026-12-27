# S7 and S8

Both shapes are **REFUTED**. Each linked instance has one positive integer cost row per agent over the stated kinds:

- [instance-S7.json](instance-S7.json), multiplicities 3,2,2,1,1,1.
- [instance-S8.json](instance-S8.json), multiplicities 3,3,2,1,1.

The S7 rows are (12,446,494,156,446,494) twice and (64,4,88,34,4,88) twice. The S8 rows are (12,446,494,156,494) twice and (64,4,88,34,88) twice. The extra coincidences between kinds and between agents are allowed by the commission. Every cost is strictly positive.

Each instance is tested over all 4^10 = 1,048,576 labelled allocations, with no symmetry pruning, by two independently written programs:

1. [exhaustive.cpp](artifacts/root/exhaustive.cpp) converts each base-four integer into bundles and explicitly tests the defining inequality for every removed chore and every other bundle.
2. The independently authored toolkit [efx_lead.py](artifacts/root/efx_lead.py) uses Cartesian products, bundle totals and the minimum own chore. This is equivalent because removing the cheapest own chore leaves the greatest residual cost. Empty bundles are treated vacuously.

Both enumerate every owner function from the ten labelled copies to four agents, including empty bundles. Thus zero valid allocations is an exhaustive refutation. They share no implementation code. The [recheck driver](artifacts/root/recheck-instances.py) validates the shapes and positivity, expands copies, compiles the C++ enumerator, runs both programs, and checks outputs. It also tests a one-chore known-good input and refusal of zero-cost inputs. The instructions in [reproduce.md](reproduce.md) start from the repository root.

Executed on the exact staged page bytes, with g++ and Python 3:

```text
S7 C++ allocations=1048576 efx_allocations=0
S7 Python S7.json: agents=4 chores=10 efx_allocations=0
S8 C++ allocations=1048576 efx_allocations=0
S8 Python S8.json: agents=4 chores=10 efx_allocations=0
CONTROLS PASS: known-good input accepted; zero-cost input rejected
S7 S8 INDEPENDENT EXHAUSTIVE RECHECK PASS
```

Provenance: root ran the supplied public C1 calibration, which generated a counterexample with kinds 3,1,3,3. Its [log](artifacts/root/cal-c1.log) includes the solver-produced rows. The [refinement program](artifacts/root/refine.py) generated these JSON instances, splitting base kinds and doubling costs, and the independent enumeration above decides the resulting positive instances directly. The refutations do not depend on trusting the CEGAR solver or its completeness.

C1 also passed its two independent controls and all ten one-chore deletions had EFX allocations. The toolkit comment attributing those nine-chore deletion controls to the eight-chore KMS bound is numerically inapplicable; their actual positive enumeration results are the control evidence.

The [generation recheck](artifacts/root/recheck-generation.py) reconstructs the refinement program's original working paths inside a temporary directory, using the delivered C1 log, and verifies that both generated JSON files match the delivered instances byte for byte. [Executed output](artifacts/root/generation.log):

```text
S7 INSTANCE REGENERATION BYTE MATCH
S8 INSTANCE REGENERATION BYTE MATCH
REFUTATION GENERATION RECHECK PASS
```
