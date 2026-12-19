
class BoardManager:

    def __init__(self, player1, player2):
        self.cards = []

        self.board1 = [[None, None, None], [None, None, None]]
        self.board2 = [[None, None, None], [None, None, None]]

        player1.board = self.board1
        player2.board = self.board2

    def add_card(self, card):
        self.cards.append(card)

    def get_cards_by_group(self, group):
        return [card for card in self.cards
                if card.has_group(group)
        ]

    def perform_bonus_attack(self, card):
        print(f"{card.name} performs a bonus attack!")

    def place_card(self, player, card, row, column):
        if(player.board[row][column] != None):
            print("Board Space Taken By Prexisting Card.")
            return False

        player.board[row][column] = card
        print(card.name + " placed at position (" + str(row) + " " + str(column) + ") by " + player.name)
        return True

    def perform_attack(self, attacker_player, attacker, opposing_player):
        attacker_player.board

        # Apply damage.
        # unfinished TODO tomorrow

        # Handle defeated cards.