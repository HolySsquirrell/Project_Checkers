from flask import Blueprint, request, jsonify
from models import User
from extension import db

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    data = request.json

    if User.query.filter_by(username=data["username"]).first():
        return jsonify(msg="Username already exists"), 400

    user = User(
        username=data["username"],
        email=data.get("email")
    )
    user.set_password(data["password"])

    db.session.add(user)
    db.session.commit()

    return jsonify(user.to_dict()), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.json

    user = User.query.filter_by(username=data["username"]).first()

    if not user or not user.check_password(data["password"]):
        return jsonify(msg="Invalid credentials"), 401

    return jsonify(
        msg="login successful",
        user=user.to_dict()
    )
