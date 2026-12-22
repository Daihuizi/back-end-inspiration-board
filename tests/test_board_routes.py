from app.db import db
from app.models.board import Board


def test_get_all_boards_empty(client):
    # Arrange
    # The test database is empty.

    # Act
    response = client.get("/boards")

    # Assert
    assert response.status_code == 200
    assert response.get_json() == []


def test_get_all_boards(client):
    # Arrange
    board1 = Board(title="Travel", owner="Daisy")
    board2 = Board(title="Cooking", owner="Annie")

    db.session.add_all([board1, board2])
    db.session.commit()

    # Act
    response = client.get("/boards")

    # Assert
    assert response.status_code == 200

    data = response.get_json()

    assert len(data) == 2
    assert board1.to_dict() in data
    assert board2.to_dict() in data


def test_get_one_board(client):
    # Arrange
    board = Board(title="Travel", owner="Daisy")

    db.session.add(board)
    db.session.commit()

    # Act
    response = client.get(f"/boards/{board.board_id}")

    # Assert
    assert response.status_code == 200
    assert response.get_json() == board.to_dict()


def test_get_board_not_found(client):
    # Arrange
    board_id = 999

    # Act
    response = client.get(f"/boards/{board_id}")

    # Assert
    assert response.status_code == 404
    assert response.get_json() == {
        "message": "Board 999 not found"
    }


def test_create_board(client):
    # Arrange
    request_body = {
        "title": "Travel",
        "owner": "Daisy"
    }

    # Act
    response = client.post("/boards", json=request_body)

    # Assert
    assert response.status_code == 201

    data = response.get_json()

    assert data["title"] == "Travel"
    assert data["owner"] == "Daisy"
    assert isinstance(data["board_id"], int)


def test_create_board_saves_to_database(client):
    # Arrange
    request_body = {
        "title": "Travel",
        "owner": "Daisy"
    }

    # Act
    response = client.post("/boards", json=request_body)

    # Assert
    assert response.status_code == 201

    data = response.get_json()
    board_id = data["board_id"]

    saved_board = db.session.get(Board, board_id)

    assert saved_board is not None
    assert saved_board.title == "Travel"
    assert saved_board.owner == "Daisy"


def test_create_board_missing_title(client):
    # Arrange
    request_body = {
        "owner": "Daisy"
    }

    # Act
    response = client.post("/boards", json=request_body)

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "message": "Title is required"
    }


def test_create_board_missing_owner(client):
    # Arrange
    request_body = {
        "title": "Travel"
    }

    # Act
    response = client.post("/boards", json=request_body)

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "message": "Owner is required"
    }


def test_create_board_empty_title(client):
    # Arrange
    request_body = {
        "title": "",
        "owner": "Daisy"
    }

    # Act
    response = client.post("/boards", json=request_body)

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "message": "Title is required"
    }

def test_create_board_invalid_json(client):
    # Arrange
    request_body = "invalid json"

    # Act
    response = client.post(
        "/boards",
        data=request_body,
        content_type="application/json"
    )

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "message": "Invalid request body"
    }


def test_get_board_invalid_id(client):
    # Arrange
    board_id = "abc"

    # Act
    response = client.get(f"/boards/{board_id}")

    # Assert
    assert response.status_code == 400
    assert response.is_json
    assert response.get_json() == {
        "message": "Board abc invalid"
    }