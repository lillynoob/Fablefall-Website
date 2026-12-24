from cards.core.card import Card
from cards.core.dying_card import DyingCard

class Ozzie(Card, DyingCard):

    def on_death(self, board_manager, owner):
        owner.gain_ink(2)
        print(f"{self.name} grants {owner.name} 2 Ink!")

    @property
    def name(self):
        return "Ozzie Mandus"

    def __init__(self):
        super().__init__(
            ink_cost=2,
            hp=1,
            atk=0,
            direction="None",
            sprite="characters/Ozzie.jpg",
            groups=["Criminal"],
            description="When this card dies, gain 2 ink. For every turn this card is on the board, the enemy will no longer generate ink at the start of their turn.",
        )