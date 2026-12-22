from app.db import db


class Board(db.Model):
    board_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String, nullable=False)
    owner = db.Column(db.String, nullable=False)

    def to_dict(self):
        return {
            "board_id": self.board_id,
            "title": self.title,
            "owner": self.owner
        }

    @classmethod
    def from_dict(cls, model_data):
        return cls(
            title=model_data["title"],
            owner=model_data["owner"]
        )