from flask import Blueprint, Response, request

from app import db

from ..models.board import Board
from ..models.card import Card
from .route_utilities import validate_model, create_model, get_models


bp = Blueprint("boards_bp", __name__, url_prefix="/boards")


# Retrieves a board by ID, returning 400 for an invalid ID or 404 if not found.
def get_board_by_id(board_id):
    return validate_model(Board, board_id)

# Creates a new board using the request body.
@bp.post("")
def create_board():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {"message": "Request body must be a JSON object"}, 400

    return create_model(Board, data)

# Retrieves all boards, ordered by their IDs.
@bp.get("")
def get_all_boards():
    return get_models(Board)

# Retrieves one board by ID.
@bp.get("/<board_id>")
def get_board(board_id):
    board = get_board_by_id(board_id)
    return board.to_dict(), 200

# Update a board's title and owner.
@bp.put("/<board_id>")
def update_board(board_id):
    board = get_board_by_id(board_id)
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {"message": "Request body must be a JSON object"}, 400

    for field in ["title", "owner"]:
        if field in data:
            value = data[field]

            if not isinstance(value, str) or not value.strip():
                return {"message": f"{field} must be a non-empty string"}, 400

            setattr(board, field, value.strip())

    db.session.commit()

    return Response(status=204, mimetype="application/json")

# Creates a card on a board using the board ID from the URL.
@bp.post("/<board_id>/cards")
def create_card_for_board(board_id):
    board = get_board_by_id(board_id)
    data = request.get_json(silent=True) or {}
    data["board_id"] = board.board_id

    return create_model(Card, data)

# Retrieves a board and all its associated cards.
@bp.get("/<board_id>/cards")
def get_cards_for_board(board_id):
    board = get_board_by_id(board_id)
    return board.to_dict(with_cards=True), 200

# Delete a board by ID.
@bp.delete("/<board_id>")
def delete_board(board_id):
    board = get_board_by_id(board_id)
    db.session.delete(board)
    db.session.commit()

    return Response(status=204, mimetype="application/json")
