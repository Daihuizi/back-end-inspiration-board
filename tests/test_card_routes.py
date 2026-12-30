import io
from app.db import db
from app.models.board import Board
from app.models.card import Card


# ---------- GET /boards/<board_id>/cards ----------

def test_get_cards_empty(client):
    # Arrange
    board = Board(title="Travel", owner="Daisy")
    db.session.add(board)
    db.session.commit()

    # Act
    response = client.get(f"/boards/{board.board_id}/cards")

    # Assert
    assert response.status_code == 200
    assert response.get_json() == []


def test_get_cards_for_board(client):
    # Arrange
    board = Board(title="Travel", owner="Daisy")
    db.session.add(board)
    db.session.commit()

    card1 = Card(message="Pack light", board_id=board.board_id)
    card2 = Card(message="Bring snacks", board_id=board.board_id)
    db.session.add_all([card1, card2])
    db.session.commit()

    # Act
    response = client.get(f"/boards/{board.board_id}/cards")

    # Assert
    assert response.status_code == 200
    assert response.get_json() == [card1.to_dict(), card2.to_dict()]


def test_get_cards_only_for_that_board(client):
    # Arrange
    board1 = Board(title="Travel", owner="Daisy")
    board2 = Board(title="Cooking", owner="Annie")
    db.session.add_all([board1, board2])
    db.session.commit()

    card1 = Card(message="Pack light", board_id=board1.board_id)
    card2 = Card(message="Salt the water", board_id=board2.board_id)
    db.session.add_all([card1, card2])
    db.session.commit()

    # Act
    response = client.get(f"/boards/{board1.board_id}/cards")

    # Assert
    assert response.status_code == 200
    assert response.get_json() == [card1.to_dict()]


def test_get_cards_board_not_found(client):
    # Arrange
    board_id = 999

    # Act
    response = client.get(f"/boards/{board_id}/cards")

    # Assert
    assert response.status_code == 404
    assert response.get_json() == {
        "message": "Board 999 not found"
    }


# ---------- POST /boards/<board_id>/cards ----------

def test_create_card(client):
    # Arrange
    board = Board(title="Travel", owner="Daisy")
    db.session.add(board)
    db.session.commit()

    request_body = {
        "message": "Pack light"
    }

    # Act
    response = client.post(f"/boards/{board.board_id}/cards", json=request_body)

    # Assert
    assert response.status_code == 201

    data = response.get_json()

    assert data["message"] == "Pack light"
    assert data["likes_count"] == 0
    assert data["board_id"] == board.board_id
    assert isinstance(data["card_id"], int)


def test_create_card_message_too_long(client):
    # Arrange
    board = Board(title="Travel", owner="Daisy")
    db.session.add(board)
    db.session.commit()

    request_body = {
        "message": "x" * 41
    }

    # Act
    response = client.post(f"/boards/{board.board_id}/cards", json=request_body)

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "message": "Invalid request: message must be 40 characters or fewer"
    }


def test_create_card_missing_message(client):
    # Arrange
    board = Board(title="Travel", owner="Daisy")
    db.session.add(board)
    db.session.commit()

    request_body = {}

    # Act
    response = client.post(f"/boards/{board.board_id}/cards", json=request_body)

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "message": "Invalid request: message is required"
    }


def test_create_card_empty_message(client):
    # Arrange
    board = Board(title="Travel", owner="Daisy")
    db.session.add(board)
    db.session.commit()

    request_body = {
        "message": "   "
    }

    # Act
    response = client.post(f"/boards/{board.board_id}/cards", json=request_body)

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "message": "Invalid request: message is required"
    }


def test_create_card_board_not_found(client):
    # Arrange
    request_body = {
        "message": "Pack light"
    }

    # Act
    response = client.post("/boards/999/cards", json=request_body)

    # Assert
    assert response.status_code == 404
    assert response.get_json() == {
        "message": "Board 999 not found"
    }


# ---------- PUT /cards/<card_id>/like ----------

def test_like_card(client):
    # Arrange
    board = Board(title="Travel", owner="Daisy")
    db.session.add(board)
    db.session.commit()

    card = Card(message="Pack light", board_id=board.board_id)
    db.session.add(card)
    db.session.commit()

    # Act
    response = client.put(f"/cards/{card.card_id}/like")

    # Assert
    assert response.status_code == 200
    assert response.get_json()["likes_count"] == 1
    assert db.session.get(Card, card.card_id).likes_count == 1


def test_like_card_not_found(client):
    # Act
    response = client.put("/cards/999/like")

    # Assert
    assert response.status_code == 404
    assert response.get_json() == {
        "message": "Card 999 not found"
    }


# ---------- DELETE /cards/<card_id> ----------

def test_delete_card(client):
    # Arrange
    board = Board(title="Travel", owner="Daisy")
    db.session.add(board)
    db.session.commit()

    card = Card(message="Pack light", board_id=board.board_id)
    db.session.add(card)
    db.session.commit()
    card_id = card.card_id

    # Act
    response = client.delete(f"/cards/{card_id}")

    # Assert
    assert response.status_code == 204
    assert db.session.get(Card, card_id) is None


def test_delete_card_deletes_image(client, fake_s3):
    # Arrange
    board = Board(title="Travel", owner="Daisy")
    db.session.add(board)
    db.session.commit()

    card = Card(message="Pack light", board_id=board.board_id)
    db.session.add(card)
    db.session.commit()
    card_id = card.card_id

    request_body = {
        "image": (io.BytesIO(b"fake image"), "photo.png")
    }
    client.put(f"/cards/{card_id}/image", data=request_body)

    # Act
    response = client.delete(f"/cards/{card_id}")

    # Assert
    assert response.status_code == 204
    assert db.session.get(Card, card_id) is None
    assert fake_s3.files == {}


def test_delete_card_not_found(client):
    # Act
    response = client.delete("/cards/999")

    # Assert
    assert response.status_code == 404
    assert response.get_json() == {
        "message": "Card 999 not found"
    }


# ---------- PUT /cards/<card_id>/image ----------

def test_upload_image(client, fake_s3):
    # Arrange
    board = Board(title="Travel", owner="Daisy")
    db.session.add(board)
    db.session.commit()

    card = Card(message="Pack light", board_id=board.board_id)
    db.session.add(card)
    db.session.commit()

    request_body = {
        "image": (io.BytesIO(b"fake image"), "photo.png")
    }

    # Act
    response = client.put(f"/cards/{card.card_id}/image", data=request_body)

    # Assert
    assert response.status_code == 200
    assert f"cards/{card.card_id}/" in response.get_json()["image_url"]
    assert list(fake_s3.files.values()) == [b"fake image"]


def test_upload_image_missing_file(client, fake_s3):
    # Arrange
    board = Board(title="Travel", owner="Daisy")
    db.session.add(board)
    db.session.commit()

    card = Card(message="Pack light", board_id=board.board_id)
    db.session.add(card)
    db.session.commit()

    # Act
    response = client.put(f"/cards/{card.card_id}/image")

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "message": "image is required"
    }
    assert fake_s3.files == {}


def test_upload_image_wrong_type(client, fake_s3):
    # Arrange
    board = Board(title="Travel", owner="Daisy")
    db.session.add(board)
    db.session.commit()

    card = Card(message="Pack light", board_id=board.board_id)
    db.session.add(card)
    db.session.commit()

    request_body = {
        "image": (io.BytesIO(b"fake image"), "notes.txt")
    }

    # Act
    response = client.put(f"/cards/{card.card_id}/image", data=request_body)

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "message": "image must be a JPG, PNG or WebP"
    }
    assert fake_s3.files == {}


def test_upload_image_card_not_found(client, fake_s3):
    # Arrange
    request_body = {
        "image": (io.BytesIO(b"fake image"), "photo.png")
    }

    # Act
    response = client.put("/cards/999/image", data=request_body)

    # Assert
    assert response.status_code == 404
    assert response.get_json() == {
        "message": "Card 999 not found"
    }
    assert fake_s3.files == {}

def test_upload_image_too_large(client, fake_s3):
    # Arrange
    board = Board(title="Travel", owner="Daisy")
    db.session.add(board)
    db.session.commit()

    card = Card(message="Pack light", board_id=board.board_id)
    db.session.add(card)
    db.session.commit()

    request_body = {
        "image": (io.BytesIO(b"x" * 6 * 1024 * 1024), "photo.png")
    }

    # Act
    response = client.put(f"/cards/{card.card_id}/image", data=request_body)

    # Assert
    assert response.status_code == 413
    assert response.get_json() == {
        "message": "image must be 5 MB or smaller"
    }
    assert fake_s3.files == {}

def test_upload_image_replaces_old_image(client, fake_s3):
    # Arrange
    board = Board(title="Travel", owner="Daisy")
    db.session.add(board)
    db.session.commit()

    card = Card(message="Pack light", board_id=board.board_id)
    db.session.add(card)
    db.session.commit()

    first_image = {"image": (io.BytesIO(b"first image"), "first.png")}
    second_image = {"image": (io.BytesIO(b"second image"), "second.png")}
    client.put(f"/cards/{card.card_id}/image", data=first_image)

    # Act
    response = client.put(f"/cards/{card.card_id}/image", data=second_image)

    # Assert
    assert response.status_code == 200
    assert list(fake_s3.files.values()) == [b"second image"]