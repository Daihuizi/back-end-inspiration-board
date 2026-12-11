from app.db import db
from app.models.board import Board


def test_board_to_dict(app):
    # Arrange
    board = Board(title="Travel", owner="Daisy")

    db.session.add(board)
    db.session.commit()

    # Act
    result = board.to_dict()

    # Assert
    assert result == {
        "board_id": board.board_id,
        "title": "Travel",
        "owner": "Daisy"
    }