#!/usr/bin/env python3
"""Aho-Corasick automaton — multi-pattern string matching in O(n + m + z).

One file. Zero deps. Does one thing well.

Build a trie of patterns with failure links, then scan text once to find all matches.
Used in antivirus scanners, network intrusion detection, grep -F.
"""
from collections import deque
import sys

class AhoCorasick:
    def __init__(self):
        self.goto = [{}]
        self.fail = [0]
        self.output = [[]]
        self.patterns = []

    def add(self, pattern, idx=None):
        if idx is None:
            idx = len(self.patterns)
        self.patterns.append(pattern)
        cur = 0
        for c in pattern:
            if c not in self.goto[cur]:
                self.goto[cur][c] = len(self.goto)
                self.goto.append({})
                self.fail.append(0)
                self.output.append([])
            cur = self.goto[cur][c]
        self.output[cur].append(idx)

    def build(self):
        q = deque()
        for c, s in self.goto[0].items():
            q.append(s)
        while q:
            r = q.popleft()
            for c, s in self.goto[r].items():
                q.append(s)
                state = self.fail[r]
                while state and c not in self.goto[state]:
                    state = self.fail[state]
                self.fail[s] = self.goto[state].get(c, 0)
                if self.fail[s] == s:
                    self.fail[s] = 0
                self.output[s] = self.output[s] + self.output[self.fail[s]]

    def search(self, text):
        """Yield (position, pattern_index) for each match."""
        state = 0
        for i, c in enumerate(text):
            while state and c not in self.goto[state]:
                state = self.fail[state]
            state = self.goto[state].get(c, 0)
            for pidx in self.output[state]:
                yield (i - len(self.patterns[pidx]) + 1, pidx)

def main():
    patterns = ["he", "she", "his", "hers"]
    ac = AhoCorasick()
    for p in patterns:
        ac.add(p)
    ac.build()
    text = "ahishers"
    print(f"Text: '{text}'")
    print(f"Patterns: {patterns}")
    print("Matches:")
    for pos, pidx in ac.search(text):
        print(f"  '{patterns[pidx]}' at position {pos}")
    # Stress
    import time
    big = "a" * 100000
    ac2 = AhoCorasick()
    for i in range(100):
        ac2.add("a" * (i + 1))
    ac2.build()
    t0 = time.perf_counter()
    matches = sum(1 for _ in ac2.search(big))
    dt = time.perf_counter() - t0
    print(f"\n100 patterns on 100K text: {matches} matches in {dt*1000:.1f}ms")

if __name__ == "__main__":
    main()
