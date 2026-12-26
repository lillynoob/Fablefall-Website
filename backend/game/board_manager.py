
from cards.core.dying_card import DyingCard


class BoardManager:

    def __init__(self, player1, player2):
        self.cards = []

        self.board1 = [[None, None, None], [None, None, None]]
        self.board2 = [[None, None, None], [None, None, None]]

        player1.board = self.board1
        player2.board = self.board2
        self.player1 = player1
        self.player2 = player2

    def add_card(self, card):
        self.cards.append(card)

    def get_cards_by_group(self, group):
        return [card for card in self.cards
                if card.has_group(group)
        ]

    def get_card_position(self, player, card):
        for row in range(2):
            for column in range(3):
                if player.board[row][column] is card:
                    return row, column

        return None

    def get_first_in_column(self, board, column):
        for row in range(2):
            card = board[row][column]

            if card is not None:
                return (row, column, card)

        return None

    def get_valid_targets(self, attacker_player, attacker):
        opposing_player = self.get_opponent(attacker_player)
        enemy_board = opposing_player.board

        position = self.get_card_position(attacker_player, attacker)

        if position is None:
            return []

        row, column = position
        targets = []

        match attacker.direction:

            case "Straight":
                target = self.get_first_in_column(enemy_board, column)

                if target is not None:
                    targets.append(target)

            case "Diagonal":
                for target_column in [column - 1, column + 1]:
                    if 0 <= target_column < 3:
                        target = self.get_first_in_column(enemy_board, target_column)

                        if target is not None:
                            targets.append(target)

            case "Three-Way":
                for target_column in range(3):
                    target = self.get_first_in_column(enemy_board, target_column)

                    if target is not None:
                        targets.append(target)

            case "Reticle":
                for enemy_row in range(2):
                    for enemy_column in range(3):
                        card = enemy_board[enemy_row][enemy_column]

                        if card is not None:
                            targets.append((enemy_row, enemy_column, card))

        return targets

    def get_opponent(self, player):
        if player is self.player1:
            return self.player2

        return self.player1

    def perform_bonus_attack(self, card):
        print(f"{card.name} performs a bonus attack!")

    def place_card(self, player, card, row, column):
        if(player.board[row][column] != None):
            print("Board Space Taken By Prexisting Card.")
            return False

        player.board[row][column] = card
        print(card.name + " placed at position (" + str(row) + " " + str(column) + ") by " + player.name)
        return True

    def perform_attack(self, attacker_player, attacker, selected_target=None):
        # Make sure the attacker is actually on the board.
        if self.get_card_position(attacker_player, attacker) is None:
            return False

        opposing_player = self.get_opponent(attacker_player)

        # Get all targets allowed by the attacker's direction.
        valid_targets = self.get_valid_targets(attacker_player, attacker)

        # Reticle requires the player to choose one target.
        if attacker.direction == "RETICLE":

            if selected_target is None:
                return False

            target_row, target_column = selected_target

            # Find the selected target among the valid targets.
            targets = [
                target for target in valid_targets
                if target[0] == target_row and target[1] == target_column
            ]

            if not targets:
                return False

        else:
            # Other directions automatically hit their targets.
            targets = valid_targets

        if not targets:
            return False

        # Apply damage to every target.
        for row, column, target_card in targets:

            # Make sure this target is still in its original position.
            if opposing_player.board[row][column] is not target_card:
                continue

            target_card.hp -= attacker.atk

            print(
                f"{attacker.name} deals {attacker.atk} damage "
                f"to {target_card.name}!"
            )

            # Check whether the target was defeated.
            if target_card.hp <= 0:
                print(f"{target_card.name} was defeated!")

                self.defeat_card(
                    opposing_player,
                    target_card,
                    row,
                    column
                )

        return True
    
    def defeat_card(self, owner, card, row, column):
        # Trigger death ability BEFORE removing the card.
        if isinstance(card, DyingCard):
            card.on_death(self, owner)

        # Only clear the position if the card is still there.
        if owner.board[row][column] is card:
            owner.board[row][column] = None

        # Move it from played_cards to discard_pile.
        owner.discard(card)