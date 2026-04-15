from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_sock import Sock
from extension import db
import json


sock = Sock()
games = {}
clients = {}


def create_app():
    app = Flask(__name__)

    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///database.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    CORS(app)

    db.init_app(app)
    sock.init_app(app)

    from routes.users import users_bp
    app.register_blueprint(users_bp)

    from routes.auth import auth_bp
    app.register_blueprint(auth_bp)

    from routes.games import games_bp
    app.register_blueprint(games_bp)

    from routes.moves import moves_bp
    app.register_blueprint(moves_bp)
    
    from routes.messages import messages_bp
    app.register_blueprint(messages_bp)

    @app.route("/")
    def home():
        return {"status": "Backend running"}
    @sock.route("/ws/<int:game_id>")
    def game_socket(ws, game_id): 
        if game_id not in clients:
            clients[game_id] = []

        if game_id not in games:
            games[game_id] = {
                "turn": "RED"
            }
        
        if len(clients[game_id]) >= 2:
            ws.send(json.dumps({
                "type": "invalid",
                "msg": "Game full"
            }))
            ws.close()
            return

        clients[game_id].append(ws)

        print(f"Client joined game {game_id}")

        ws.send(json.dumps({
            "type": "state",
            "turn": games[game_id]["turn"]
        }))
        
        if len(clients[game_id]) == 2:
            from models import Game, User

            game = Game.query.get(game_id)

            red = User.query.get(game.player_red)
            blue = User.query.get(game.player_blue)

            payload = {
                "type": "players",
                "red": red.username if red else None,
                "blue": blue.username if blue else None
            }

            for client in clients[game_id]:
                client.send(json.dumps(payload))

        try:
            while True:
                data = ws.receive()

                if data is None:
                    break

                move = json.loads(data)

                if move.get("type") == "leave":
                    payload = {"type": "opponent_left"}

                    for client in clients[game_id]:
                        if client != ws:
                            client.send(json.dumps(payload))

                    break

                if move["player"] != games[game_id]["turn"]:
                    continue

                games[game_id]["turn"] = "BLUE" if games[game_id]["turn"] == "RED" else "RED"

                payload = {
                    "type": "move",
                    "from_row": move["from_row"],
                    "from_col": move["from_col"],
                    "to_row": move["to_row"],
                    "to_col": move["to_col"],
                    "captured": move["captured"],
                    "next_turn": games[game_id]["turn"]
                }

                for client in clients[game_id]:
                    client.send(json.dumps(payload))

        except Exception as e:
            print("Socket error:", e)

        finally:
            print("Cleaning up game", game_id)

            if ws in clients.get(game_id, []):
                clients[game_id].remove(ws)

            if clients.get(game_id):
                payload = {"type": "opponent_left"}

                for client in clients[game_id]:
                    try:
                        client.send(json.dumps(payload))
                    except:
                        pass

            if not clients.get(game_id):
                print(f"Game {game_id} empty. Deleting.")

                clients.pop(game_id, None)
                games.pop(game_id, None)

                from models import Game
                game = Game.query.get(game_id)

                if game and game.status != "finished":
                    db.session.delete(game)
                    db.session.commit()

            print("Client left game", game_id)
    
    chat_clients = {}
    
    @sock.route("/ws/chat/<int:user1>/<int:user2>")
    def chat_socket(ws, user1, user2):
        room = tuple(sorted([user1, user2]))

        if room not in chat_clients:
            chat_clients[room] = []

        chat_clients[room].append(ws)
        print(f"Chat connected: {room}")

        try:
            while True:
                data = ws.receive()
                if data is None:
                    break

                for client in chat_clients[room]:
                    if client != ws:
                        client.send(data)

        finally:
            if ws in chat_clients[room]:
                chat_clients[room].remove(ws)

            if not chat_clients[room]:
                chat_clients.pop(room)

            print(f"Chat disconnected: {room}")
    
    with app.app_context():
        db.create_all()

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True)
