from flask import Blueprint, request, jsonify
from models import Move
from app import db

moves_bp = Blueprint("moves", __name__, url_prefix="/moves")

@moves_bp.route("", methods=["POST"])
def create_move():
    data = request.json

    move = Move(
        game_id=data["game_id"],
        from_row=data["from_row"],
        from_col=data["from_col"],
        to_row=data["to_row"],
        to_col=data["to_col"],
        player=data["player"]
    )

    db.session.add(move)
    db.session.commit()

    return jsonify(move.to_dict()), 201

@moves_bp.route("", methods=["GET"])
def get_moves():
    game_id = request.args.get("game_id")

    if game_id:
        moves = Move.query.filter_by(game_id=game_id).all()
    else:
        moves = Move.query.all()

    return jsonify([m.to_dict() for m in moves])
