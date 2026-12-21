from flask import Blueprint, jsonify, request
from app.models.board import Board
from app.utilities.model_utilities import (
    validate_model,
    create_model,
    get_models
)


board_bp = Blueprint("boards", __name__, url_prefix="/boards")


@board_bp.get("")
def get_all_boards():
    return jsonify(get_models(Board)), 200


@board_bp.get("/<board_id>")
def get_one_board(board_id):
    board = validate_model(Board, board_id)

    return jsonify(board.to_dict()), 200


@board_bp.post("")
def create_board():
    request_body = request.get_json(silent=True)

    if not isinstance(request_body, dict):
        return jsonify({"message": "Invalid request body"}), 400

    title = request_body.get("title")
    owner = request_body.get("owner")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"message": "Title is required"}), 400

    if not isinstance(owner, str) or not owner.strip():
        return jsonify({"message": "Owner is required"}), 400

    new_board = create_model(Board, {
        "title": title.strip(),
        "owner": owner.strip()
    })

    return jsonify(new_board.to_dict()), 201