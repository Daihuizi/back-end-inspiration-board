from flask import Blueprint, request, Response
from app.db import db
from app.models.board import Board
from app.models.card import Card
from app.utilities.model_utilities import validate_model, create_model, get_models, delete_model
from app.utilities.s3_utilities import upload_image, delete_image

card_bp = Blueprint("cards", __name__)


@card_bp.get("/boards/<board_id>/cards")
def get_cards_for_board(board_id):
    board = validate_model(Board, board_id)          # 400/404 if bad board
    return get_models(Card, filters={"board_id": board.board_id})


@card_bp.post("/boards/<board_id>/cards")
def create_card(board_id):
    board = validate_model(Board, board_id)
    request_body = request.get_json(silent=True)
    if not isinstance(request_body, dict):
        request_body = {}
    request_body["board_id"] = board.board_id
    new_card = create_model(Card, request_body)
    return new_card.to_dict(), 201


@card_bp.put("/cards/<card_id>/like")
def like_card(card_id):
    card = validate_model(Card, card_id)
    card.likes_count += 1
    db.session.commit()
    return card.to_dict()


@card_bp.delete("/cards/<card_id>")
def delete_card(card_id):
    card = validate_model(Card, card_id)
    image_url = card.image_url
    delete_model(Card, card_id)
    delete_image(image_url)
    return Response(status=204, mimetype="application/json")

@card_bp.put("/cards/<card_id>/image")
def upload_card_image(card_id):
    card = validate_model(Card, card_id)
    file = request.files.get("image")
    old_image_url = card.image_url
    card.image_url = upload_image(file, card.card_id)
    db.session.commit()
    delete_image(old_image_url)
    return card.to_dict()
