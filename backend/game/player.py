class Player:

    def __init__(self, name, deck):
        self.name = name

        self.deck = deck
        self.hand = []
        self.discard_pile = []
        self.played_cards = []

        self.board = None

        self.ink = 0
        self.tomekeeper_hp = 20
        self.actions_remaining = 3;

        self.draw_card()
        self.draw_card()

    # Adds a random card from our deck if there are any to draw.
    def draw_card(self):
        if not self.deck:
            print(f"{self.name} has no cards to draw!")
            return

        card = self.deck.pop(0)
        self.hand.append(card)

        print(f"{self.name} drew {card.name}.")

    # Increases Ink total.
    def gain_ink(self, amount):
        self.ink += amount

    # Spends a certain amount of Ink if we have that amount.
    def spend_ink(self, amount):
        if self.ink < amount:
            return False

        self.ink -= amount
        return True

    # Simply returns back if the cost is more than the amount of Ink we currently have.
    def can_afford(self, card):
        return card.ink_cost <= self.ink

    # Returns True if play succeeded, returns False if unsuccessful.
    def play(self, card):
        if(card in self.hand and self.can_afford(card)):
            self.ink -= card.ink_cost
            self.played_cards.append(card)
            self.hand.remove(card)
            print("Played " + card.name)
            return True
        else:
            print(card.name + " couldn't be played.")
            return False

    # Similar logic to play(), in-case we ever need to restrict discarding.
    def discard(self, card):
        if(card in self.played_cards):
            self.played_cards.remove(card)
            self.discard_pile.append(card)
            print("Discarded " + card.name)
            return True
        else:
            print(card.name + " couldn't be discarded.")
            return False

    def board_is_full(self):
        return all(cell is not None
            for row in self.board
            for cell in row)

    def board_is_empty(self):
        return all(cell is None
            for row in self.board
            for cell in row)

