from flask import Blueprint, request, jsonify
from models import User
from extension import db

users_bp = Blueprint("users", __name__, url_prefix="/users")


@users_bp.route("", methods=["POST"])
def create_user():
    data = request.json

    user = User(
        username=data["username"],
        email=data.get("email"),
        role=data.get("role", "user")
    )

    db.session.add(user)
    db.session.commit()

    return jsonify(user.to_dict()), 201

@users_bp.route("", methods=["GET"])
def get_users():
    search = request.args.get("search")

    if search:
        pattern = f"%{search}%"
        users = User.query.filter(
            User.username.ilike(pattern) |
            User.email.ilike(pattern)
        ).all()
    else:
        users = User.query.all()

    return jsonify([u.to_dict() for u in users]), 200


@users_bp.route("/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict())

@users_bp.route("/<int:user_id>", methods=["PATCH"])
def update_user(user_id):
    data = request.json

    user = User.query.get_or_404(user_id)

    if "username" in data:
        user.username = data["username"]

    if "email" in data:
        user.email = data["email"]

    db.session.commit()

    return {
        "msg": "User updated",
        "user": user.to_dict()
    }, 200


@users_bp.route("/<int:user_id>", methods=["DELETE"])
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    from models import Game
    Game.query.filter(
        (Game.player_red == user_id) | (Game.player_blue == user_id)
    ).delete()

    db.session.delete(user)
    db.session.commit()

    return jsonify({"msg": "Account deleted"}), 200
