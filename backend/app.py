
from flask import Flask
from flask_cors import CORS
from flask_socketio import join_room

from api.routes import api, games, game_sessions
from extensions import socketio

app = Flask(__name__)

# Configure Socket.IO
socketio.init_app(
    app,
    cors_allowed_origins="http://localhost:5173"
)

# Configure HTTP CORS
CORS(app, resources={
    r"/api/*": {"origins": "http://localhost:5173"}
})

app.register_blueprint(api)




@socketio.on("join_game")
def handle_join_game(data):
    game_id = data.get("game_id")
    token = data.get("player_token")

    if game_id not in games:
        return

    sessions = game_sessions.get(game_id, [])

    if token not in sessions:
        return

    player_index = sessions.index(token)

    # Put the player in their private room.
    join_room(f"{game_id}:{player_index}")

    print(f"Player {player_index + 1} joined game room: {game_id}")

    # Tell Player 1 when Player 2 arrives.
    if player_index == 1:
        socketio.emit(
            "player_joined",
            {"message": "Player 2 has joined!"},
            to=f"{game_id}:0"
        )



if __name__ == "__main__":
    socketio.run(app, debug=True, port=8080)
