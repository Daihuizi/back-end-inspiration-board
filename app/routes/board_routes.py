from flask import Blueprint, jsonify, request
from app.db import db
from app.models.board import Board


board_bp = Blueprint("boards", __name__, url_prefix="/boards")

@board_bp.get("")
def get_all_boards():
    boards = db.session.scalars(db.select(Board)).all()

    response = []

    for board in boards:
        response.append(board.to_dict())

    return jsonify(response), 200


@board_bp.get("/<int:board_id>")
def get_one_board(board_id):
    board = db.session.get(Board, board_id)

    if board is None:
        return jsonify({
            "message": f"Board {board_id} not found"
        }), 404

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

    new_board = Board(title=title.strip(), owner=owner.strip())

    db.session.add(new_board)
    db.session.commit()

    return jsonify(new_board.to_dict()), 201