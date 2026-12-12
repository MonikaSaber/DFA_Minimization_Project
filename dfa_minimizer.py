"""
DFA minimization based on backward depth information.

Python adaptation of: Liu et al. (2016), "Efficient Deterministic Finite Automata
Minimization Based on Backward Depth Information", PLOS ONE 11(11): e0165864.
DOI: 10.1371/journal.pone.0165864

Two phases, as in the paper:
  Phase 1 (coarse partition): build backward depth information with a BFS on the
          reversed DFA, then group states with equal information.
  Phase 2 (refinement): split blocks using hash tables keyed by the blocks that
          each state's transitions lead to, until no block splits.

Simplification (see README, "Differences from the paper"): the backward depth is
measured to the NEAREST accepted state (one multi-source BFS), not to each accepted
state separately, and the "last symbol" is not part of the key. This keeps the
coarse partition sound, so the result is truly minimal.
"""
from collections import deque


class DFA:
    """A (possibly partial) DFA. A missing transition means 'reject / dead'."""

    def __init__(self, states, alphabet, transitions, start_state, final_states):
        self.states = set(states)
        self.alphabet = tuple(sorted(set(alphabet)))
        self.transitions = {s: dict(transitions.get(s, {})) for s in self.states}
        self.start_state = start_state
        self.final_states = set(final_states)
        if start_state not in self.states or not self.final_states <= self.states:
            raise ValueError("Invalid start or final states.")
        for s in self.states:
            for a, t in self.transitions[s].items():
                if a not in self.alphabet or t not in self.states:
                    raise ValueError("Invalid transition.")

    def accepts(self, word):
        """Run the DFA on `word`; True if it ends in a final state."""
        s = self.start_state
        for a in word:
            if a not in self.alphabet:
                return False
            s = self.transitions.get(s, {}).get(a)
            if s is None:
                return False
        return s in self.final_states

    def reachable_states(self):
        """States reachable from the start state (BFS)."""
        seen, queue = {self.start_state}, deque([self.start_state])
        while queue:
            s = queue.popleft()
            for a in self.alphabet:
                t = self.transitions.get(s, {}).get(a)
                if t is not None and t not in seen:
                    seen.add(t)
                    queue.append(t)
        return seen

    def describe(self, title):
        print("\n" + title)
        print("States:", sorted(self.states, key=str))
        print("Alphabet:", list(self.alphabet))
        print("Start:", self.start_state, "| Final:", sorted(self.final_states, key=str))
        for s in sorted(self.states, key=str):
            for a in self.alphabet:
                print(f"  {s} --{a}--> {self.transitions.get(s, {}).get(a, 'DEAD')}")


# ---------------------------------------------------------------- Phase 1
def backward_depth_information(dfa):
    """
    Backward depth of every state = length of the shortest word that leads from
    the state to ANY accepted state (None if no accepted state is reachable).

    Steps: (1) build the reversed transition lists, (2) run one BFS on the reversed
    DFA starting from all accepted states at depth 0.
    """
    reverse = {s: [] for s in dfa.states}          # target -> list of sources
    for source in dfa.states:
        for target in dfa.transitions.get(source, {}).values():
            reverse[target].append(source)

    depth = {s: None for s in dfa.states}
    queue = deque()
    for f in sorted(dfa.final_states, key=str):    # deterministic order
        depth[f] = 0
        queue.append(f)
    while queue:
        current = queue.popleft()
        for predecessor in reverse[current]:
            if depth[predecessor] is None:
                depth[predecessor] = depth[current] + 1
                queue.append(predecessor)
    return depth


def initial_partition(dfa):
    """
    Coarse partition: states with different (is_final, backward depth) are
    distinguishable (a shortest accepted word of different length separates them),
    so they go to different blocks. A dict is used as the hash table.
    """
    depth = backward_depth_information(dfa)
    groups = {}
    for s in dfa.states:
        key = (s in dfa.final_states, depth[s])
        groups.setdefault(key, set()).add(s)
    return list(groups.values())


# ---------------------------------------------------------------- Phase 2
def refine_partition(dfa, partition):
    """
    Hash-table refinement. For each block, the signature of a state is the tuple of
    block indices reached by each symbol. States with different signatures are
    distinguishable (Proposition 1). Repeat until no block splits.

    Python dicts hash the key but compare full keys for equality, so two different
    signatures are never merged because of a hash collision (no extra collision
    inspection is needed, unlike the XOR hash table of the paper).
    """
    while True:
        block_of = {s: i for i, block in enumerate(partition) for s in block}
        refined, split = [], False
        for block in partition:
            buckets = {}
            for s in block:
                destinations = tuple(
                    None if dfa.transitions.get(s, {}).get(a) is None
                    else block_of[dfa.transitions[s][a]]
                    for a in dfa.alphabet
                )
                signature = (s in dfa.final_states, destinations)
                buckets.setdefault(signature, set()).add(s)
            refined.extend(buckets.values())
            split |= len(buckets) > 1
        partition = refined
        if not split:
            return partition


def minimize_dfa(dfa):
    """Return (minimal DFA, final blocks, mapping old state -> new state name)."""
    # 1) drop unreachable states
    reachable = dfa.reachable_states()
    transitions = {
        s: {a: t for a, t in dfa.transitions.get(s, {}).items() if t in reachable}
        for s in reachable
    }
    work = DFA(reachable, dfa.alphabet, transitions, dfa.start_state,
               dfa.final_states & reachable)

    # 2) phase 1 + phase 2
    blocks = refine_partition(work, initial_partition(work))
    blocks.sort(key=lambda b: min(map(str, b)))

    # 3) build the minimized DFA (one state per block)
    state_map, names = {}, {}
    for i, block in enumerate(blocks):
        names[i] = f"M{i}"
        for s in block:
            state_map[s] = names[i]

    new_transitions, new_finals = {}, set()
    for i, block in enumerate(blocks):
        representative = next(iter(block))
        name = names[i]
        new_transitions[name] = {}
        if representative in work.final_states:
            new_finals.add(name)
        for a in work.alphabet:
            target = work.transitions.get(representative, {}).get(a)
            if target is not None:
                new_transitions[name][a] = state_map[target]

    result = DFA(set(names.values()), work.alphabet, new_transitions,
                 state_map[work.start_state], new_finals)
    return result, blocks, state_map


# ---------------------------------------------------------------- Verification
def equivalent_dfas(dfa1, dfa2):
    """BFS over pairs of states. Returns (True, None) or (False, counterexample)."""
    if set(dfa1.alphabet) != set(dfa2.alphabet):
        raise ValueError("The alphabets must match.")
    dead1, dead2 = object(), object()

    def step(dfa, state, symbol, dead):
        return dead if state is dead else dfa.transitions.get(state, {}).get(symbol, dead)

    def final(dfa, state, dead):
        return state is not dead and state in dfa.final_states

    start = (dfa1.start_state, dfa2.start_state)
    queue, seen = deque([(start, "")]), {start}
    while queue:
        (s1, s2), word = queue.popleft()
        if final(dfa1, s1, dead1) != final(dfa2, s2, dead2):
            return False, word
        for a in dfa1.alphabet:
            pair = (step(dfa1, s1, a, dead1), step(dfa2, s2, a, dead2))
            if pair not in seen:
                seen.add(pair)
                queue.append((pair, word + a))
    return True, None


def moore_minimal_size(dfa):
    """
    Reference implementation (plain Moore partition refinement, no backward depth).
    Used only to CHECK that minimize_dfa really returns the minimal number of states.
    """
    reach = dfa.reachable_states()
    part = {s: (s in dfa.final_states) for s in reach}
    count = len(set(part.values()))
    while True:
        sig = {s: (part[s], tuple(part.get(dfa.transitions.get(s, {}).get(a)) if
                                  dfa.transitions.get(s, {}).get(a) is not None else None
                                  for a in dfa.alphabet)) for s in reach}
        ids = {}
        part = {s: ids.setdefault(sig[s], len(ids)) for s in reach}
        if len(ids) == count:
            return count
        count = len(ids)
