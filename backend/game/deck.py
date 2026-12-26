import random

from cards.characters.cordelia import Cordelia
from cards.characters.yvain import Yvain
from cards.characters.ozzie import Ozzie
from cards.characters.knightLokeron import KnightLokeron

def create_test_deck():

    deck = [
        Cordelia(),
        Cordelia(),
        Cordelia(),
        Ozzie(),
        Ozzie(),
        Ozzie(),
        KnightLokeron(),
        KnightLokeron(),
        KnightLokeron(),
        Yvain(),
        Yvain(),
    ]

    random.shuffle(deck)

    return deck