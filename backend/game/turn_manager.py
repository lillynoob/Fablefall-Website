from cards.characters.ozzie import Ozzie
from cards.core.startturnability import StartTurnAbility
from game.player_actions import player_actions
from game.board_manager import BoardManager
from cards.core.actionable import Actionable

class TurnManager:
    
    def __init__(self, playerArray, actionsPerTurn=3, inkGainPerTurn=2): 
        self.current_player = 0
        self.player_array = playerArray
        self.turn_number = 1
        self.actions_per_turn = actionsPerTurn
        self.ink_gain = inkGainPerTurn
        self.boardManager = BoardManager(playerArray[0],playerArray[1])

    # Does the simple starting automatic actions for a player.
    def start_turn(self, player):
        player.draw_card()

        opponent = self.boardManager.get_opponent(player)
        ink_loss = 0

        # Check whether the opponent has an Ozzie.
        if any(
            isinstance(card, Ozzie)
            for card in opponent.played_cards
        ):
            ink_loss = 1

        player.gain_ink(self.ink_gain-ink_loss)

        player.actions_remaining = self.actions_per_turn

        self.trigger_start_turn_abilities(player)

    # Uses a simple switch and an enum to decide player action. Assume the card has been decided already for this action.
    def perform_action(self, player, action, card, additional_params=None):
        if player.actions_remaining <= 0:
            return False

        match action:
            case player_actions.PLAY:
                if additional_params is None:
                    return False

                row, column = additional_params

                if player.board[row][column] is not None:
                    return False

                if player.play(card):
                    self.boardManager.place_card(
                        player, card, row, column
                    )
                    player.actions_remaining -= 1
                    self.check_end_turn()
                    return True

                return False

            case player_actions.ATTACK:
                if card not in player.played_cards:
                    return False

                selected_target = additional_params

                if self.boardManager.perform_attack(
                    player,
                    card,
                    selected_target
                ):
                    player.actions_remaining -= 1
                    self.check_end_turn()
                    return True

                return False

            case player_actions.DISCARD:

                if card not in player.played_cards:
                    return False

                position = self.boardManager.get_card_position(player, card)

                if position is None:
                    return False

                row, column = position

                if player.discard(card):
                    player.board[row][column] = None
                    player.actions_remaining -= 1
                    self.check_end_turn()
                    return True

                return False

            case player_actions.REST:

                if card not in player.played_cards:
                    return False

                if card.resting:
                    return False

                position = self.boardManager.get_card_position(player, card)

                if position is None:
                    return False

                card.resting = True
                player.actions_remaining -= 1

                self.check_end_turn()

                return True

            case player_actions.ACTIVATE:
                if card not in player.played_cards:
                    return False

                if not isinstance(card, Actionable):
                    return False

                if not card.actionable(self.boardManager, player):
                    return False

                player.actions_remaining -= 1
                self.check_end_turn()
                return True

            case player_actions.SKIP:
                return True

        return False

    # Switches play to the other side and allows them to make their choices.
    def end_turn(self):
        self.turn_number += 1
        self.switch_player()
        self.start_turn(self.get_current_player())

    def trigger_start_turn_abilities(self, player):
        for card in player.played_cards:
            if isinstance(card, StartTurnAbility):
                card.on_start_turn(self.boardManager, player)

    # Simple if statement flips the current active player.
    def switch_player(self):
        self.current_player = 1 if self.current_player == 0 else 0

    # Helper method, returns the current player **object** rather than the **index**.
    def get_current_player(self):
        return self.player_array[self.current_player]

    def check_end_turn(self):
        current_player = self.get_current_player()

        if current_player.actions_remaining <= 0:
            self.end_turn()