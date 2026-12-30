from app.db import db


class Card(db.Model):
    card_id = db.Column(db.Integer, primary_key=True)
    message = db.Column(db.String(40), nullable=False)
    likes_count = db.Column(db.Integer, nullable=False, default=0)
    image_url = db.Column(db.String(500), nullable=True)
    board_id = db.Column(db.Integer, db.ForeignKey("board.board_id"), nullable=False)
    board = db.relationship("Board", backref="cards")

    def to_dict(self):
        return {
            "card_id": self.card_id,
            "message": self.message,
            "likes_count": self.likes_count,
            "board_id": self.board_id,
            "image_url": self.image_url,
        }

    @classmethod
    def from_dict(cls, data):
        message = data.get("message")
        if not isinstance(message, str) or not message.strip():
            raise ValueError("message is required")
        if len(message.strip()) > 40:
            raise ValueError("message must be 40 characters or fewer")
        return cls(message=message.strip(), board_id=data["board_id"])