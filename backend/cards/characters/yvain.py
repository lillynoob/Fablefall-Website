
from cards.core.card import Card
from cards.core.actionable import Actionable


class Yvain(Card, Actionable):

    @property
    def name(self):
        return "Yvain, Father of Lokeron"

    def __init__(self):
        super().__init__(
            ink_cost=5,
            hp=5,
            atk=6,
            direction="Three-Way",
            sprite="characters/Yvain.jpg",
            groups=["Father of Lokeron", "Lokeron"],
            description="Upon activation, all cards under the [Lokeron] group get to do a bonus attack. Yes, all. \nOnly one card of the [Father Of Lokeron] group can be on the board at the same time.",
        )

    def actionable(self, board, owner):
        if self.resting:
            return False

        lokeron_cards = board.get_cards_by_group("Lokeron")

        for card in lokeron_cards:
            if card is not self:
                board.perform_bonus_attack(card)

        self.resting = True
        return True