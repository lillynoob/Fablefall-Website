
from cards.core.card import Card

class KnightLokeron(Card):

    @property
    def name(self):
        return "Knight of Lokeron"

    def __init__(self):
        super().__init__(
            ink_cost=1,
            hp=1,
            atk=2,
            direction="Straight",
            sprite="characters/KnightLokeron.png",
            groups=["Lokeron"],
            description="A simple knight who follows orders.",
        )
