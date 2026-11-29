# Main file to run game of Mastermind based on command-line arguments.
# See example.ipynb for other ways to use the Mastermind representation.

import argparse
import os
from scsa import *
from player import *
from mastermind import *
from HGI_B1 import HGI_B1
from HGI_B2 import HGI_B2
from HGI_B3 import HGI_B3
from HGI_B4 import HGI_B4
from HGI_d3 import HGI_d3
from HGI_d4 import HGI_d4


MYSTERY = ["mystery1", "mystery2", "mystery3", "mystery4", "mystery5"]


class MysterySCSA(SCSA):
    """Gets the mystery codes txt and makes them usuable in a tournament"""

    def __init__(self, name: str, folder: str = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Mystery codes")):
        self.name = name
        with open(os.path.join(folder, f"{name}_5_7.txt")) as f:
            self.codes = [line.strip() for line in f if line.strip()]
        self.next = 0

    def generate_codes(self, length, colors, num_codes=1):
        if self.next + num_codes > len(self.codes):
            raise ValueError(
                f"{self.name} has only {len(self.codes)} codes; use --num_rounds {len(self.codes)} or fewer."
            )
        out = self.codes[self.next : self.next + num_codes]
        self.next += num_codes
        return out




parser = argparse.ArgumentParser(description="Play a game of Mastermind.")
parser.add_argument("--board_length", nargs="?", type=int, required=True)
parser.add_argument(
    "--num_colors", nargs="?", type=int, required=True, choices=range(1, 27)
)
parser.add_argument(
    "--player_name",
    nargs="?",
    type=str,
    required=True,
    choices=["RandomFolks", "Boring", "HGI_B1","HGI_B2","HGI_B3", "HGI_B4","HGI_d3", "HGI_d4"],
)
parser.add_argument(
    "--scsa_name",
    nargs="?",
    type=str,
    required=True,
    choices=[
        "InsertColors",
        "TwoColor",
        "ABColor",
        "TwoColorAlternating",
        "OnlyOnce",
        "FirstLast",
        "UsuallyFewer",
        "PreferFewer",
    ] + MYSTERY,
)
parser.add_argument("--num_rounds", nargs="?", type=int, required=True)

args = parser.parse_args()


def str_to_player(player_name: str) -> Player:

    if player_name == "RandomFolks":

        player = RandomFolks()

    elif player_name == "Boring":

        player = Boring()

    elif player_name == "HGI_B1": 
        player = HGI_B1()   

    elif player_name == "HGI_B2":
        player = HGI_B2()

    elif player_name == "HGI_B3":

        player = HGI_B3()

    elif player_name == "HGI_B4":
        player = HGI_B4()

    elif player_name == "HGI_d3":
       player = HGI_d3() 
        
    elif player_name == "HGI_d4":
        player = HGI_d4()     

    else:

        raise ValueError("Unrecognized Player.")

    return player


def str_to_scsa(scsa_name: str) -> SCSA:

    if scsa_name == "InsertColors":

        scsa = InsertColors()

    elif scsa_name == "TwoColor":

        scsa = TwoColor()

    elif scsa_name == "ABColor":

        scsa = ABColor()

    elif scsa_name == "TwoColorAlternating":

        scsa = TwoColorAlternating()

    elif scsa_name == "OnlyOnce":

        scsa = OnlyOnce()

    elif scsa_name == "FirstLast":

        scsa = FirstLast()

    elif scsa_name == "UsuallyFewer":

        scsa = UsuallyFewer()

    elif scsa_name == "PreferFewer":

        scsa = PreferFewer()

    elif scsa_name in MYSTERY:
        scsa = MysterySCSA(scsa_name)

    else:

        raise ValueError("Unrecognized SCSA.")

    return scsa


player = str_to_player(args.player_name)
scsa = str_to_scsa(args.scsa_name)
colors = [chr(i) for i in range(65, 91)][: args.num_colors]
mastermind = Mastermind(args.board_length, colors)
mastermind.play_tournament(player, scsa, args.num_rounds)
