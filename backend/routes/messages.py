from flask import Blueprint, request, jsonify
from models import Message
from extension import db

messages_bp = Blueprint("messages", __name__, url_prefix="/messages")

@messages_bp.route("", methods=["POST"])
def send_message():
    data = request.json

    if not data or not data.get("sender_id") or not data.get("receiver_id") or not data.get("content"):
        return jsonify({"msg": "Invalid message data"}), 400

    message = Message(
        sender_id=data["sender_id"],
        receiver_id=data["receiver_id"],
        content=data["content"]
    )

    db.session.add(message)
    db.session.commit()

    return jsonify(message.to_dict()), 201

@messages_bp.route("/<int:user_id>/<int:other_id>", methods=["GET"])
def get_messages(user_id, other_id):
    messages = Message.query.filter(
        ((Message.sender_id == user_id) & (Message.receiver_id == other_id)) |
        ((Message.sender_id == other_id) & (Message.receiver_id == user_id))
    ).order_by(Message.timestamp).all()

    return jsonify([m.to_dict() for m in messages])

@messages_bp.route("/<int:msg_id>", methods=["PUT"])
def edit_message(msg_id):
    data = request.json
    msg = Message.query.get_or_404(msg_id)

    msg.content = data["content"]
    msg.edited = True
    db.session.commit()

    return jsonify(msg.to_dict()), 200

@messages_bp.route("/<int:msg_id>", methods=["DELETE"])
def delete_message(msg_id):
    msg = Message.query.get_or_404(msg_id)
    db.session.delete(msg)
    db.session.commit()

    return jsonify({"msg": "Deleted"}), 200
