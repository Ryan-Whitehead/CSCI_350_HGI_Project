from collections import Counter
from itertools import product, permutations, combinations
from math import comb, perm, factorial
import time

from player import Player

MAX_FULL_LIST = 300_000
TIME_BUDGET = 3.0


def feedback(guess, secret):
    """Reply the engine would give if `secret` were the answer to `guess`."""
    exact = 0
    for g, s in zip(guess, secret):
        if g == s:
            exact += 1
    overlap = sum((Counter(guess) & Counter(secret)).values())
    return exact, overlap - exact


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


def initial_candidates(board_length, colors, scsa_name):
    builder = AGENT_CODES.get(scsa_name)
    if builder is not None:
        codes = builder(board_length, colors)
        if codes is not None:
            return codes
    if len(colors) ** board_length <= MAX_FULL_LIST:
        return all_codes(board_length, colors)
    return []


class HGI_d3(Player):

    def __init__(self):
        self.player_name = "HGI_d3"
        self._reset_round()

    def _reset_round(self):
        # Wipe the notepad: every round has a different secret.
        self.history = []
        self.last_guess = None
        self.candidates = []
        self.round_start = time.time()

    def make_guess(self, board_length, colors, scsa_name, last_response):
        exact, other, guess_number = last_response

        if guess_number == 0:
            # New round: build the suspect list, unless the game is too big.
            self._reset_round()
            self.candidates = initial_candidates(board_length, colors, scsa_name)
        else:
            # Record the reply, then cross off suspects that contradict it.
            self.history.append((self.last_guess, exact, other))
            if time.time() - self.round_start < TIME_BUDGET:
                self.candidates = filter_candidates(
                    self.candidates, self.last_guess, (exact, other)
                )
            else:
                # Out of time budget: stop filtering, fall back to a legal guess.
                self.candidates = []

        if self.candidates:
            guess = self.candidates[0]   
        else:
            guess = colors[0] * board_length   

        self.last_guess = guess
        return guess