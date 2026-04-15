from flask import Blueprint, request, jsonify
from models import Game, User
from app import db

games_bp = Blueprint("games", __name__, url_prefix="/games")

@games_bp.route("", methods=["POST"])
def create_game():
    user_id = request.json["player_id"]

    game = Game(
        player_red=user_id,
        status="waiting"
    )

    db.session.add(game)
    db.session.commit()

    return jsonify({
        "id": game.id,
        "your_color": "RED"
    }), 201

@games_bp.route("/<int:game_id>/join", methods=["POST"])
def join_game(game_id):
    user_id = request.json["player_id"]
    game = Game.query.get_or_404(game_id)

    if game.player_blue is not None:
        return jsonify({"error": "Game already full"}), 400

    game.player_blue = user_id
    game.status = "active"
    db.session.commit()

    return jsonify({
        "id": game.id,
        "your_color": "BLUE"
    })

@games_bp.route("", methods=["GET"])
def list_games():
    status = request.args.get("status")

    if status:
        games = Game.query.filter_by(status=status).all()
    else:
        games = Game.query.all()

    return jsonify([
        {
            "id": g.id,
            "status": g.status,
            "red": User.query.get(g.player_red).username if g.player_red else None,
            "blue": User.query.get(g.player_blue).username if g.player_blue else None
        }
        for g in games
    ])

@games_bp.route("/<int:game_id>/players", methods=["GET"])
def get_game_players(game_id):
    game = Game.query.get_or_404(game_id)

    red = User.query.get(game.player_red) if game.player_red else None
    blue = User.query.get(game.player_blue) if game.player_blue else None

    return jsonify({
        "red": red.username if red else None,
        "blue": blue.username if blue else None
    })

@games_bp.route("/<int:game_id>", methods=["DELETE"])
def delete_game(game_id):
    game = Game.query.get_or_404(game_id)
    db.session.delete(game)
    db.session.commit()
    return jsonify({"msg": "deleted"})
