
class BoardManager:

    def __init__(self):
        self.cards = []

    def add_card(self, card):
        self.cards.append(card)

    def get_cards_by_group(self, group):
        return [
            card for card in self.cards
            if card.has_group(group)
        ]

    def perform_bonus_attack(self, card):
        print(f"{card.name} performs a bonus attack!")
