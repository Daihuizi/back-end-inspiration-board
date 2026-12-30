from app.db import db
from app.models.board import Board
from app.models.card import Card


def test_card_to_dict(app):
    # Arrange
    board = Board(title="Travel", owner="Daisy")
    db.session.add(board)
    db.session.commit()

    card = Card(message="Pack light", board_id=board.board_id)
    db.session.add(card)
    db.session.commit()

    # Act
    result = card.to_dict()

    # Assert
    assert result == {
        "card_id": card.card_id,
        "message": "Pack light",
        "likes_count": 0,
        "board_id": board.board_id,
        "image_url": None
    }
