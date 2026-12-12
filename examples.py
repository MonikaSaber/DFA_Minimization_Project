"""Example DFAs used by main.py and the tests."""
from dfa_minimizer import DFA


def build_example_dfa():
    """Small textbook-style DFA: q1 and q2 are equivalent."""
    return DFA(
        states={"q0", "q1", "q2", "q3"},
        alphabet={"0", "1"},
        transitions={
            "q0": {"0": "q1", "1": "q2"},
            "q1": {"0": "q3", "1": "q1"},
            "q2": {"0": "q3", "1": "q2"},
            "q3": {"0": "q3", "1": "q3"},
        },
        start_state="q0",
        final_states={"q3"},
    )


# Table 1 of the paper: DFA for the regular expressions (ab.*cd, ef.*gh).
# Columns are the symbols a..h; accepted states are 11, 13, 18, 19.
_PAPER_ROWS = """
0  1 0 0 0 2 0 0 0
1  1 3 0 0 2 0 0 0
2  1 0 0 0 2 4 0 0
3  5 3 6 3 7 3 3 3
4  8 4 4 4 9 4 10 4
5  5 3 6 3 7 3 3 3
6  5 3 6 11 7 3 3 3
7  5 3 6 3 7 12 3 3
8  8 12 4 4 9 4 10 4
9  8 4 4 4 9 4 10 4
10 8 4 4 4 9 4 10 13
11 5 3 6 3 7 3 3 3
12 14 12 15 12 16 12 17 12
13 8 4 4 4 9 4 10 4
14 14 12 15 12 16 12 17 12
15 14 12 15 18 16 12 17 12
16 14 12 15 12 16 12 17 12
17 14 12 15 12 16 12 17 19
18 14 12 15 12 16 12 17 12
19 14 12 15 12 16 12 17 12
"""


def build_paper_dfa():
    symbols = "abcdefgh"
    table = {}
    for line in _PAPER_ROWS.strip().splitlines():
        values = list(map(int, line.split()))
        table[values[0]] = {symbols[i]: values[i + 1] for i in range(8)}
    return DFA(set(table), set(symbols), table, 0, {11, 13, 18, 19})
