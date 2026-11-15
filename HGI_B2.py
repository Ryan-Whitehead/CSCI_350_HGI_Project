from itertools import product

from player import Player


def feedback(code, guess):
    # Get feedback so we can rule out possibilities
    exact = sum(c == g for c, g in zip(code, guess))
    common = sum(min(code.count(c), guess.count(c)) for c in set(guess))
    return exact, common - exact


class HGI_B2(Player):
    """
    Baseline 2: Exhaustively enumerate all possibilities. 
    Guess each possibility in lexicographic order unless it was ruled out 
    by some previous response.
    """

    def __init__(self):
        self.player_name = "HGI_B2"
        self.codes = iter(())
        self.history = []
        self.last_guess = None

    def make_guess(self, board_length, colors, scsa_name, last_response):
        exact, other, guess_number = last_response

        if guess_number == 0:
            # If new round then restart the enumeration and forget old responses.
            self.codes = product(colors, repeat=board_length)
            self.history = []
        else:
            self.history.append((self.last_guess, (exact, other)))

        for candidate in self.codes:
            code = ''.join(candidate)
            if self._consistent(code):
                self.last_guess = code
                return code

        # Enumerationed through all possibilities
        self.last_guess = colors[0] * board_length
        return self.last_guess

    def _consistent(self, code):
        for guess, response in self.history:
            if feedback(code, guess) != response:
                return False
        return True