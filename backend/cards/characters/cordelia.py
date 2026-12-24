from cards.core.card import Card
from cards.core.startturnability import StartTurnAbility

class Cordelia(Card,StartTurnAbility):

    @property
    def name(self):
        return "Cordelia Dudley"

    def on_start_turn(self, board_manager, owner):
        owner.gain_ink(2)
        print(f"{self.name} grants {owner.name} 2 Ink!")

    def __init__(self):
        super().__init__(
            ink_cost=2,
            hp=2,
            atk=1,
            direction="Straight",
            sprite="characters/Cordelia.jpg",
            groups=["Sibling", "Mushy"],
            description="Add 2 Ink to the pool at the start of every turn while she is on the board or Off-Screen.",
        )
