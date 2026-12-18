import random

from cards.characters.cordelia import Cordelia
from cards.characters.yvain import Yvain


def create_test_deck():

    deck = [
        Cordelia(),
        Cordelia(),
        Cordelia(),

        Yvain(),
        Yvain(),
    ]

    random.shuffle(deck)

    return deck