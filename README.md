# DFA Minimization Based on Backward Depth Information

CS311 individual final project (Python implementation).

## Research paper
Liu, D., Huang, Z., Zhang, Y., Guo, X., & Su, S. (2016).
*Efficient Deterministic Finite Automata Minimization Based on Backward Depth Information*.
PLOS ONE, 11(11): e0165864.
DOI: https://doi.org/10.1371/journal.pone.0165864
Link: https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0165864

## What the project does
Given a DFA, it returns the equivalent DFA with the fewest states, in two phases (as in the paper):

1. **Coarse partition** - a BFS on the reversed DFA computes the *backward depth* of each
   state (length of the shortest word leading to an accepted state). States with different
   (is_accepted, backward depth) are distinguishable, so they are placed in different blocks.
2. **Hash-table refinement** - inside each block, states are grouped by the tuple of blocks
   their transitions lead to. States with different tuples are distinguishable. Repeated until
   no block splits.

Before that, unreachable states are removed. The result is verified by a BFS over the product
automaton (language equivalence) and, in the tests, against a plain Moore implementation.

## Files
| File | Purpose |
|---|---|
| `dfa_minimizer.py` | DFA class, backward depth, coarse partition, refinement, minimization, equivalence check, Moore reference |
| `examples.py` | Example DFAs (small DFA + the paper's Table 1) |
| `main.py` | Demonstration with sample inputs/outputs |
| `test_cases.py` | 11 automated tests (unit, paper example, 1000 random DFAs) |
| `benchmark.py` | Optional timing vs Moore on random DFAs |
| `samples/` | Saved outputs of `main.py` and `benchmark.py` |
| `requirements.txt` | No external packages |

## How to run
Python 3.9+ (standard library only).

```bash
python main.py                 # demo with sample outputs
python -m unittest -v          # all tests
python benchmark.py            # optional timing
```

## Sample input / output
Input (small DFA, start q0, accepted q3):

| State | 0 | 1 |
|---|---|---|
| q0 | q1 | q2 |
| q1 | q3 | q1 |
| q2 | q3 | q2 |
| q3 | q3 | q3 |

Output: groups `[q0]`, `[q1, q2]`, `[q3]` -> 4 states become 3, language equivalence `True`.

Paper example (regex `ab.*cd, ef.*gh`, Table 1): 20 states -> 15 states, merged groups
`[3,5]`, `[4,9]`, `[12,14,16]`, `[18,19]`. Full output: `samples/sample_output.txt`.

## Test cases
- states merged correctly; unreachable states removed; partial DFA; already-minimal DFA
- DFA with no accepted state; single-state DFA
- the paper's 20-state example (checked merges, word acceptance, and size 15 against Moore)
- 500 random complete DFAs and 500 random partial DFAs: language-equivalent and same size as Moore
- minimizing an already minimized DFA changes nothing

## Differences from the paper (simplifications)
1. **Backward depth to the nearest accepted state.** The paper computes backward depth to *each*
   accepted state separately and adds the last symbol of the shortest path (Proposition 2).
   Two equivalent states can reach *different* (but equivalent) accepted states at different
   distances, so that rule can wrongly separate equivalent states. On the paper's own Table 1
   it leaves 18 and 19 unmerged (16 states, not 15), and on 3000 random DFAs about 10% of the
   results were not minimal (I compared against Moore). This implementation uses a single
   multi-source BFS from all accepted states, which is always sound.
2. **Python dict instead of an XOR hash table.** Signatures are tuples used as dict keys.
   Python compares full keys, so a hash collision can never merge different signatures and no
   separate collision check is needed.
3. **Missing transitions are treated as a dead state** (partial DFAs are supported). A missing
   transition is not merged with an explicit transition to a non-accepting trap state.
4. Refinement recomputes signatures for all blocks each round (simple, not the optimal complexity
   claimed in the paper).

## Results note
The paper's experiments are C++ and compare against Hopcroft. They are not reproduced here.
`benchmark.py` measures this Python code on random DFAs against plain Moore; on those inputs
Moore was faster (see `samples/benchmark_output.txt`). Random DFAs are not the paper's
regex workload (Becchi), so this says nothing about the paper's claims.

## Limitations
Not the authors' code; educational adaptation of the central method. No comparison with Hopcroft.
