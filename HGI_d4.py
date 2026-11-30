import random
import time
from collections import Counter
from itertools import product, permutations, combinations
from math import comb, perm, factorial

from player import Player

MAX_FULL_LIST = 300_000
ROUND_BUDGET = 4.5 
RESTART_SLICE = 0.30
MAX_BAD_RESTARTS = 5
GIVE_UP_AFTER_FRAC = 0.6


def feedback(guess, secret):
    """Reply the engine would give if `secret` were the answer to `guess`."""
    exact = 0
    for g, s in zip(guess, secret):
        if g == s:
            exact += 1
    overlap = sum((Counter(guess) & Counter(secret)).values())
    return exact, overlap - exact

"""
Builds for agenrs who's generator exist within the scsa.py. Each returns either:
1. Exact list of codes that agent could produce
2. None if it doesn't apply here or the list would be too big to build against the limit set by MAX_FULL_LIST"""

def all_codes(board_length, colors):
    """Every possible code: one color choice per position."""
    return [''.join(t) for t in product(colors, repeat=board_length)]


def filter_candidates(candidates, guess, response):
    """Keep only codes that would have produced the reply we actually got."""
    return [c for c in candidates if feedback(guess, c) == response]

def alternating_codes(board_length, colors):
    if len(colors) < 2:
        return None
    return [
        ''.join(x if i % 2 == 0 else y for i in range(board_length))
        for x in colors for y in colors if x != y
    ]


def ab_color_codes(board_length, colors):
    if board_length < 2 or "A" not in colors or "B" not in colors:
        return None
    if 2 ** board_length > MAX_FULL_LIST:
        return None
    codes = (''.join(t) for t in product("AB", repeat=board_length))
    return [code for code in codes if "A" in code and "B" in code]


def two_color_codes(board_length, colors):
    if board_length < 2 or len(colors) < 2:
        return None
    if comb(len(colors), 2) * (2 ** board_length - 2) > MAX_FULL_LIST:
        return None
    codes = []
    for x, y in combinations(colors, 2):
        for t in product((x, y), repeat=board_length):
            code = ''.join(t)
            if x in code and y in code:
                codes.append(code)
    return codes


def only_once_codes(board_length, colors):
    c = len(colors)
    if c >= board_length:
        if perm(c, board_length) > MAX_FULL_LIST:
            return None
        return [''.join(t) for t in permutations(colors, board_length)]
    extra = board_length - c
    if factorial(c) * c ** extra > MAX_FULL_LIST:
        return None
    return [
        ''.join(head) + ''.join(tail)
        for head in permutations(colors)
        for tail in product(colors, repeat=extra)
    ]


AGENT_CODES = {
    "TwoColorAlternating": alternating_codes,
    "ABColor": ab_color_codes,
    "TwoColor": two_color_codes,
    "OnlyOnce": only_once_codes,
}

def known_agent(scsa_name):
    """Search for builder by name, tolerant of stray case or whitespace"""
    key = (scsa_name or "").strip().lower()
    for name, fn in AGENT_CODES.items():
        if key == name.lower():
            return fn
    return None

"""Local search scores a code by how badly it disagrees with every past (guess, response) pair, then
searches for a code wih score o (fully consistent) by repeatedly improving a random starting guess one peg at a time. 
Cost is measured by how many clues exists which could work at any size"""

def violation(code, history):
    """Total disagreement between `code` and every past response.
    0 = `code` is consistent with everything seen so far.
    """
    total = 0
    for guess, response in history:
        predicted = feedback(guess, code)
        total += abs(predicted[0] - response[0]) + abs(predicted[1] - response[1])
    return total


def hill_climb(code, colors, history, deadline):
    """From a starting code (list of letters), repeatedly change one peg
    at a time whenever that lowers the violation score. Stops when no
    single-peg change helps, or time runs out."""
    v = violation(''.join(code), history)
    improved = True
    while v > 0 and improved and time.time() < deadline:
        improved = False
        for i in range(len(code)):
            original = code[i]
            for color in colors:
                if color == original:
                    continue
                code[i] = color
                new_v = violation(''.join(code), history)
                if new_v < v:
                    v = new_v
                    improved = True
                    original = color   # keep this change
                    break
                code[i] = original     # undo, try the next color
            if v == 0:
                break
    return ''.join(code), v


def search_for_consistent_code(board_length, colors, history, tried, deadline):
    """Try random starting codes, hill-climbing each, until a fully
    consistent and not-yet-tried code is found or time runs out. Always
    returns something legal."""
    best_code, best_v = None, None

    while time.time() < deadline:
        attempt_deadline = min(deadline, time.time() + RESTART_SLICE)
        start = [random.choice(colors) for _ in range(board_length)]
        code, v = hill_climb(start, colors, history, attempt_deadline)
 
        if v == 0 and code not in tried:
            return code, 0
        if best_v is None or v < best_v:
            best_code, best_v = code, v
 
    if best_code is not None and best_code not in tried:
        return best_code, best_v
    return ''.join(random.choice(colors) for _ in range(board_length)), best_v


class HGI_d4(Player):

    def __init__(self):
        self.player_name = "HGI_d4"
        self._reset_round()

    def _reset_round(self):
        # Wipe the notepad: every round has a different secret.
        self.mode = None # "list" aka exact candidates or "search"
        self.candidates = []
        self.history = []
        self.tried = set()
        self.last_guess = None
        self.round_start = time.time()
        self.best_violation_seen = None
        self.stalled_restarts = 0
        self.give_up = False

    def make_guess(self, board_length, colors, scsa_name, last_response):
        exact, other, guess_number = last_response

        if guess_number == 0:
            self._reset_round()
            fn = known_agent(scsa_name)
            built = fn(board_length, colors) if fn else None
            if built is None and len(colors) ** board_length <= MAX_FULL_LIST:
                built = all_codes(board_length, colors)
            if built is not None:
                self.mode, self.candidates = "list", built
            else:
                self.mode = "search"
        else:
            self.history.append((self.last_guess, (exact, other)))
            if self.mode == "list":
                self.candidates = filter_candidates(
                    self.candidates, self.last_guess, (exact, other)
                )

        deadline = self.round_start + ROUND_BUDGET
        guess = None

        if self.mode == "list":
            guess = self.candidates[0] if self.candidates else None
            if guess is None:
                # Known list ran out, switch to search using everything learned so far.
                self.mode = "search"

        if self.mode == "search" and not self.give_up:
            time_left = deadline - time.time()
            if time_left > 0.05:
                slice_deadline = time.time() + min(RESTART_SLICE, time_left / 6.0)
                guess, v = search_for_consistent_code(
                    board_length, colors, self.history, self.tried, slice_deadline
                )
                elapsed_frac = (time.time() - self.round_start) / ROUND_BUDGET
                if self.best_violation_seen is None or v < self.best_violation_seen:
                    self.best_violation_seen = v
                    self.stalled_restarts = 0
                else:
                    self.stalled_restarts += 1
                if elapsed_frac >= GIVE_UP_AFTER_FRAC and self.stalled_restarts >= MAX_BAD_RESTARTS:
                    self.give_up = True
            else:
                guess = colors[0] * board_length
        elif self.mode == "search" and self.give_up:
            guess = colors[0] * board_length
 
        self.tried.add(guess)
        self.last_guess = guess
        return guess