from flask import Blueprint, jsonify, request
import uuid

from game.player import Player
from game.turn_manager import TurnManager
from game.deck import create_test_deck
from game.player_actions import player_actions

api = Blueprint("api", __name__)

games = {}

def serialize_card(card):
    return {
        "name": card.name,
        "description": card.description,
        "inkCost": card.ink_cost,
        "hp": card.hp,
        "maxHp": card.max_hp,
        "atk": card.atk,
        "direction": card.direction,
        "sprite": card.sprite,
        "groups": card.groups,
        "image": card.sprite
    }


def serialize_player(player):
    return {
        "name": player.name,
        "ink": player.ink,
        "actionsRemaining": player.actions_remaining,
        "tomekeeperHp": player.tomekeeper_hp,

        "hand": [
            serialize_card(card)
            for card in player.hand
        ],

        "board": [
            [
                serialize_card(card) if card is not None else None
                for card in row
            ]
            for row in player.board
        ],

        "deckCount": len(player.deck),
        "discardCount": len(player.discard_pile)
    }


def serialize_game(turn_manager):
    return {
        "turnNumber": turn_manager.turn_number,
        "currentPlayer": turn_manager.current_player,

        "players": [
            serialize_player(player)
            for player in turn_manager.player_array
        ]
    }


@api.route("/api/games", methods=["POST"])
def create_game():
    game_id = str(uuid.uuid4())

    player1 = Player("Player 1", create_test_deck())
    player2 = Player("Player 2", create_test_deck())

    turn_manager = TurnManager([player1, player2])

    # Start the first player's turn.
    turn_manager.start_turn(player1)

    games[game_id] = turn_manager

    return jsonify({
        "game_id": game_id,
        "game_state": serialize_game(turn_manager)
    }), 201

@api.route("/api/games/<game_id>/actions", methods=["POST"])
def perform_game_action(game_id):

    # Find the game
    if game_id not in games:
        return jsonify({"error": "Game not found"}), 404


    turn_manager = games[game_id]
    player = turn_manager.get_current_player()
    data = request.get_json()

    if data.get("action") == "SKIP":
        success = turn_manager.perform_action(
            player,
            player_actions.SKIP,
            None
        )

        if not success:
            return jsonify({"error": "Cannot end turn"}), 400

        turn_manager.end_turn()

        return jsonify({
            "success": True,
            "game_state": serialize_game(turn_manager)
        })


    # Get the requested card from the player's hand
    hand_index = data.get("hand_index")

    if not isinstance(hand_index, int) or not 0 <= hand_index < len(player.hand):
        return jsonify({"error": "Invalid card"}), 400

    card = player.hand[hand_index]

    # Get the requested board position
    row = data.get("row")
    column = data.get("column")

    # Error checking.
    if (
        type(row) is not int or
        type(column) is not int or
        not (0 <= row < 2) or
        not (0 <= column < 3)
    ):
        return jsonify({"error": "Invalid board position"}), 400

    # Ask Python's game engine to perform the action
    success = turn_manager.perform_action(
        player,
        player_actions.PLAY,
        card,
        (row, column)
    )

    if not success:
        return jsonify({"error": "Could not play card"}), 400

    return jsonify({
        "success": True,
        "game_state": serialize_game(turn_manager)
    })