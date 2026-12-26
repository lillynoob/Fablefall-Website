from flask import Blueprint, jsonify, request
import uuid

from game.player import Player
from game.turn_manager import TurnManager
from game.deck import create_test_deck
from game.player_actions import player_actions
from extensions import socketio

api = Blueprint("api", __name__)

games = {}
game_sessions = {}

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
        "image": card.sprite,
        "resting": card.resting,
        "id": card.id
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


def serialize_game(turn_manager, viewer_index):
    opponent_index = 1 - viewer_index

    return {
        "turnNumber": turn_manager.turn_number,

        # Current player's turn, relative to the viewer.
        "currentPlayer": (
            0 if turn_manager.current_player == viewer_index else 1
        ),

        "players": [
            serialize_player(turn_manager.player_array[viewer_index]),
            serialize_player(turn_manager.player_array[opponent_index])
        ]
    }


def broadcast_game_state(game_id, turn_manager):
    for player_index in range(2):
        socketio.emit(
            "game_update",
            serialize_game(turn_manager, player_index),
            to=f"{game_id}:{player_index}"
        )


@api.route("/api/games", methods=["POST"])
def create_game():
    game_id = str(uuid.uuid4())

    player1 = Player("Player 1", create_test_deck())
    player2 = Player("Player 2", create_test_deck())

    turn_manager = TurnManager([player1, player2])
    turn_manager.start_turn(player1)

    games[game_id] = turn_manager

    # Create a unique token for Player 1.
    player1_token = str(uuid.uuid4())

    game_sessions[game_id] = [
        player1_token,
        None
    ]

    return jsonify({
        "game_id": game_id,
        "player_index": 0,
        "player_token": player1_token,
        "game_state": serialize_game(turn_manager, 0)
    }), 201

@api.route("/api/games/<game_id>/join", methods=["POST"])
def join_game(game_id):
    if game_id not in games:
        return jsonify({"error": "Game not found"}), 404

    sessions = game_sessions[game_id]

    # Player 2's seat is already occupied.
    if sessions[1] is not None:
        return jsonify({"error": "Game is full"}), 400

    player2_token = str(uuid.uuid4())
    sessions[1] = player2_token

    socketio.emit(
        "player_joined",
        {"message": "Player 2 has joined!"},
        to=game_id
    )

    turn_manager = games[game_id]

    return jsonify({
        "game_id": game_id,
        "player_index": 1,
        "player_token": player2_token,
        "game_state": serialize_game(turn_manager, 1)
    })

@api.route("/api/games/<game_id>/actions", methods=["POST"])
def perform_game_action(game_id):

    # Find the game
    if game_id not in games:
        return jsonify({"error": "Game not found"}), 404

    turn_manager = games[game_id]
    data = request.get_json()

    token = data.get("player_token")
    sessions = game_sessions[game_id]

    if token not in sessions:
        return jsonify({"error": "Invalid player token"}), 403

    player_index = sessions.index(token)

    if player_index != turn_manager.current_player:
        return jsonify({"error": "It is not your turn"}), 403

    player = turn_manager.player_array[player_index]

    # Handle attacks separately because attackers are on the board.
    if data.get("action") == "ATTACK":

        attacker_id = data.get("attacker_id")
        attacker = None

        # Find the attacking card on the current player's board.
        for row in player.board:
            for card in row:
                if card is not None and card.id == attacker_id:
                    attacker = card
                    break

            if attacker is not None:
                break

        if attacker is None:
            return jsonify({"error": "Invalid attacking card"}), 400

        if attacker.resting:
            return jsonify({"error": "Card is resting."}), 400

        # Reticle attacks require target coordinates.
        selected_target = None

        if attacker.direction == "Reticle":
            target_row = data.get("target_row")
            target_column = data.get("target_column")

            if (
                type(target_row) is not int or
                type(target_column) is not int or
                not (0 <= target_row < 2) or
                not (0 <= target_column < 3)
            ):
                return jsonify({"error": "Invalid attack target"}), 400

            selected_target = (target_row, target_column)

        success = turn_manager.perform_action(
            player,
            player_actions.ATTACK,
            attacker,
            selected_target
        )

        if not success:
            return jsonify({"error": "Attack failed"}), 400

        broadcast_game_state(game_id, turn_manager)

        return jsonify({
            "success": True,
            "game_state": serialize_game(turn_manager, player_index)
        })
    
    if data.get("action") == "DISCARD":
        card_id = data.get("card_id")
        card = None

        # Find the card on the current player's board.
        for row in player.board:
            for board_card in row:
                if board_card is not None and board_card.id == card_id:
                    card = board_card
                    break

            if card is not None:
                break

        if card is None:
            return jsonify({"error": "Invalid card"}), 400

        success = turn_manager.perform_action(
            player,
            player_actions.DISCARD,
            card
        )

        if not success:
            return jsonify({"error": "Discard failed"}), 400

        broadcast_game_state(game_id, turn_manager)

        return jsonify({
            "success": True,
            "game_state": serialize_game(turn_manager, player_index)
        })

    if data.get("action") == "REST":
        card_id = data.get("card_id")
        card = None

        # Find the card on the current player's board.
        for row in player.board:
            for board_card in row:
                if board_card is not None and board_card.id == card_id:
                    card = board_card
                    break

            if card is not None:
                break
        
        success = turn_manager.perform_action(
            player,
            player_actions.REST,
            card
        )

        if not success:
            return jsonify({"error": "Cannot rest"}), 400

        broadcast_game_state(game_id, turn_manager)

        return jsonify({
            "success": True,
            "game_state": serialize_game(turn_manager, player_index)
        })

    if data.get("action") == "ACTIVATE":
        card_id = data.get("card_id")
        card = None

        # Find the card on the current player's board.
        for row in player.board:
            for board_card in row:
                if board_card is not None and board_card.id == card_id:
                    card = board_card
                    break

            if card is not None:
                break

        if card is None:
            return jsonify({"error": "Invalid card"}), 400

        success = turn_manager.perform_action(
            player,
            player_actions.ACTIVATE,
            card
        )

        if not success:
            return jsonify({"error": "Activation failed"}), 400

        broadcast_game_state(game_id, turn_manager)

        return jsonify({
            "success": True,
            "game_state": serialize_game(turn_manager, player_index)
        })

    if data.get("action") == "SKIP":
        success = turn_manager.perform_action(
            player,
            player_actions.SKIP,
            None
        )

        if not success:
            return jsonify({"error": "Cannot end turn"}), 400

        turn_manager.end_turn()

        broadcast_game_state(game_id, turn_manager)

        return jsonify({
            "success": True,
            "game_state": serialize_game(turn_manager, player_index)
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

    broadcast_game_state(game_id, turn_manager)

    return jsonify({
        "success": True,
        "game_state": serialize_game(turn_manager, player_index)
    })