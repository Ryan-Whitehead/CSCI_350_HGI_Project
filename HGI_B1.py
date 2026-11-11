from itertools import product

from player import Player


class HGI_B1(Player):
    """Baseline 1: guess every possible code in lexicographic order and
    ignore the engine's responses."""

    def __init__(self):
        self.player_name = "HGI_B1"
        self.codes = iter(())

    def make_guess(self, board_length, colors, scsa_name, last_response):
        guess_number = last_response[2]

        if guess_number == 0:
            # New round: start again from the first code (AAAA...).
            self.codes = product(colors, repeat=board_length)

        next_code = next(self.codes, None)
        if next_code is None:
            return colors[0] * board_length   # list exhausted: stay legal
        return ''.join(next_code)