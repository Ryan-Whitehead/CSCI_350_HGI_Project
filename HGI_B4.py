from player import Player


class HGI_B4(Player):
    """
    Baseline 4: the heuristic from T. Mahadeva Rao, "An Algorithm to Play the
    Game of Mastermind"

    It works by keeping a knowledge base (inferences)
    Using that knowledge base it makes its next guess

    Once it knows a color is correct, it will lock that index
    and only change the others.
    """

    def __init__(self):
        self.player_name = "HGI_B4"
        self._reset_round()

    def _reset_round(self):
        self.inferences = []
        self.next_color = 0
        self.last = None

    def make_guess(self, board_length, colors, scsa_name, last_response):
        exact, other, guess_number = last_response

        if guess_number == 0:
            self._reset_round()
        elif self.last is not None:
            self._update(board_length, exact, other)

        return self._get_next(board_length, colors)

    # ---- helpers over the Inferences list ----

    def _tied(self):
        # Map position to color for every entry whose position is known.
        return {
            positions[0]: color 
            for color, positions in self.inferences 
            if len(positions) == 1
        }
    
    def _untied(self):
        return [
            (color, positions) 
            for color, positions in self.inferences 
            if len(positions) > 1
        ]
    def _tie(self, entry, position):
        # Fix entry at position and remove it from all other entries
        entry[1][:] = [position]
        for other in self.inferences:
            if other is not entry and len(other[1]) > 1 and position in other[1]:
                other[1].remove(position)

    def _cleanup(self):
        """Propagate: a tied position is unavailable to every other entry."""
        changed = True
        while changed:
            changed = False
            for entry in self.inferences:
                if len(entry[1]) != 1:
                    continue
                position = entry[1][0]
                for other in self.inferences:
                    if (other is not entry and len(other[1]) > 1
                            and position in other[1]):
                        other[1].remove(position)
                        changed = True

    # Get the next guess

    def _get_next(self, n, colors):
        tied = self._tied()
        untied = self._untied()
        fixing = untied[0] if untied else None
        spot = fixing[1][0] if fixing else None
        new_color = len(self.inferences) < n

        if new_color:
            filler = colors[min(self.next_color, len(colors) - 1)]
        else:
            # if every occurrence is known use the second untied color.
            others = [e for e in untied if fixing and e[0] != fixing[0]]
            if others:
                filler = others[0][0]
            elif fixing:
                # all untied entries share one color so fill free positions with it
                filler = fixing[0]
                fixing = None
                spot = None
            else:
                filler = colors[0]

        guess = []
        for i in range(n):
            if i in tied:
                guess.append(tied[i])
            elif fixing is not None and i == spot:
                guess.append(fixing[0])
            else:
                guess.append(filler)

        self.last = {
            "spot": spot,
            "filler": filler,
            "new": new_color,
            "numfix": len(tied),
            "fixing": fixing is not None,
        }
        return ''.join(guess)

    # Update the algorithm

    def _update(self, n, exact, other):
        info = self.last
        spot, filler = info["spot"], info["filler"]
        cows = other

        # entry being fixed 
        untied = self._untied()
        fixing = untied[0] if untied else None

        # everything matched beyond the tied colors and the being fixed color.
        gain = exact + other - info["numfix"] - (1 if info["fixing"] else 0)
        if info["new"] and gain > 0:
            free = [i for i in range(n) if i not in self._tied()]
            for _ in range(gain):
                self.inferences.append([filler, list(free)])

        if info["fixing"] and fixing is not None:
            if cows == 0:
                self._tie(fixing, spot)
            elif cows == 1:

                for color, positions in self.inferences:
                    if color in (fixing[0], filler) and len(positions) > 1 and spot in positions:
                        positions.remove(spot)
            elif cows == 2:
                target = next(
                    (
                        (color, positions)
                        for color, positions in self.inferences
                        if color == filler and len(positions) > 1 and spot in positions
                    ),None,)


                if target is not None:
                    self._tie(target, spot)

        self._cleanup()

        if info["new"]:
            self.next_color += 1