from flask import Blueprint, request

from ..models.board import Board
from ..models.card import Card
from .route_utilities import validate_model, create_model


bp = Blueprint("boards_bp", __name__, url_prefix="/boards")


def get_board_by_id(board_id):
    """Retrieve a board by ID. Returns 400 if the ID isn't a number, 404 if the board doesn't exist."""
    return validate_model(Board, board_id, "board_id")


@bp.post("/<board_id>/cards")
def create_card_for_board(board_id):
    """Create a card on a board. The board ID comes from the URL, not the request body."""
    board = get_board_by_id(board_id)
    data = request.get_json(silent=True) or {}
    data["board_id"] = board.board_id

    return create_model(Card, data)