import random
import unittest
from dfa_minimizer import DFA, minimize_dfa, equivalent_dfas, moore_minimal_size
from examples import build_example_dfa, build_paper_dfa


def random_dfa(rng, partial):
    n = rng.randint(1, 12)
    alphabet = "abc"[:rng.randint(1, 3)]
    transitions = {}
    for s in range(n):
        transitions[s] = {}
        for a in alphabet:
            if not partial or rng.random() < 0.8:
                transitions[s][a] = rng.randrange(n)
    finals = {s for s in range(n) if rng.random() < 0.4}
    return DFA(range(n), alphabet, transitions, 0, finals)


class MinimizationTests(unittest.TestCase):
    def test_equivalent_states_are_merged(self):
        dfa = build_example_dfa()
        mini, _, _ = minimize_dfa(dfa)
        self.assertEqual(len(mini.states), 3)
        self.assertTrue(equivalent_dfas(dfa, mini)[0])

    def test_unreachable_state_removed(self):
        dfa = DFA({"A", "B", "C"}, {"0"},
                  {"A": {"0": "B"}, "B": {"0": "B"}, "C": {"0": "C"}}, "A", {"B"})
        mini, _, _ = minimize_dfa(dfa)
        self.assertEqual(len(mini.states), 2)
        self.assertTrue(equivalent_dfas(dfa, mini)[0])

    def test_partial_dfa(self):
        dfa = DFA({"A", "B"}, {"0", "1"}, {"A": {"0": "B"}, "B": {}}, "A", {"B"})
        mini, _, _ = minimize_dfa(dfa)
        self.assertTrue(equivalent_dfas(dfa, mini)[0])

    def test_already_minimal(self):
        dfa = DFA({"A", "B"}, {"0"}, {"A": {"0": "B"}, "B": {"0": "B"}}, "A", {"B"})
        mini, _, _ = minimize_dfa(dfa)
        self.assertEqual(len(mini.states), 2)
        self.assertTrue(equivalent_dfas(dfa, mini)[0])

    def test_no_final_states(self):
        dfa = DFA({"A", "B"}, {"0"}, {"A": {"0": "B"}, "B": {"0": "A"}}, "A", set())
        mini, _, _ = minimize_dfa(dfa)
        self.assertEqual(len(mini.states), 1)

    def test_single_state(self):
        dfa = DFA({"A"}, {"0"}, {"A": {"0": "A"}}, "A", {"A"})
        mini, _, _ = minimize_dfa(dfa)
        self.assertEqual(len(mini.states), 1)
        self.assertTrue(mini.accepts("000"))

    def test_paper_example_table1(self):
        dfa = build_paper_dfa()
        mini, blocks, _ = minimize_dfa(dfa)
        merged = sorted(sorted(b) for b in blocks if len(b) > 1)
        self.assertEqual(merged, [[3, 5], [4, 9], [12, 14, 16], [18, 19]])
        self.assertEqual(len(dfa.states), 20)
        self.assertEqual(len(mini.states), 15)
        self.assertEqual(moore_minimal_size(dfa), 15)
        self.assertTrue(equivalent_dfas(dfa, mini)[0])

    def test_paper_example_words(self):
        dfa = build_paper_dfa()
        mini, _, _ = minimize_dfa(dfa)
        for word, expected in [("abcd", True), ("efgh", True), ("abecd", True), ("gabcd", True),
                               ("abc", False), ("efg", False), ("", False)]:
            self.assertEqual(dfa.accepts(word), expected)
            self.assertEqual(mini.accepts(word), expected)

    def test_random_complete_dfas_are_minimal(self):
        rng = random.Random(2026)
        for _ in range(500):
            dfa = random_dfa(rng, partial=False)
            mini, _, _ = minimize_dfa(dfa)
            self.assertTrue(equivalent_dfas(dfa, mini)[0])
            self.assertEqual(len(mini.states), moore_minimal_size(dfa))

    def test_random_partial_dfas(self):
        rng = random.Random(7)
        for _ in range(500):
            dfa = random_dfa(rng, partial=True)
            mini, _, _ = minimize_dfa(dfa)
            self.assertTrue(equivalent_dfas(dfa, mini)[0])
            self.assertEqual(len(mini.states), moore_minimal_size(dfa))

    def test_minimizing_twice_changes_nothing(self):
        mini, _, _ = minimize_dfa(build_paper_dfa())
        again, _, _ = minimize_dfa(mini)
        self.assertEqual(len(mini.states), len(again.states))


if __name__ == "__main__":
    unittest.main(verbosity=2)
