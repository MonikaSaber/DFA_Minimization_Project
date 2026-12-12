from dfa_minimizer import minimize_dfa, equivalent_dfas
from examples import build_example_dfa, build_paper_dfa


def run(title, original, show_details=True):
    print("=" * 60)
    print(title)
    print("=" * 60)
    minimized, blocks, mapping = minimize_dfa(original)
    if show_details:
        original.describe("ORIGINAL DFA")
    print("\nFinal partition (groups of equivalent states):")
    for i, block in enumerate(blocks, 1):
        print(f"  Group {i}: {sorted(block, key=str)}")
    if show_details:
        minimized.describe("MINIMIZED DFA")
    print("\nStates before:", len(original.states))
    print("States after:", len(minimized.states))
    same, witness = equivalent_dfas(original, minimized)
    print("Language equivalence:", same)
    if not same:
        print("Counterexample:", witness)
    return original, minimized


def main():
    original, minimized = run("EXAMPLE 1: small DFA", build_example_dfa())
    print("\nSample tests (word: original / minimized):")
    for word in ["", "0", "1", "00", "01", "10", "11", "1010"]:
        print(f"  {word!r}: {original.accepts(word)} / {minimized.accepts(word)}")

    print()
    original, minimized = run("EXAMPLE 2: paper's Table 1, regex (ab.*cd, ef.*gh)",
                              build_paper_dfa(), show_details=False)
    print("\nSample tests (word: original / minimized):")
    for word in ["abcd", "efgh", "abecd", "efggh", "abcdefgh", "ab", "efg", "gabcd"]:
        print(f"  {word!r}: {original.accepts(word)} / {minimized.accepts(word)}")
    print("\nNote: the paper reports 16 states for this example, but states 18 and 19"
          "\nhave identical rows and are both accepted, so they are equivalent too."
          "\nThe true minimum is 15 (checked against plain Moore refinement).")


if __name__ == "__main__":
    main()
