from extension import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100))
    role = db.Column(db.String(20), default="user")

    password_hash = db.Column(db.String(200), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role
        }

class Game(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    player_red = db.Column(db.String(50))
    player_blue = db.Column(db.String(50))

    status = db.Column(db.String(20), default="playing")  
    winner = db.Column(db.String(20), nullable=True)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "player_red": self.player_red,
            "player_blue": self.player_blue,
            "status": self.status,
            "winner": self.winner,
            "created_at": self.created_at.isoformat()
        }

class Move(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    game_id = db.Column(db.Integer, db.ForeignKey("game.id"), nullable=False)

    from_row = db.Column(db.Integer)
    from_col = db.Column(db.Integer)
    to_row = db.Column(db.Integer)
    to_col = db.Column(db.Integer)

    player = db.Column(db.String(20))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "game_id": self.game_id,
            "from": [self.from_row, self.from_col],
            "to": [self.to_row, self.to_col],
            "player": self.player,
            "timestamp": self.timestamp.isoformat()
        }

class Message(db.Model):
    id = db.Column(db.Integer, primary_key=True)

    sender_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    content = db.Column(db.Text, nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "sender_id": self.sender_id,
            "receiver_id": self.receiver_id,
            "content": self.content,
            "timestamp": self.timestamp.isoformat()
        }
