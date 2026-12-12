"""Optional: timing of this Python implementation vs plain Moore on random DFAs.
These are NOT the paper's C++ numbers; report only what you measure here."""
import random
import time
from dfa_minimizer import DFA, minimize_dfa, moore_minimal_size


def random_complete(n, k, rng):
    alphabet = "abcdefgh"[:k]
    tr = {s: {a: rng.randrange(n) for a in alphabet} for s in range(n)}
    finals = {s for s in range(n) if rng.random() < 0.1} or {0}
    return DFA(range(n), alphabet, tr, 0, finals)


if __name__ == "__main__":
    rng = random.Random(1)
    print(f"{'states':>8} {'backward-depth (s)':>20} {'Moore (s)':>12} {'result':>8}")
    for n in (200, 1000, 3000):
        dfa = random_complete(n, 4, rng)
        t = time.perf_counter(); mini, _, _ = minimize_dfa(dfa); a = time.perf_counter() - t
        t = time.perf_counter(); size = moore_minimal_size(dfa); b = time.perf_counter() - t
        assert len(mini.states) == size
        print(f"{n:>8} {a:>20.4f} {b:>12.4f} {size:>8}")
