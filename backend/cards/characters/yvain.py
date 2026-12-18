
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
            sprite="yvain.png",
            groups=["Father of Lokeron", "Lokeron"]
        )

    def actionable(self, board):
        lokeron_cards = board.get_cards_by_group("Lokeron")

        for card in lokeron_cards:
            if card is not self:
                board.perform_bonus_attack(card)
