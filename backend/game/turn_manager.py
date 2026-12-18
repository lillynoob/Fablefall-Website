from game.player_actions import player_actions

class TurnManager:
    
    def __init__(self, playerArray, actionsPerTurn=3, inkGainPerTurn=1): 
        self.current_player = 0
        self.player_array = playerArray
        self.turn_number = 0
        self.actions_per_turn = actionsPerTurn
        self.ink_gain = inkGainPerTurn

    # Does the simple starting automatic actions for a player.
    def start_turn(self, player):
        player.draw_card()
        player.gain_ink(self.ink_gain)
        # All cards with AT_START_OF_TURN_EFFECTS (implement that abstract class) will be called to do their action here.
        player.actions_remaining = self.actions_per_turn
        # Open I/O for an action to be selected here

    # Uses a simple switch and an enum to decide player action. Assume the card has been decided already for this action.
    # We'll use some simple I/O later in a test game to decide which card we're gonna be doing these actions on.
    def perform_action(self, player, action, card):
        if player.actions_remaining <= 0:
            return
        
        match action:
            case player_actions.PLAY:
                if player.play(card):
                    player.actions_remaining -= 1

            case player_actions.ATTACK:
                if card in player.played_cards:
                    #if card.attack()
                    print("This is where the card would attack, once we implement that.")
                    player.actions_remaining -= 1

            case player_actions.DISCARD:
                if player.discard(card):
                    player.actions_remaining -= 1

    # Switches play to the other side and allows them to make their choices.
    def end_turn(self):
        self.turn_number += 1
        self.switch_player()
        self.start_turn(self.get_current_player())

    # Simple if statement flips the current active player.
    def switch_player(self):
        self.current_player = 1 if self.current_player == 0 else 0

    # Helper method, returns the current player **object** rather than the **index**.
    def get_current_player(self):
        return self.player_array[self.current_player]